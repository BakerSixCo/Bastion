package com.bastion.terminal.device

import android.app.admin.DevicePolicyManager
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * Kiosk mode must never trap the user in one app. On the S24+ (2026-12-02) "Lock phone to BASTION" left ATAK, full
 * screen, with no Home or Recent button: Android's lock-task default is the power menu only. A kiosk of several apps
 * keeps Home (BASTION is the home screen) and Recent, plus notifications so alerts are seen from a companion app.
 */
class KioskFeaturesTest {
    private val f = DeviceManager.KIOSK_FEATURES

    private fun has(bit: Int) = f and bit == bit

    @Test
    fun kioskKeepsHomeRecentPowerMenuAndNotifications() {
        assertTrue("Home", has(DevicePolicyManager.LOCK_TASK_FEATURE_HOME))
        assertTrue("Recent (Android requires Home with it)", has(DevicePolicyManager.LOCK_TASK_FEATURE_OVERVIEW))
        assertTrue("power menu (emergency call)", has(DevicePolicyManager.LOCK_TASK_FEATURE_GLOBAL_ACTIONS))
        assertTrue("notifications (Android requires Home with it)", has(DevicePolicyManager.LOCK_TASK_FEATURE_NOTIFICATIONS))
        assertTrue("status bar system info", has(DevicePolicyManager.LOCK_TASK_FEATURE_SYSTEM_INFO))
    }

    @Test
    fun kioskNeverAllowsTheKeyguardToBeBypassed() {
        assertEquals(0, f and DevicePolicyManager.LOCK_TASK_FEATURE_KEYGUARD)
    }

    @Test
    fun theFeaturesAreAppliedWheneverKioskPackagesAre() {
        val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        val dm = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith("device/DeviceManager.kt") }.readText()
        val start = dm.indexOf("fun refreshKiosk(")
        val body = dm.substring(start, dm.indexOf("\n    }", start))
        assertTrue("refreshKiosk must set the lock-task features", "setLockTaskFeatures(admin(c), KIOSK_FEATURES)" in body)
    }
}
