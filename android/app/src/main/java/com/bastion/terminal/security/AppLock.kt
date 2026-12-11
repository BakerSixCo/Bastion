package com.bastion.terminal.security

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.provider.Settings
import android.util.Base64
import android.util.Log
import android.widget.Toast
import androidx.core.content.edit
import com.bastion.terminal.device.DeviceManager
import com.bastion.terminal.guide.FlowSession
import com.bastion.terminal.mesh.ApprovedRadios
import com.bastion.terminal.mesh.MeshInbox
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.io.File
import java.nio.file.Files
import java.security.SecureRandom
import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec

/**
 * Optional app PIN and **wipe PIN** (owner decision 2026-11-22).
 *
 * - App PIN: asked when BASTION opens.
 * - Wipe PIN: entered in the same box, it factory-resets a device-owner phone or
 *   deletes BASTION's private data and both PINs on an ordinary install.
 *
 * PINs are never stored: only salted PBKDF2 hashes. A separate Android Keystore
 * key protects the encrypted private stores and is removed on a BASTION-only wipe.
 */
object AppLock {
    enum class Result { OPEN, WIPED, RESET_REQUESTED, RESET_FAILED, WIPE_FAILED, WRONG, LOCKED_OUT }

    private const val PREFS = "lock"
    private const val ITERATIONS = 120_000
    private const val RESET_FAILED_EXTRA = "com.bastion.terminal.extra.WIPE_RESET_FAILED"
    private const val PENDING_WIPE = "pending_wipe"

    private val session = PinSession()
    private val open = MutableStateFlow(false)
    val sessionOpen = open.asStateFlow()
    private val handler by lazy { Handler(Looper.getMainLooper()) }
    private val expiry = Runnable { checkSession() }

    @Synchronized
    private fun openSession() {
        session.open(SystemClock.elapsedRealtime())
        open.value = true
        handler.removeCallbacks(expiry)
        handler.postDelayed(expiry, PinSession.TIMEOUT_MS)
    }

    @Synchronized
    fun lockSession() {
        session.lock()
        open.value = false
        handler.removeCallbacks(expiry)
    }

    /** Turn-by-turn or trail guidance on screen: the idle timeout waits. Leaving BASTION still locks it. */
    @Volatile private var guiding = false

    /**
     * The 5-minute idle lock must not cover directions while the user drives or walks without touching the screen
     * (Lane A integration review 12-10; navigation apps stay visible over the lock screen for the same reason).
     */
    @Synchronized
    fun setGuiding(on: Boolean) {
        guiding = on
        checkSession()
    }

    @Synchronized
    fun checkSession() {
        if (!open.value) return
        if (guiding) session.open(SystemClock.elapsedRealtime())
        val remaining = session.remaining(SystemClock.elapsedRealtime())
        if (remaining == 0L) lockSession() else {
            handler.removeCallbacks(expiry)
            handler.postDelayed(expiry, remaining)
        }
    }

    @Synchronized
    fun recordInteraction() {
        if (!open.value) return
        val now = SystemClock.elapsedRealtime()
        session.interact(now)
        if (session.remaining(now) == 0L) lockSession()
    }

    private fun prefs(c: Context) = c.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun hasAppPin(c: Context): Boolean = prefs(c).contains("app")
    fun hasWipePin(c: Context): Boolean = prefs(c).contains("wipe")

