package com.bastion.terminal.security

import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.provider.Settings
import android.util.Base64
import androidx.core.content.edit
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.io.File
import java.security.SecureRandom
import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec

/**
 * Optional app PIN and **wipe PIN** (owner decision 2026-11-22).
 *
 * - App PIN: asked when BASTION opens.
 * - Wipe PIN: entered in the same box, it erases BASTION's private data
 *   (library, packs, mesh inbox, approved radios, TAK certificates,
 *   settings) and then opens BASTION as if nothing happened — an empty app,
 *   same PIN screen next time. It cannot be undone.
 * - Not erased: the AI model and offline reference (ZIM) files — public
 *   content, and large to replace in the field.
 *
 * PINs are never stored: only salted PBKDF2 hashes. This is a lock on the
 * app, not disk encryption — Android's own storage encryption (screen lock)
 * is what protects the files at rest.
 */
object AppLock {
    enum class Result { OPEN, WIPED, WRONG, LOCKED_OUT }

    private const val PREFS = "lock"
    private const val ITERATIONS = 120_000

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
        prefs(c).edit(commit = true) { clear() }
        lockSession()
    }

    /** Checks without side effects (used by the settings dialogs; never wipes). */
    fun checkAppPin(c: Context, pin: String): Boolean = hash(pin, salt(c)) == prefs(c).getString("app", null)

    fun isWipePin(c: Context, pin: String): Boolean = hash(pin, salt(c)) == prefs(c).getString("wipe", null)

    fun clearWipePin(c: Context) = prefs(c).edit().remove("wipe").apply()

    /** Checks a PIN typed on the lock screen. A wipe PIN erases and reports [Result.WIPED]. */
    @Synchronized
    fun submit(c: Context, pin: String, now: Long = SystemClock.elapsedRealtime()): Result {
        val result = verify(c, pin, now, allowWipe = true)
        if (result == Result.OPEN) openSession()
        if (result == Result.WIPED) wipe(c)
        return result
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

    /**
     * What a wipe **keeps**; everything else BASTION stored is erased. Keeping a short
     * keep-list (instead of a list of things to delete) means new private data added later
     * is wiped by default.
     */
    /** Mesh messages timestamped at or before this are ignored (0 = never wiped). */
    fun wipedAt(c: Context): Long = prefs(c).getLong("wiped_at", 0L)

    val KEEP_FILE_DIRS = setOf("models")
    val KEEP_PREFS = setOf("lock", "local_ai")

    /** Erases BASTION's private data. Keeps the PINs, the AI model and ZIM files. */
    fun wipe(c: Context) {
        val app = c.applicationContext
        app.databaseList().forEach { app.deleteDatabase(it) }
        app.filesDir.listFiles()?.filterNot { it.name in KEEP_FILE_DIRS }?.forEach { it.deleteRecursively() }
        File(app.applicationInfo.dataDir, "shared_prefs").listFiles()?.forEach { f ->
            val name = f.name.removeSuffix(".xml")
            if (name !in KEEP_PREFS) {
                app.getSharedPreferences(name, Context.MODE_PRIVATE).edit(commit = true) { clear() }
                f.delete()
            }
        }
        app.cacheDir.listFiles()?.forEach { it.deleteRecursively() }
        // Messages announced before this moment must never be read back in: a Meshtastic
        // notification still on screen was re-ingested after a wipe (found on emulator).
        prefs(c).edit(commit = true) { putLong("wiped_at", System.currentTimeMillis()) }
    }

    /**
     * After a wipe the open database handles and in-memory lists still hold
     * old data, so the process is restarted. A one-time flag opens the app
     * straight away — to an onlooker the PIN simply worked.
     */
    fun restartAfterWipe(c: Context) {
        prefs(c).edit(commit = true) { putBoolean("open_once", true) }
        val i = c.packageManager.getLaunchIntentForPackage(c.packageName)
            ?.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
        if (i != null) c.startActivity(i)
        android.os.Process.killProcess(android.os.Process.myPid())
    }

    /** Check the session and consume the one-time reopen after a wipe. */
    @Synchronized
    fun needsPin(c: Context): Boolean {
        checkSession()
        if (open.value || !hasAppPin(c)) return false
        val p = prefs(c)
        if (p.getBoolean("open_once", false)) {
            p.edit(commit = true) { remove("open_once") }
            openSession()
            return false
        }
        return true
    }
}
