package com.bastion.terminal.mesh

import android.app.PendingIntent
import android.content.ComponentName
import android.content.ContentValues
import android.content.Context
import android.database.Cursor
import android.provider.Settings
import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification
import android.util.Log
import androidx.core.app.NotificationCompat
import com.bastion.terminal.security.AppLock
import com.bastion.terminal.security.DataKey
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import net.zetetic.database.sqlcipher.SQLiteDatabase
import net.zetetic.database.sqlcipher.SQLiteOpenHelper

/** One received mesh text, as the Meshtastic app announced it. */
data class MeshMessage(
    val id: Long, val time: Long, val sender: String, val channel: String, val text: String,
    val direct: Boolean = false,
)

/**
 * Local store of received mesh messages (SQLCipher; never leaves the
 * phone). Filled by [MeshInboxService] from the Meshtastic app's message
 * notifications.
 */
class MeshInbox private constructor(app: Context) {

    /** The newest message id the user has seen in the Mesh tab (ids only grow: AUTOINCREMENT). Erased by the wipe. */
    private val seen = app.getSharedPreferences("mesh_seen", Context.MODE_PRIVATE)

    private val dataKey = DataKey.get(app)
    private val helper by lazy {
        val key = dataKey.databaseKey()
        val plain = app.getDatabasePath("mesh.db")
        if (plain.exists()) _encryptionStatus.value = "Encrypting the mesh inbox…"
        try {
            DataKey.migrateDatabase(plain, app.getDatabasePath("mesh.db.enc"), key) { publish ->
                dataKey.access(publish)
            }
            _encryptionStatus.value = ""
            newHelper(app, key)
        } catch (e: Exception) {
            _encryptionStatus.value = "Could not encrypt the mesh inbox. BASTION will retry on the next access."
            throw e
        }
    }

    private val db: SQLiteDatabase
        get() {
            val openHelper = helper
            return dataKey.access { openHelper.writableDatabase }
        }

    /**
     * The inbox for screen reads, or null when it cannot be encrypted or opened (no space for the encrypted copy, key
     * unavailable, a wipe finishing). Screens then show no messages and [encryptionStatus] says why; the app does not
     * crash on every start (found on the emulator 12-10). Incoming messages still fail loudly in the service's log.
     */
    private fun dbOrNull(): SQLiteDatabase? = try {
        db
    } catch (e: Exception) {
        Log.w("MeshInbox", "The encrypted inbox is unavailable: ${e.javaClass.simpleName}")
        if (_encryptionStatus.value.isEmpty()) _encryptionStatus.value = "BASTION could not open its encrypted mesh inbox."
        null
    }

    private fun newHelper(app: Context, key: ByteArray) = object : SQLiteOpenHelper(
        app, "mesh.db.enc", key, null, 2, 0, DataKey.preserveDatabase, DataKey.connectionHook, false,
    ) {
        override fun onCreate(db: SQLiteDatabase) {
            db.execSQL(
                "CREATE TABLE messages (id INTEGER PRIMARY KEY AUTOINCREMENT, time INTEGER NOT NULL, " +
                    "sender TEXT NOT NULL, channel TEXT NOT NULL, text TEXT NOT NULL, " +
                    "direct INTEGER NOT NULL DEFAULT 0, " +
                    "UNIQUE(time, sender, text))"
            )
        }
        override fun onUpgrade(db: SQLiteDatabase, oldV: Int, newV: Int) {
            if (oldV < 2) db.execSQL("ALTER TABLE messages ADD COLUMN direct INTEGER NOT NULL DEFAULT 0")
        }
    }

    private val _changes = MutableStateFlow(0)
    /** Bumps whenever the inbox changes (UI re-queries). */
    val changes: StateFlow<Int> = _changes

    /** Inserts if new (same time + sender + text is the same message re-announced). */
    fun add(time: Long, sender: String, channel: String, text: String, direct: Boolean = false): Boolean {
        if (text.isBlank()) return false
        val row = db.insertWithOnConflict(
            "messages", null,
            ContentValues().apply {
                put("time", time); put("sender", sender); put("channel", channel); put("text", text)
                put("direct", if (direct) 1 else 0)
            },
            SQLiteDatabase.CONFLICT_IGNORE,
        )
        if (row >= 0) _changes.update { it + 1 }
        return row >= 0
    }

    suspend fun recent(limit: Int = 100): List<MeshMessage> = withContext(Dispatchers.IO) {
        val db = dbOrNull() ?: return@withContext emptyList()
        db.rawQuery(
            "SELECT id,time,sender,channel,text,direct FROM messages ORDER BY time DESC, id DESC LIMIT $limit", null,
        ).use { c ->
            buildList { while (c.moveToNext()) add(c.toMessage()) }
        }
    }