    private fun hash(pin: String, salt: ByteArray): String {
        val spec = PBEKeySpec(pin.toCharArray(), salt, ITERATIONS, 256)
        val bytes = SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).encoded
        return Base64.encodeToString(bytes, Base64.NO_WRAP)
    }

    private fun salt(c: Context): ByteArray {
        val p = prefs(c)
        p.getString("salt", null)?.let { return Base64.decode(it, Base64.NO_WRAP) }
        val s = ByteArray(16).also { SecureRandom().nextBytes(it) }
        p.edit().putString("salt", Base64.encodeToString(s, Base64.NO_WRAP)).apply()
        return s
    }

    fun validPin(pin: String): Boolean = pin.length in 4..12 && pin.all { it.isDigit() }

    @Synchronized
    fun setAppPin(c: Context, pin: String) {
        val hashedPin = hash(pin, salt(c))
        prefs(c).edit(commit = true) {
            putString("app", hashedPin)
            writeThrottle(PinThrottle())
        }
        openSession()
    }

    /** Returns false if it equals the app PIN (they must differ). */
    fun setWipePin(c: Context, pin: String): Boolean {
        val h = hash(pin, salt(c))
        if (h == prefs(c).getString("app", null)) return false
        prefs(c).edit().putString("wipe", h).apply()
        return true
    }

    @Synchronized
    fun clearPins(c: Context) {
        val cutoff = wipedAt(c)
        prefs(c).edit(commit = true) {
            clear()
            if (cutoff != 0L) putLong("wiped_at", cutoff)
        }
        lockSession()
    }

    /** Checks without side effects (used by the settings dialogs; never wipes). */
    fun checkAppPin(c: Context, pin: String): Boolean = hash(pin, salt(c)) == prefs(c).getString("app", null)

    fun isWipePin(c: Context, pin: String): Boolean = hash(pin, salt(c)) == prefs(c).getString("wipe", null)

    fun clearWipePin(c: Context) = prefs(c).edit().remove("wipe").apply()

    /** Checks a PIN typed on the lock screen and carries out the selected wipe when it matches. */
    @Synchronized
    fun submit(c: Context, pin: String, now: Long = SystemClock.elapsedRealtime()): Result {
        val result = verify(c, pin, now, allowWipe = true)
        if (result == Result.OPEN && hasPendingWipe(c)) return Result.WIPE_FAILED
        if (result == Result.OPEN) openSession()
        return if (result == Result.WIPED) wipe(c) else result
    }

    /**
     * Asks for the app PIN again before a sensitive setting (the device-manager controls), like Android's "confirm your
     * PIN" before security settings. Shares the lock screen's slow-down after wrong tries. Never wipes: like the other
     * settings dialogs ([checkAppPin]), a wipe PIN typed here is just a wrong PIN.
     */
    fun confirm(c: Context, pin: String, now: Long = SystemClock.elapsedRealtime()): Result =
        verify(c, pin, now, allowWipe = false)

    @Synchronized
    private fun verify(c: Context, pin: String, now: Long, allowWipe: Boolean): Result {
        val p = prefs(c)
        val boot = bootCount(c)
        val state = throttle(p, now, boot)
        if (state.secondsLeft(now) > 0) return Result.LOCKED_OUT
        val h = hash(pin, salt(c))
        val result = when {
            h == p.getString("app", null) -> Result.OPEN
            allowWipe && h == p.getString("wipe", null) -> Result.WIPED
            else -> Result.WRONG
        }
        val next = if (result == Result.WRONG) state.failed(now, boot) else PinThrottle()
        // The next launch must see a failed attempt even if this process is stopped immediately.
        p.edit(commit = true) { writeThrottle(next) }
        return result
    }

    private fun bootCount(c: Context): Int = Settings.Global.getInt(c.contentResolver, Settings.Global.BOOT_COUNT, -1)

    private fun throttle(p: SharedPreferences, now: Long, boot: Int): PinThrottle {
        val stored = PinThrottle(
            p.getInt("wrong_tries", 0), p.getLong("locked_until", 0),
            p.getInt("lockout_boot", -1), p.getLong("lockout_recorded_at", 0),
        )
        val current = stored.current(now, boot)
        if (current != stored) p.edit(commit = true) { writeThrottle(current) }
        return current
    }

    private fun SharedPreferences.Editor.writeThrottle(state: PinThrottle): SharedPreferences.Editor =
        putInt("wrong_tries", state.failures).putLong("locked_until", state.until)
            .putInt("lockout_boot", state.boot).putLong("lockout_recorded_at", state.recordedAt)

    @Synchronized
    fun lockedForSeconds(c: Context, now: Long = SystemClock.elapsedRealtime()): Long =
        throttle(prefs(c), now, bootCount(c)).secondsLeft(now)

    /** Mesh messages timestamped at or before this are ignored (0 = never wiped). */
    fun wipedAt(c: Context): Long = prefs(c).getLong("wiped_at", 0L)
    internal fun hasPendingWipe(c: Context): Boolean = prefs(c).contains(PENDING_WIPE)

    // Keep-lists make new private files and preferences eligible for deletion by default.
    val KEEP_FILE_DIRS = setOf("models")
    val KEEP_PREFS = setOf("local_ai")

    private const val PRIVATE_ERASE =
        "BASTION destroys the encryption key for its library, mesh inbox, casualty log, TAK files and approved radios, " +
            "so their encrypted copies cannot be read. It deletes its other private data, both PINs and BASTION's docs " +
            "folders on phone storage and the SD card. Files that are deleted rather than encrypted, such as the docs " +
            "folders and copies made before encryption, may still be recoverable from flash storage. " +
            "Meshtastic, ATAK and Kiwix data and shared reference files (ZIMs, maps, speech and embedding models, " +
            "the kit and the AI model) are kept. Shared reference files are unencrypted by BASTION."

    internal fun wipeDescription(deviceOwner: Boolean): String = if (deviceOwner) {
        "The wipe PIN factory-resets this phone, erasing internal data including BASTION, Meshtastic, ATAK and Kiwix. " +
            "It deletes BASTION's docs folders from phone storage and the SD card. Reference files on the SD card, " +
            "including ZIMs and maps, are kept. If the reset fails, the BASTION-only wipe runs. $PRIVATE_ERASE"
    } else PRIVATE_ERASE

    /** Deletes document import folders on every available app media volume. */
    internal fun deleteMediaDocs(volumes: Iterable<File?>): Boolean {
        var allDeleted = true
        for (volume in volumes.filterNotNull()) {
            if (!File(volume, "docs").deleteRecursively()) allDeleted = false
        }
        return allDeleted
    }

    private fun wipe(c: Context): Result {
        val app = c.applicationContext
        val owner = DeviceManager.isOwner(app)
        if (owner && !hasPendingWipe(app)) {
            try {
                deleteDocs(app)
                DeviceManager.requestFactoryReset(app)
                return Result.RESET_REQUESTED
            } catch (e: Exception) {
                Log.w("BastionLock", "Android rejected the factory reset request", e)
            }
        }

        return try {
            val lockPrefs = prefs(app)
            val cutoff = lockPrefs.getLong(PENDING_WIPE, System.currentTimeMillis())
            check(lockPrefs.edit().putLong(PENDING_WIPE, cutoff).commit())
            cryptoErase(
                deleteKey = { DataKey.get(app).forget() },
                deleteData = { deletePrivateData(app) },
            )
            // Replace both PINs only after erasing storage. Reject notifications from before the wipe.
            replaceLockPrefs(lockPrefs, cutoff)
            if (owner) Result.RESET_FAILED else Result.WIPED
        } catch (_: Exception) {
            Log.w("BastionLock", "Could not complete the BASTION-only wipe")
            Result.WIPE_FAILED
        }
    }

    internal fun cryptoErase(deleteKey: () -> Unit, deleteData: () -> Unit) {
        deleteKey()
        deleteData()
    }

    @Suppress("DEPRECATION")
    private fun deleteDocs(app: Context) {
        if (!deleteMediaDocs(app.externalMediaDirs.asList())) {
            Log.w("BastionLock", "Could not remove every BASTION document import folder")
        }
    }

    @Suppress("DEPRECATION") // The import path includes removable app media volumes.
    private fun deletePrivateData(app: Context) {
        app.databaseList().forEach { name ->
            app.deleteDatabase(name)
            Files.deleteIfExists(app.getDatabasePath(name).toPath())
        }
        app.filesDir.listFiles()?.filterNot { it.name in KEEP_FILE_DIRS }?.forEach { check(it.deleteRecursively()) }
        File(app.applicationInfo.dataDir, "shared_prefs").list()?.asSequence()
            ?.map { it.removeSuffix(".bak") }
            ?.filter { it.endsWith(".xml") }
            ?.map { it.removeSuffix(".xml") }
            ?.distinct()
            ?.filterNot { it == PREFS || it in KEEP_PREFS }
            ?.forEach { name ->
                app.getSharedPreferences(name, Context.MODE_PRIVATE).edit(commit = true) { clear() }
                app.deleteSharedPreferences(name)
            }
        app.cacheDir.listFiles()?.forEach { check(it.deleteRecursively()) }
        app.noBackupFilesDir.listFiles()?.forEach { check(it.deleteRecursively()) }
        check(deleteMediaDocs(app.externalMediaDirs.asList())) { "Could not remove every BASTION document import folder" }
    }

    internal fun replaceLockPrefs(prefs: SharedPreferences, cutoff: Long) {
        check(prefs.edit().clear().putLong("wiped_at", cutoff).putBoolean("open_once", true).commit())
    }

    /** Restart to discard open database handles and in-memory copies of wiped data. */
    fun restartAfterWipe(c: Context, resetFailed: Boolean = false) {
        val launch = c.packageManager.getLaunchIntentForPackage(c.packageName)
            ?.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
        if (launch != null) {
            if (resetFailed) launch.putExtra(RESET_FAILED_EXTRA, true)
            c.startActivity(launch)
        }
        android.os.Process.killProcess(android.os.Process.myPid())
    }

    /** Check the session and consume the one-time reopen after a wipe. */
    @Synchronized
    fun needsPin(c: Context): Boolean {
        checkSession()
        val p = prefs(c)
        if (hasPendingWipe(c)) {
            when (wipe(c)) {
                Result.WIPED -> restartAfterWipe(c)
                Result.RESET_FAILED -> restartAfterWipe(c, resetFailed = true)
                else -> Unit
            }
            return true
        }
        DataKey.smallStoreIo.execute {
            runCatching { DataKey.get(c).clearOpenCache() }
                .onFailure { Log.w("BastionLock", "Could not clear temporary private files") }
        }
        ApprovedRadios.get(c)
        FlowSession.prepare(c)
        MeshInbox.prepare(c)
        if (p.getBoolean("open_once", false)) {
            p.edit(commit = true) { remove("open_once") }
            // Display the notice from the restarted process so it survives the old process exiting.
            val launch = (c as? Activity)?.intent
            if (launch?.getBooleanExtra(RESET_FAILED_EXTRA, false) == true) {
                launch.removeExtra(RESET_FAILED_EXTRA)
                Toast.makeText(c, "Phone reset failed. Used BASTION-only wipe.", Toast.LENGTH_LONG).show()
            }
            openSession()
            return false
        }
        return !open.value && p.contains("app")
    }
}
