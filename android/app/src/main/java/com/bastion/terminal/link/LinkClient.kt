package com.bastion.terminal.link

import android.content.Context
import android.net.Uri
import android.os.Handler
import android.os.Looper
import com.bastion.terminal.security.DataKey
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import com.bastion.terminal.data.TextUtil
import java.util.UUID

/** Where the connection to the TAK picture stands, in plain words for the UI. */
data class LinkState(val state: String, val detail: String = "") {
    val connected: Boolean get() = state == "connected"
}

/**
 * BASTION's connection to the Meshtastic app's **local TAK server** on this
 * phone (127.0.0.1, mutual TLS): unit positions and TAK chat in, TAK chat out.
 *
 * This is BASTION's **only** use of the network permission (owner decision
 * 2026-11-22: one app instead of a separate "BASTION Link" bridge app).
 * Android requires INTERNET even for a connection inside the phone. The
 * socket is opened to a literal 127.0.0.1 and nowhere else ([TakClient],
 * [TakConfig.requireLoopback]); `NetworkGuardTest` fails the build if network
 * code appears outside this package. Received XML is parsed as data ([Cot]).
 */
class LinkClient private constructor(private val app: Context) {

    private val _state = MutableStateFlow(LinkState("idle"))
    val state: StateFlow<LinkState> = _state

    private val _contacts = MutableStateFlow<List<TakContact>>(emptyList())
    val contacts: StateFlow<List<TakContact>> = _contacts

    private val _chats = MutableStateFlow<List<TakChat>>(emptyList())
    val chats: StateFlow<List<TakChat>> = _chats

    // The rest of the TAK picture (owner 12-01): alerts, routes and shapes, CASEVAC requests. Read-only; acted on in ATAK.
    private val picture = TakPicture()
    private val _alerts = MutableStateFlow<List<AlertState>>(emptyList())
    val alerts: StateFlow<List<AlertState>> = _alerts
    private val _drawings = MutableStateFlow<List<TakDrawing>>(emptyList())
    val drawings: StateFlow<List<TakDrawing>> = _drawings
    private val _casevacs = MutableStateFlow<List<CasevacState>>(emptyList())
    val casevacs: StateFlow<List<CasevacState>> = _casevacs
    private val pruner = object : Runnable {
        override fun run() {
            if (picture.prune(System.currentTimeMillis())) publish()
            main.postDelayed(this, PRUNE_MS)
        }
    }

    private val main = Handler(Looper.getMainLooper())
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private var starting: Job? = null
    private var tak: TakClient? = null

    fun isSetUp(): Boolean = TakConfig.exists(app)

    /** Connects if a TAK data package has been imported. Safe to call repeatedly. */
    fun start() {
        if (tak != null || starting?.isActive == true) return
        starting = scope.launch {
            if (TakConfig.needsMigration(app)) _state.value = LinkState("encrypting", "Encrypting TAK files…")
            val cfg = withContext(Dispatchers.IO) { runCatching { TakConfig.load(app) } }.getOrElse {
                _state.value = LinkState("unavailable", "BASTION could not open the encrypted TAK files.")
                return@launch
            }
            if (cfg == null) {
                _state.value = LinkState("not_set_up")
                return@launch
            }
            connect(cfg)
        }
    }

    private fun connect(cfg: TakConfig) {
        tak = TakClient(
            cfg,
            onState = { s, d -> main.post { if (tak != null) _state.value = LinkState(s, d) } },
            onEvent = { xml -> main.post { onEvent(xml) } },
        ).also { it.start() }
        main.removeCallbacks(pruner)
        main.postDelayed(pruner, PRUNE_MS)
        // Made now, so the person can find and adjust it in the phone's notification settings before an alert.
        runCatching { TeamAlertNotifier.ensureChannel(app) }
    }

    fun stop() {
        starting?.cancel()
        tak?.stop()
        tak = null
        main.removeCallbacks(pruner)
        _state.value = LinkState(if (isSetUp()) "idle" else "not_set_up")
    }

    /** Imports the .zip exported by Meshtastic ("Export TAK Data Package") and reconnects. */
    suspend fun importPackage(uri: Uri): String = withContext(Dispatchers.IO) {
        val result = runCatching {
            val bytes = app.contentResolver.openInputStream(uri)?.use { TextUtil.readBounded(it, 2_000_000) }
                ?: return@runCatching null
            TakConfig.import(app, bytes)
        }.getOrNull() ?: "Could not open the selected file (or it is too large to be a TAK data package)."
        withContext(Dispatchers.Main) { stop(); start() }
        result
    }

    fun canExportForAtak(): Boolean = TakConfig.canExport(app)

