package com.bastion.terminal.security

import android.content.Context
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith


/**
 * PIN checks on a real device (PBKDF2, SharedPreferences). The wipe itself is
 * NOT executed here — this runs inside the installed app and would erase the
 * emulator's real library. Only isolated preferences are used to check the post-wipe keys.
 */
@RunWith(AndroidJUnit4::class)
class AppLockTest {
    @Test
    fun pinsAreHashedCheckedAndDistinct() {
        val ctx = InstrumentationRegistry.getInstrumentation().targetContext
        val prefs = ctx.getSharedPreferences("lock", Context.MODE_PRIVATE)
        val saved = prefs.all.toMap()
        try {
            prefs.edit().clear().commit()
            assertFalse(AppLock.hasAppPin(ctx))
            assertTrue(AppLock.validPin("4821") && !AppLock.validPin("12") && !AppLock.validPin("12ab"))

            AppLock.setAppPin(ctx, "4821")
            assertTrue(AppLock.hasAppPin(ctx))
            assertTrue(AppLock.checkAppPin(ctx, "4821"))
            assertFalse(AppLock.checkAppPin(ctx, "4822"))
            // The PIN itself is never stored.
            assertFalse(prefs.all.values.any { it.toString().contains("4821") })

            // The wipe PIN must differ from the app PIN.
            assertFalse(AppLock.setWipePin(ctx, "4821"))
            assertTrue(AppLock.setWipePin(ctx, "9900"))
            assertTrue(AppLock.isWipePin(ctx, "9900"))
            assertFalse(AppLock.isWipePin(ctx, "4821"))

            // Wrong PINs: refused, and locked out after five.
            repeat(5) { assertEquals(AppLock.Result.WRONG, AppLock.submit(ctx, "0000", now = 1_000L)) }
            assertEquals(5, prefs.getInt("wrong_tries", 0))
            assertEquals(31_000L, prefs.getLong("locked_until", 0L))
            AppLock.lockSession()
            assertTrue(AppLock.needsPin(ctx))
            assertEquals(AppLock.Result.LOCKED_OUT, AppLock.confirm(ctx, "4821", now = 2_000L))
            assertEquals(AppLock.Result.LOCKED_OUT, AppLock.submit(ctx, "4821", now = 2_000L))
            assertEquals(AppLock.Result.OPEN, AppLock.submit(ctx, "4821", now = 1_000L + 31_000L))
            assertEquals(0, prefs.getInt("wrong_tries", -1))

            // Removing the wipe PIN keeps the app PIN; the old wipe PIN is then just a wrong PIN.
            AppLock.clearWipePin(ctx)
            assertFalse(AppLock.hasWipePin(ctx))
            assertTrue(AppLock.checkAppPin(ctx, "4821"))
            assertEquals(AppLock.Result.WRONG, AppLock.submit(ctx, "9900", now = 100_000_000L))

            // Later PIN changes must not let old Meshtastic notifications back in.
            assertTrue(prefs.edit().putLong("wiped_at", 42L).commit())
            AppLock.clearPins(ctx)
            assertFalse(AppLock.hasAppPin(ctx))
            assertEquals(42L, AppLock.wipedAt(ctx))
        } finally {
            prefs.edit().clear().apply {
                for ((key, value) in saved) when (value) {
                    is String -> putString(key, value)
                    is Int -> putInt(key, value)
                    is Long -> putLong(key, value)
                    is Boolean -> putBoolean(key, value)
                }
            }.commit()
            AppLock.lockSession()
        }
    }

    @Test
    fun postWipePreferencesContainOnlyTheCutoffAndOneTimeReopen() {
        // The app's own context with a throwaway file: the test APK's context is not writable from the app's process.
        val ctx = InstrumentationRegistry.getInstrumentation().targetContext
        val name = "app-lock-wipe-test"
        val prefs = ctx.getSharedPreferences(name, Context.MODE_PRIVATE)
        try {
            assertTrue(prefs.edit().putString("app", "old-app-hash").putString("wipe", "old-wipe-hash")
                .putString("salt", "old-salt").putInt("wrong_tries", 5).putLong("wiped_at", 7L)
                .putBoolean("some_future_setting", true).commit())
            AppLock.replaceLockPrefs(prefs, cutoff = 42L)
            assertEquals(mapOf("wiped_at" to 42L, "open_once" to true), prefs.all)
        } finally {
            ctx.deleteSharedPreferences(name)
        }
    }
}