    /** Messages that arrived since the Mesh tab was last open: how many, and the newest of them (for Home). */
    suspend fun unread(): Pair<Int, MeshMessage?> = withContext(Dispatchers.IO) {
        val after = arrayOf(seen.getLong("id", 0L).toString())
        val db = dbOrNull() ?: return@withContext 0 to null
        val n = db.rawQuery("SELECT COUNT(*) FROM messages WHERE id > ?", after).use { c -> if (c.moveToFirst()) c.getInt(0) else 0 }
        val newest = if (n == 0) null else db.rawQuery(
            "SELECT id,time,sender,channel,text,direct FROM messages WHERE id > ? ORDER BY time DESC, id DESC LIMIT 1", after,
        ).use { c -> if (c.moveToFirst()) c.toMessage() else null }
        n to newest
    }

    private fun Cursor.toMessage(): MeshMessage =
        MeshMessage(getLong(0), getLong(1), getString(2), getString(3), getString(4), direct = getInt(5) != 0)

    /** The Mesh tab is open: every message so far counts as seen. */
    suspend fun markSeen() = withContext(Dispatchers.IO) {
        val db = dbOrNull() ?: return@withContext
        val max = db.rawQuery("SELECT MAX(id) FROM messages", null).use { c -> if (c.moveToFirst()) c.getLong(0) else 0L }
        if (max > seen.getLong("id", 0L)) {
            seen.edit().putLong("id", max).apply()
            _changes.update { it + 1 }
        }
    }

    suspend fun clear() = withContext(Dispatchers.IO) {
        val db = dbOrNull() ?: return@withContext
        db.delete("messages", null, null)
        _changes.update { it + 1 }
    }

    companion object {
        private val _encryptionStatus = MutableStateFlow("")
        internal val encryptionStatus: StateFlow<String> = _encryptionStatus
        @Volatile private var inst: MeshInbox? = null
        fun get(context: Context): MeshInbox =
            inst ?: synchronized(this) { inst ?: MeshInbox(context.applicationContext).also { inst = it } }

        internal fun prepare(context: Context) {
            val app = context.applicationContext
            if (app.getDatabasePath("mesh.db").isFile) {
                inboxIo.launch {
                    runCatching { get(app).db }
                        .onFailure { Log.w("MeshInbox", "Could not prepare the encrypted inbox") }
                }
            }
        }

        internal val inboxIo = CoroutineScope(SupervisorJob() + Dispatchers.IO.limitedParallelism(1))

        /**
         * Asks Android to (re)connect the inbox reader. After the app is updated or
         * restarted Android can leave a notification listener granted but unbound, so
         * messages silently stop arriving while BASTION still says "Inbox on" (found
         * 2026-11-22 with a second phone on the mesh). Called at every start.
         */
        fun reconnect(context: Context) {
            if (!accessGranted(context)) return
            runCatching {
                NotificationListenerService.requestRebind(ComponentName(context, MeshInboxService::class.java))
            }
        }

        /** Has the user granted BASTION notification access (Android special access)? */
        fun accessGranted(context: Context): Boolean {
            val me = ComponentName(context, MeshInboxService::class.java).flattenToString()
            val enabled = Settings.Secure.getString(context.contentResolver, "enabled_notification_listeners").orEmpty()
            return enabled.split(':').any { it == me }
        }
    }
}

/**
 * Reads incoming mesh messages from the **Meshtastic app's notifications**.
 *
 * Why this way (decision 2026-11-22): Meshtastic Android 2.8.4 exports no
 * API for other apps, and BASTION talking to the radio itself would need a
 * Bluetooth permission and would lock Meshtastic — and its TAK server —
 * out of the radio. Meshtastic's message notifications are
 * structured (sender, text, time, channel), so listening to them gives
 * BASTION an inbox without touching the radio or the network, while
 * Meshtastic keeps the radio.
 *
 * Scope, enforced here: only notifications from the Meshtastic package, and
 * only message-category ones, are looked at; everything else is ignored
 * untouched. Nothing is dismissed or modified. The user must grant
 * "notification access" in Android settings; without it this never runs.
 *
 * Limits (honest): a message is only seen if Meshtastic notifies about it —
 * not when its notifications are off/muted, and possibly not while that chat
 * is open in Meshtastic. Positions and node lists are not available this way.
 */
class MeshInboxService : NotificationListenerService() {
    internal data class ReplyTarget(
        val key: String, val time: Long, val sender: String, val channel: String, val text: String,
        val actionNodeId: String? = null,
        val direct: Boolean = false,
    ) {
        fun matches(message: MeshMessage): Boolean =
            time == message.time && sender == message.sender && channel == message.channel && text == message.text
    }

    private val targets = mutableMapOf<String, List<ReplyTarget>>()

    override fun onListenerConnected() {
        connected = this
        targets.clear()
        runCatching { activeNotifications?.forEach(::onNotificationPosted) }
        publishTargets()
    }

