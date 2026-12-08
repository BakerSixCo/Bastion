package com.bastion.terminal.ai

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import java.io.File
import java.io.InputStream

/** Honest, user-visible state of the local AI. */
sealed class AiState {
    data object NoModel : AiState()
    data class Importing(val copiedBytes: Long, val totalBytes: Long?) : AiState()
    /** Model file present; weights load on first use. */
    data class Ready(val file: File) : AiState()
    data class Loading(val file: File) : AiState()
    /** [note]: e.g. why AUTO fell back from GPU to CPU (plain words), else null. */
    data class Loaded(val file: File, val label: String, val loadSeconds: Double, val note: String? = null) : AiState()
    data class Failed(val file: File?, val reason: String) : AiState()
}

/**
 * App-wide owner of the model file and the loaded runtime. Model files are
 * managed assets: imported into app-private storage, either from BASTION's
 * models folder (where the PC setup tool puts the one that suits the phone,
 * [importFromKit]) or by the user (Android file picker); never bundled in the
 * APK, never committed to git, never downloaded by the app (BASTION never
 * connects to the internet).
 *
 * Release builds have no chat model (owner 2026-12-07, [AiAnswerPolicy.chatModelAllowed]): nothing is imported,
 * loaded or returned, and the only thing left to do with a model file imported before that decision is the user's
 * own "Delete unused chat model" in Settings ([leftoverModels], [remove]). Nothing is deleted automatically.
 */
class LocalAi private constructor(private val app: Context) {

    private val _state = MutableStateFlow<AiState>(AiState.NoModel)
    val state: StateFlow<AiState> = _state

    // Kit imports outlive the screen that asked for one: leaving Settings must not cancel a 3.7 GB copy halfway.
    private val background = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private var kitJob: Job? = null

    private val _kitNote = MutableStateFlow<String?>(null)
    /** What the last automatic import from the models folder did, in plain words; null if it had nothing to do. */
    val kitNote: StateFlow<String?> = _kitNote

    private val lock = Mutex()
    private var model: LocalModel? = null

    private val prefs = app.getSharedPreferences("local_ai", Context.MODE_PRIVATE)

    /** Saved compute-unit preference (default AUTO: GPU if it starts, else CPU). */
    fun backend(): ModelBackend =
        runCatching { ModelBackend.valueOf(prefs.getString("backend", null) ?: "AUTO") }.getOrDefault(ModelBackend.AUTO)

    /** Saves the preference; a loaded model is unloaded so the next answer uses it. */
    suspend fun setBackend(b: ModelBackend) = lock.withLock {
        prefs.edit().putString("backend", b.name).apply()
        unloadLocked()
    }

    private fun modelDir(): File = File(app.filesDir, "models").apply { mkdirs() }

    /** Every model on this phone, smallest first. */
    fun models(): List<File> =
        modelDir().listFiles { f -> f.isFile && f.name.endsWith(MODEL_EXT) }?.sortedBy { it.length() }.orEmpty()

    /** This phone's memory, in bytes. */
    fun phoneMemory(): Long = android.app.ActivityManager.MemoryInfo().also {
        (app.getSystemService(Context.ACTIVITY_SERVICE) as android.app.ActivityManager).getMemoryInfo(it)
    }.totalMem

    /**
     * Whether a model is expected to run well here. A model needs its own size
     * in memory plus working room, beside Android and the other apps; a model
     * over about a third of the phone's memory tends to be killed or crawl.
     */
    fun fitsMemory(f: File): Boolean = f.length() <= phoneMemory() * MEMORY_SHARE

    /** BASTION's "models" folders (phone storage and SD card): model files copied here are imported on start. */
    fun kitFolders(): List<File> =
        app.externalMediaDirs.filterNotNull().map { File(it, KIT_DIR).apply { mkdirs() } }.filter { it.isDirectory }

    /** The model the owner picked by name, or null for "choose for me". */
    fun chosenName(): String? = prefs.getString("model", null)?.takeIf { n -> models().any { it.name == n } }

    /** Picks the model to use; a loaded model is unloaded so the next answer uses the choice. Null = choose for me. */
    suspend fun select(name: String?) = lock.withLock {
        prefs.edit().apply { if (name == null) remove("model") else putString("model", name) }.apply()
        unloadLocked()
    }

