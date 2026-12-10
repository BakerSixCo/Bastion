package com.bastion.terminal.guide

import android.content.Context
import androidx.core.content.edit
import com.google.ai.edge.litertlm.Backend
import com.google.ai.edge.litertlm.EmbeddingEngine
import com.google.ai.edge.litertlm.EmbeddingEngineConfig
import com.google.ai.edge.litertlm.EmbeddingOptions
import com.google.ai.edge.litertlm.InputData
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import java.io.File
import java.security.MessageDigest

/**
 * The question side of the Guides meaning search ([GuideRevised]): EmbeddingGemma 2 (Google, Apache-2.0) turns the
 * typed or spoken words into one vector, on the phone, through LiteRT-LM 0.19.1, the app's runtime, on the CPU (as
 * the PC measurement did). It is an embedding model, not a chat model: it writes no text, and nothing it computes is
 * shown except the order of page names. This is the only file that creates an embedding engine
 * (`ChatModelGateTest`).
 *
 * The model is a managed asset like the speech model: `tools/provision.ps1` copies it to
 * `Android/media/com.bastion.terminal/embedding/`, and BASTION never downloads it. It is used only if its size and
 * SHA-256 are the measured file's; the hash is checked once per file. Without it, Guides use word search and say so.
 */
class GuideMeaning private constructor(private val engine: EmbeddingEngine) {
    /** The question's unit vector, with EmbeddingGemma's query prompt. One question at a time. */
    @Synchronized
    fun queryVector(question: String): FloatArray =
        engine.computeEmbedding(listOf(InputData.Text(GuideHybrid.QUERY + question)), EmbeddingOptions(normalize = true)).embedding

    sealed interface State {
        /** Not looked for yet. */
        data object Idle : State
        data object Missing : State
        data object Preparing : State
        class Ready(val meaning: GuideMeaning) : State
        class Failed(val reason: String) : State
    }

    companion object {
        const val FOLDER = "embedding"
        const val FILE = "embeddinggemma-2-740m.litertlm"
        const val SIZE = 484_622_336L
        const val SHA256 = "e7a8a2204b91e0f96e92960e84a09a89212e1633dcb7575a9bf3378b4df77f4c"
        private const val PREFS = "guide_meaning"

        private val mutableState = MutableStateFlow<State>(State.Idle)
        val state: StateFlow<State> = mutableState
        private val lock = Mutex()

        /** The model file under the first root holding it (phone storage before SD card), if its size is right. */
        fun find(roots: List<File>): File? =
            roots.map { File(File(it, FOLDER), FILE) }.firstOrNull { it.isFile && it.length() == SIZE }

        /** Looks for the model and opens it once, off the main thread; later calls return at once. */
        suspend fun prepare(context: Context) {
            if (state.value !is State.Idle && state.value !is State.Missing) return
            lock.withLock {
                if (state.value !is State.Idle && state.value !is State.Missing) return
                val app = context.applicationContext
                val model = find(app.externalMediaDirs.filterNotNull())
                if (model == null) { mutableState.value = State.Missing; return }
                mutableState.value = State.Preparing
                mutableState.value = withContext(Dispatchers.IO) {
                    runCatching {
                        if (!verified(app, model)) State.Failed("the model file is not the measured one (SHA-256)")
                        else State.Ready(open(model, File(app.cacheDir, FOLDER).apply { mkdirs() }))
                    }.getOrElse { State.Failed(it.message?.lineSequence()?.firstOrNull()?.take(160) ?: it.javaClass.simpleName) }
                }
            }
        }

        /** Opens the engine on the CPU. Blocking; for [prepare] and the device parity test. */
        fun open(model: File, cacheDir: File): GuideMeaning {
            val engine = EmbeddingEngine(EmbeddingEngineConfig(modelPath = model.absolutePath, backend = Backend.CPU(), cacheDir = cacheDir.absolutePath))
            engine.initialize()
            return GuideMeaning(engine)
        }

        /** True if [model]'s SHA-256 is [SHA256]; remembered per file size and modification time. */
        private fun verified(context: Context, model: File): Boolean {
            val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            val stamp = "${model.length()}:${model.lastModified()}"
            if (prefs.getString("verified", null) == stamp) return true
            val ok = sha256(model) == SHA256
            if (ok) prefs.edit { putString("verified", stamp) }
            return ok
        }

        fun sha256(file: File): String {
            val md = MessageDigest.getInstance("SHA-256")
            file.inputStream().use { input ->
                val buffer = ByteArray(1 shl 20)
                while (true) {
                    val n = input.read(buffer)
                    if (n < 0) break
                    md.update(buffer, 0, n)
                }
            }
            val hex = "0123456789abcdef"
            return md.digest().joinToString("") { b -> "${hex[(b.toInt() shr 4) and 15]}${hex[b.toInt() and 15]}" }
        }
    }
}