    override fun onListenerDisconnected() {
        if (connected === this) {
            connected = null
            liveReplies.value = emptyList()
        }
        targets.clear()
        super.onListenerDisconnected()
    }

    override fun onNotificationPosted(sbn: StatusBarNotification) {
        if (sbn.packageName != MeshBridge.MESHTASTIC_PACKAGE) return
        val current = targetsFor(sbn)
        if (current.isEmpty()) targets.remove(sbn.key) else targets[sbn.key] = current
        publishTargets()
        MeshInbox.inboxIo.launch {
            runCatching { ingest(sbn) }.onFailure { Log.w("MeshInbox", "Could not store the notification") }
        }
    }

    override fun onNotificationRemoved(sbn: StatusBarNotification) {
        if (targets.remove(sbn.key) != null) publishTargets()
    }

    private fun publishTargets() {
        if (connected === this) liveReplies.value = targets.values.flatten()
    }

    private fun targetsFor(sbn: StatusBarNotification): List<ReplyTarget> {
        if (sbn.packageName != MeshBridge.MESHTASTIC_PACKAGE) return emptyList()
        val notification = sbn.notification ?: return emptyList()
        if (notification.category != NotificationCompat.CATEGORY_MESSAGE || MeshReply.action(notification) == null) {
            return emptyList()
        }
        val style = runCatching {
            NotificationCompat.MessagingStyle.extractMessagingStyleFromNotification(notification)
        }.getOrNull() ?: return emptyList()
        val channel = style.conversationTitle?.toString().orEmpty()
        if (style.isGroupConversation && channel.isBlank()) return emptyList()
        return style.messages.mapNotNull { message ->
            val sender = message.person?.name?.toString()?.takeIf(String::isNotBlank) ?: return@mapNotNull null
            val text = message.text?.toString()?.takeIf(String::isNotBlank) ?: return@mapNotNull null
            val direct = MeshAuth.directMessage(style.isGroupConversation, channel, senderNamed = true)
            val node = MeshAuth.authenticatedNodeId(message.person?.key, notification.shortcutId).takeIf { direct }
            ReplyTarget(sbn.key, message.timestamp, sender, channel, text, node, direct)
        }.distinct()
    }

    private fun handOff(message: MeshMessage, target: ReplyTarget, text: String): Boolean {
        if (!MeshReply.canSend(text) || liveReplies.value.singleOrNull { it.matches(message) } != target) return false
        if (message.time <= com.bastion.terminal.security.AppLock.wipedAt(this)) return false
        return try {
            val current = getActiveNotifications(arrayOf(target.key))?.singleOrNull() ?: return false
            if (target !in targetsFor(current)) return false
            val action = MeshReply.action(current.notification) ?: return false
            MeshReply.send(this, action, text)
            true
        } catch (_: PendingIntent.CanceledException) {
            false
        } catch (_: SecurityException) {
            false
        }
    }

    companion object {
        private var connected: MeshInboxService? = null
        private val liveReplies = MutableStateFlow<List<ReplyTarget>>(emptyList())
        internal val replyTargets: StateFlow<List<ReplyTarget>> = liveReplies

        internal fun reply(message: MeshMessage, target: ReplyTarget, text: String): Boolean =
            connected?.handOff(message, target, text) == true
    }

    private fun ingest(sbn: StatusBarNotification) {
        if (sbn.packageName != MeshBridge.MESHTASTIC_PACKAGE) return
        val n = sbn.notification ?: return
        if (n.category != NotificationCompat.CATEGORY_MESSAGE) return
        val style = runCatching { NotificationCompat.MessagingStyle.extractMessagingStyleFromNotification(n) }.getOrNull()
            ?: return
        val channel = style.conversationTitle?.toString().orEmpty()
        val inbox = MeshInbox.get(this)
        // Only the new messages of this notification; `historicMessages` are older context
        // (including the user's own sent texts).
        val auto = MeshAutoResponder.isEnabled(this)
        // Meshtastic's own direct-reply action (the one with a text input), if offered.
        val reply = MeshReply.action(n)
        val wipedAt = AppLock.wipedAt(this)
        for (m in style.messages) {
            val text = m.text?.toString() ?: continue
            if (m.timestamp <= wipedAt) continue // received before a wipe: never bring it back
            val sender = m.person?.name?.toString() ?: "Unknown node"
            val direct = MeshAuth.directMessage(style.isGroupConversation, channel, !m.person?.name.isNullOrBlank())
            val isNew = inbox.add(m.timestamp, sender, channel, text, direct)
            // Only brand-new messages can trigger an automatic answer (never a re-announced one).
            if (isNew && auto) {
                MeshAutoResponder.offer(
                    this, MeshMessage(0, m.timestamp, sender, channel, text, direct), reply, m.person?.key, n.shortcutId,
                )
            }
        }
    }
}