    /** Saves an ATAK-importable copy of the imported package to [uri] (see [AtakPackage]). */
    suspend fun exportForAtak(uri: Uri): String = withContext(Dispatchers.IO) {
        runCatching {
            val src = TakConfig.originalPackage(app) ?: return@withContext "No original TAK data package is available."
            app.contentResolver.openOutputStream(uri)!!.use { out -> src.inputStream().use { AtakPackage.repack(it, out) } }
            "Saved. To load it into ATAK on this phone, use “Send to ATAK” (ATAK 5.5's Import → Choose App does not accept .zip files)."
        }.getOrElse { "Could not save: ${it.message ?: it.javaClass.simpleName}" }
    }

    /**
     * An intent that hands the ATAK-ready package to ATAK alone (its ImportFileActivity accepts a shared .zip and
     * connects to Meshtastic's TAK server; tested on the emulator 12-01). Through a FileProvider in BASTION's private
     * cache, so the package — it holds the client key — is not left in Downloads. Null when ATAK is not installed.
     */
    suspend fun sendToAtakIntent(): android.content.Intent? = withContext(Dispatchers.IO) {
        if (app.packageManager.getLaunchIntentForPackage(ATAK) == null) return@withContext null
        val key = DataKey.get(app)
        val out = key.access {
            val src = TakConfig.originalPackage(app) ?: return@access null
            key.clearOpenCache()
            val dir = java.io.File(app.cacheDir, "share").apply { mkdirs() }
            java.io.File(dir, "BASTION_ATAK_package.zip").also { file ->
                file.outputStream().use { o -> src.inputStream().use { AtakPackage.repack(it, o) } }
            }
        } ?: return@withContext null
        val uri = androidx.core.content.FileProvider.getUriForFile(app, app.packageName + ".files", out)
        android.content.Intent(android.content.Intent.ACTION_SEND)
            .setType("application/zip")
            .setPackage(ATAK)
            .putExtra(android.content.Intent.EXTRA_STREAM, uri)
            .addFlags(android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION or android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
            .apply { clipData = android.content.ClipData.newRawUri("TAK package", uri) }
    }

    /** Forgets the imported certificates and disconnects. */
    fun forget() {
        stop()
        TakConfig.clear(app)
        picture.clear()
        publish()
        _chats.value = emptyList()
        _state.value = LinkState("not_set_up")
    }

    /** Sends a chat message into TAK ("All Chat Rooms"). False if not connected. */
    fun sendChat(text: String): Boolean {
        val t = tak
        if (t == null || !_state.value.connected) return false
        val xml = Cot.chat(installUid(), "BASTION", text)
        // Network I/O off the main thread.
        Thread { t.send(xml) }.start()
        _chats.value = (listOf(TakChat("BASTION (you)", text, "All Chat Rooms", System.currentTimeMillis())) + _chats.value).take(MAX_CHATS)
        return true
    }

    /** Hides an alert's banner on this phone (it is still listed; the sender cancels it in ATAK). */
    fun dismissAlert(uid: String) { picture.dismissAlert(uid); publish() }
    fun dismissCasevac(uid: String) { picture.dismissCasevac(uid); publish() }

    /** One CoT event from the TAK server, on the main thread. Internal so device tests can feed sample CoT. */
    internal fun onEvent(xml: String) {
        val e = Cot.parse(xml)
        if (e is Cot.Event.Chat) { _chats.value = (listOf(e.chat) + _chats.value).take(MAX_CHATS); return }
        if (e == Cot.Event.Other) return
        val news = picture.apply(e, System.currentTimeMillis())
        publish()
        news?.let { TeamAlertNotifier.post(app, it) }
    }

    private fun publish() {
        _contacts.value = picture.contacts
        _alerts.value = picture.alerts
        _drawings.value = picture.drawings
        _casevacs.value = picture.casevacs
    }

    /** A random id for this install, used as BASTION's TAK uid (not tied to the person or phone). */
    private fun installUid(): String {
        val p = app.getSharedPreferences("link", Context.MODE_PRIVATE)
        return p.getString("uid", null) ?: ("BASTION-" + UUID.randomUUID().toString().take(8).uppercase())
            .also { p.edit().putString("uid", it).apply() }
    }

    companion object {
        private const val MAX_CHATS = 100
        private const val PRUNE_MS = 60_000L
        const val ATAK = "com.atakmap.app.civ"

        @Volatile private var inst: LinkClient? = null
        fun get(context: Context): LinkClient =
            inst ?: synchronized(this) { inst ?: LinkClient(context.applicationContext).also { inst = it } }
    }
}