    /** Deletes a model file from this phone. */
    suspend fun remove(name: String) = lock.withLock {
        unloadLocked()
        models().firstOrNull { it.name == name }?.delete()
        if (prefs.getString("model", null) == name) prefs.edit().remove("model").apply()
        unloadLocked()
    }

    /**
     * The model in use: the owner's pick, else the largest one that fits this
     * phone's memory (a bigger model reads sources better), else the smallest.
     */
    fun currentModelFile(): File? {
        if (!AiAnswerPolicy.chatModelAllowed) return null
        val all = models()
        if (all.isEmpty()) return null
        chosenName()?.let { n -> return all.first { it.name == n } }
        return pick(all, File::length, phoneMemory())
    }

    /**
     * Model files imported before release builds dropped the chat model (owner 2026-12-07). They are never used; the
     * user may delete them with a tap in Settings. Always empty in debug builds, where the models are in use.
     */
    fun leftoverModels(): List<File> = if (AiAnswerPolicy.chatModelAllowed) emptyList() else models()

    /** Re-derives state from disk (call at startup). Does not load weights. */
    fun refresh() {
        if (model != null) return
        val s = _state.value
        if (s is AiState.Importing || s is AiState.Loading) return
        _state.value = currentModelFile()?.let { AiState.Ready(it) } ?: AiState.NoModel
    }

    /** Copies a picked .litertlm file into app storage. */
    suspend fun importModel(uri: Uri): String = withContext(Dispatchers.IO) {
        if (!AiAnswerPolicy.chatModelAllowed) return@withContext AiAnswerPolicy.NO_CHAT_MODEL
        lock.withLock {
            val resolver = app.contentResolver
            var name: String? = null
            var size: Long? = null
            runCatching {
                resolver.query(uri, null, null, null, null)?.use { c ->
                    if (c.moveToFirst()) {
                        val n = c.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                        if (n >= 0 && !c.isNull(n)) name = c.getString(n)
                        val s = c.getColumnIndex(OpenableColumns.SIZE)
                        if (s >= 0 && !c.isNull(s)) size = c.getLong(s)
                    }
                }
            }
            val fileName = name ?: return@withLock "Could not read the selected file's name."
            if (!fileName.endsWith(MODEL_EXT)) {
                return@withLock "Not a LiteRT-LM model: expected a $MODEL_EXT file, got \"$fileName\"."
            }
            copyInLocked(fileName, size) { resolver.openInputStream(uri) }.fold(
                onSuccess = { target ->
                    "Imported model “$fileName” (${target.length() / 1_000_000} MB)." +
                        (if (currentModelFile()?.name == fileName) " It loads on first question."
                        else " BASTION keeps using “${currentModelFile()?.nameWithoutExtension}”, which suits this phone's memory better; you can pick the other one above.")
                },
                onFailure = { "Model import failed: ${it.message ?: it.javaClass.simpleName}" },
            )
        }
    }

    /**
     * Looks in the models folders, unless a look is already under way: at start, when Settings opens, and on Rescan.
     * On a managed phone BASTION is the home screen and seldom restarts, so start alone would miss a model copied
     * in later (S24+ 12-02).
     */
    @Synchronized
    fun checkKit() {
        if (!AiAnswerPolicy.chatModelAllowed) return
        if (kitJob?.isActive != true) kitJob = background.launch { importFromKit() }
    }

