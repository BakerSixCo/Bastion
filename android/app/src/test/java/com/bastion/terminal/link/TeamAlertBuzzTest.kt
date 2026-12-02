package com.bastion.terminal.link

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class TeamAlertBuzzTest {
    @Test
    fun slowLowAndAboutTenSeconds() {
        val t = TeamAlertBuzz.TIMINGS
        val a = TeamAlertBuzz.AMPLITUDES
        assertEquals(t.size, a.size)
        // About ten seconds, like a Wireless Emergency Alert's attention signal, then it stops.
        assertEquals(10_500L, t.sum())
        assertEquals(10_500L, TeamAlertBuzz.ON_OFF.sum())
        // Low: never above 100 of 255, with soft steps (no jump from rest to the hold strength).
        assertTrue(a.all { it in 0..100 })
        for (i in 1 until a.size) assertTrue("soft step at $i", a[i] == 0 || a[i - 1] == 0 && a[i] <= 45 || kotlin.math.abs(a[i] - a[i - 1]) <= 55)
        // Slow: each pulse is felt for 800 ms with a 700 ms rest.
        val on = t.indices.filter { a[it] > 0 }.sumOf { t[it] }
        assertEquals(TeamAlertBuzz.PULSES * 800L, on)
    }
}
