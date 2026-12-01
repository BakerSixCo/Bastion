package com.bastion.terminal.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** The device-manager controls ask for the app PIN, else the phone's screen lock, else say they are open to anyone. */
class AdminGateTest {
    @Test
    fun appPinFirstThenScreenLockThenOpenWithAWarning() {
        assertEquals(AdminGateKind.APP_PIN, AdminGateKind.of(appPin = true, screenLock = true))
        assertEquals(AdminGateKind.APP_PIN, AdminGateKind.of(appPin = true, screenLock = false))
        assertEquals(AdminGateKind.SCREEN_LOCK, AdminGateKind.of(appPin = false, screenLock = true))
        assertEquals(AdminGateKind.NONE, AdminGateKind.of(appPin = false, screenLock = false))
        assertTrue("open controls are said to be open", "anyone holding this phone" in AdminGateKind.NO_LOCK_WARNING)
    }
}