    /**
     * Imports, with no file picker, the model this phone should use when it is waiting in the models folders: the
     * pick among those and the models already imported, by [pick] (the same rule as [currentModelFile]). Others stay
     * in the folder and are named in [kitNote]. A folder copy byte-for-byte the same as an imported model is deleted;
     * a different file under the same name is a new version. After a complete copy the folder's copy is deleted, so
     * the phone does not hold the model twice.
     */
    suspend fun importFromKit() = withContext(Dispatchers.IO) {
        if (!AiAnswerPolicy.chatModelAllowed) return@withContext
        lock.withLock {
            val offered = kitFolders().flatMap { d -> d.listFiles { f -> f.isFile && f.name.endsWith(MODEL_EXT) }.orEmpty().asList() }
            val duplicates = offered.filter { f -> models().firstOrNull { it.name == f.name }?.let { sameBytes(it, f) } == true }
            duplicates.forEach { it.delete() }
            val waiting = offered - duplicates.toSet()
            val best = toImport(waiting, models(), File::length, File::getName, phoneMemory())
            fun leftOver(): String {
                val left = waiting.filter { it != best && it.exists() }
                return if (left.isEmpty()) "" else " In BASTION's models folder but not used on this phone: " +
                    left.joinToString { it.name } + ". Delete it to free space, or use “Add another model”."
            }
            if (best == null) {
                _kitNote.value = leftOver().trim().ifEmpty { null }
                return@withLock
            }
            val size = best.length()
            copyInLocked(best.name, size) { best.inputStream() }.fold(
                onSuccess = { target ->
                    if (target.length() == size) best.delete()
                    _kitNote.value = "Imported ${best.nameWithoutExtension} from BASTION's models folder: the model that " +
                        "suits this phone's memory." + (if (currentModelFile()?.name == best.name) "" else
                            " BASTION keeps using your pick, ${currentModelFile()?.nameWithoutExtension}.") + leftOver()
                },
                onFailure = { _kitNote.value = "Could not import ${best.name} from the models folder: ${it.message ?: it.javaClass.simpleName}" },
            )
        }
    }

    private suspend fun sameBytes(a: File, b: File): Boolean =
        a.length() == b.length() && a.inputStream().use { x -> b.inputStream().use { y -> sameContent(x, y) } }

    /**
     * Streams a model into app storage (the file is GBs; it is never held in memory), through a .part file that is
     * renamed only once the copy is complete. Caller holds [lock]. Other models stay; see [currentModelFile].
     */
    private suspend fun copyInLocked(fileName: String, size: Long?, open: () -> InputStream?): Result<File> {
        val free = modelDir().usableSpace
        size?.let {
            if (it > free - SPACE_MARGIN) {
                return Result.failure(IllegalStateException("Not enough storage: model needs ${it / 1_000_000} MB, ${free / 1_000_000} MB free."))
            }
        }
        unloadLocked()
        // A copy cut off earlier (BASTION stopped mid-import) leaves a .part file: never used, only in the way.
        modelDir().listFiles { f -> f.name.endsWith(PART_EXT) }?.forEach { it.delete() }
        val tmp = File(modelDir(), "$fileName$PART_EXT")
        val target = File(modelDir(), fileName)
        return try {
            _state.value = AiState.Importing(0, size)
            val input = open() ?: throw IllegalStateException("Could not open the file.")
            input.use { inp ->
                tmp.outputStream().use { out ->
                    val buf = ByteArray(1 shl 20)
                    var copied = 0L
                    var lastReport = 0L
                    while (true) {
                        currentCoroutineContext().ensureActive()
                        val n = inp.read(buf)
                        if (n < 0) break
                        out.write(buf, 0, n)
                        copied += n
                        if (copied - lastReport >= 32L shl 20) {
                            lastReport = copied
                            _state.value = AiState.Importing(copied, size)
                        }
                    }
                }
            }
            if (size != null && tmp.length() != size) throw IllegalStateException("copy incomplete: ${tmp.length()} of $size bytes")
            if (!tmp.renameTo(target)) {
                target.delete()
                check(tmp.renameTo(target)) { "rename failed" }
            }
            _state.value = AiState.Ready(currentModelFile() ?: target)
            Result.success(target)
        } catch (t: Throwable) {
            tmp.delete()
            _state.value = currentModelFile()?.let { AiState.Ready(it) } ?: AiState.NoModel
            if (t is CancellationException) throw t
            Result.failure(t)
        }
    }

