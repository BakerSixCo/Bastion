package com.bastion.terminal.security

import org.junit.Assert.assertEquals
import org.junit.Test

class PinTimingTest {
    @Test
    fun interactionExtendsAnOpenSessionButCannotReviveAnExpiredOne() {
        val session = PinSession()
        val start = 42L
        val deadline = start + PinSession.TIMEOUT_MS
        session.open(start)
        assertEquals(1L, session.remaining(deadline - 1))
        session.interact(deadline - 1)
        assertEquals(PinSession.TIMEOUT_MS - 1, session.remaining(deadline))
        val expired = deadline - 1 + PinSession.TIMEOUT_MS
        session.interact(expired)
        assertEquals(0L, session.remaining(expired))
    }

    @Test
    fun stoppingTheActivityDiscardsTheOpenSessionImmediately() {
        val session = PinSession()
        session.open(42)
        session.lock()
        session.interact(43)
        assertEquals(0L, session.remaining(43))
    }

    @Test
    fun restoringSavedFailuresAndDeadlinePreservesThePenalty() {
        val now = 1_000L
        val boot = 12
        val firstFour = (1..4).fold(PinThrottle()) { state, _ -> state.failed(now, boot) }
        assertEquals(0L, firstFour.secondsLeft(now))
        val fifth = firstFour.copy().current(now, boot).failed(now, boot)
        assertEquals(30L, fifth.copy().current(now + 1, boot).secondsLeft(now + 1))
        val elapsed = now + 30_000
        val expired = fifth.copy().current(elapsed, boot)
        assertEquals(0L, expired.secondsLeft(elapsed))
        assertEquals(60L, expired.failed(elapsed, boot).secondsLeft(elapsed))
    }

    @Test
    fun rebootRearmsAnOutstandingPenaltyInTheNewElapsedTimeEpoch() {
        val state = PinThrottle(failures = 4).failed(300_000, 2)
        val reboot = state.copy().current(10_000, 3)
        assertEquals(30L, reboot.secondsLeft(10_000))
        assertEquals(1L, reboot.copy().current(39_999, 3).secondsLeft(39_999))
        assertEquals(0L, reboot.copy().current(40_000, 3).secondsLeft(40_000))
        // BOOT_COUNT may be unavailable. An observed elapsed-time rollback still rearms the penalty.
        assertEquals(30L, state.copy(boot = -1).current(10_000, -1).secondsLeft(10_000))
    }

    @Test
    fun persistentFailuresKeepTheExistingPenaltyCeiling() {
        var state = PinThrottle()
        var now = 1_000L
        repeat(20) {
            state = state.current(now, 12).failed(now, 12)
            now = maxOf(now, state.until)
        }
        assertEquals(32 * 60L, state.failed(now, 12).secondsLeft(now))
    }
}