    /** Returns a loaded model, loading it first if needed. Null + Failed state on error. */
    suspend fun obtain(): LocalModel? = lock.withLock {
        if (!AiAnswerPolicy.chatModelAllowed) return@withLock null
        model?.let { return@withLock it }
        val file = currentModelFile() ?: run {
            _state.value = AiState.NoModel
            return@withLock null
        }
        // The runtime writes a working cache the first time (about 750 MB for Gemma 4 E2B, seen on emulator).
        // Android clears that cache when storage runs low, and without room to rebuild it the load fails obscurely.
        val cache = File(app.cacheDir, "litertlm").apply { mkdirs() }
        val free = cache.usableSpace
        if (cache.list().isNullOrEmpty() && free < file.length() / 3) {
            _state.value = AiState.Failed(
                file,
                "Not enough free storage to start the model: it needs about ${file.length() / 3 / 1_000_000} MB free on the phone " +
                    "and there is ${free / 1_000_000} MB. Free some space (references can go on the SD card) and try again.",
            )
            return@withLock null
        }
        _state.value = AiState.Loading(file)
        val m = LiteRtLmModel(file, cache, backend())
        try {
            m.load()
            model = m
            _state.value = AiState.Loaded(
                file, m.label, m.lastLoadSeconds(),
                m.fallbackReason?.let { "GPU unavailable, using CPU ($it)" },
            )
            m
        } catch (t: Throwable) {
            runCatching { m.close() }
            _state.value = AiState.Failed(file, "Model failed to load: ${t.message ?: t.javaClass.simpleName}")
            null
        }
    }

    suspend fun unload() = lock.withLock { unloadLocked() }

    private fun unloadLocked() {
        model?.close()
        model = null
        _state.value = currentModelFile()?.let { AiState.Ready(it) } ?: AiState.NoModel
    }

    companion object {
        const val MODEL_EXT = ".litertlm"
        private const val PART_EXT = ".part"
        /** BASTION's models folder, beside zim/ and docs/; tools/provision.ps1 copies the model that suits the phone here. */
        const val KIT_DIR = "models"
        private const val SPACE_MARGIN = 200L * 1_000_000
        /** tools/provision.ps1 uses the same share to choose which model to copy (ModelPickTest checks they match). */
        internal const val MEMORY_SHARE = 0.35

        /**
         * The model for a phone with [memory] bytes: the largest no bigger than [MEMORY_SHARE] of it (a bigger model
         * reads sources better), else the smallest. Gemma 4 E4B on 12 GB phones, E2B on 8 GB ones.
         */
        internal fun <T> pick(items: List<T>, size: (T) -> Long, memory: Long): T? {
            val bySize = items.sortedBy(size)
            return bySize.lastOrNull { size(it) <= memory * MEMORY_SHARE } ?: bySize.firstOrNull()
        }

        /**
         * The model in [waiting] (the models folders) to import: the [pick] among it and [imported], when that is one
         * of the waiting ones. An imported model with the same name as a waiting one is being replaced, so it does
         * not count. Null when the phone already has the model it should use.
         */
        internal fun <T> toImport(waiting: List<T>, imported: List<T>, size: (T) -> Long, name: (T) -> String, memory: Long): T? {
            val kept = imported.filter { i -> waiting.none { name(it) == name(i) } }
            return pick(waiting + kept, size, memory)?.takeIf { it in waiting }
        }

        /** Whether two streams hold the same bytes, read 1 MB at a time (model files are GBs). */
        internal suspend fun sameContent(x: InputStream, y: InputStream): Boolean {
            val bx = ByteArray(1 shl 20)
            val by = ByteArray(1 shl 20)
            while (true) {
                currentCoroutineContext().ensureActive()
                val n = readFully(x, bx)
                if (readFully(y, by) != n) return false
                if (n == 0) return true
                if (n == bx.size) { if (!bx.contentEquals(by)) return false }
                else return bx.copyOf(n).contentEquals(by.copyOf(n))
            }
        }

        /** Fills [buf] unless the stream ends first; returns how many bytes were read. */
        private fun readFully(input: InputStream, buf: ByteArray): Int {
            var n = 0
            while (n < buf.size) {
                val r = input.read(buf, n, buf.size - n)
                if (r < 0) break
                n += r
            }
            return n
        }

        @Volatile
        private var inst: LocalAi? = null

        fun get(context: Context): LocalAi =
            inst ?: synchronized(this) {
                inst ?: LocalAi(context.applicationContext).also { it.refresh(); inst = it }
            }
    }
}
