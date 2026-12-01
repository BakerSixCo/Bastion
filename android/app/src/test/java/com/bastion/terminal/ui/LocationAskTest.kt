package com.bastion.terminal.ui

import android.Manifest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * Location is asked for the way Android requires, and a permanent "no" leads to Phone settings instead of a button that
 * silently does nothing (Android "Request location permissions" and "Handle permission denial").
 */
class LocationAskTest {
    @Test
    fun asksForPreciseAndApproximateTogether() {
        assertEquals(listOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION),
            LocationPermission.ASK.toList())
    }

    @Test
    fun blockedOnlyAfterAskingAndWithoutARationale() {
        assertFalse("never asked: ask", LocationPermission.blocked(granted = false, askedBefore = false, wouldExplain = false))
        assertFalse("turned down once: ask again", LocationPermission.blocked(false, askedBefore = true, wouldExplain = true))
        assertTrue("turned down for good: Phone settings", LocationPermission.blocked(false, askedBefore = true, wouldExplain = false))
        assertFalse("allowed: nothing to do", LocationPermission.blocked(granted = true, askedBefore = true, wouldExplain = false))
        assertEquals("Allow GPS", LocationPermission.action(false))
        assertEquals("Allow in Phone settings", LocationPermission.action(true))
    }

    /** Android 12+ ignores a request for precise location alone: no screen may ask that way again. */
    @Test
    fun noScreenAsksForPreciseAlone() {
        val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        val offenders = src.walkTopDown().filter { it.extension == "kt" }.filter { f ->
            Regex("""launch\(\s*(android\.)?Manifest\.permission\.ACCESS_FINE_LOCATION\s*\)""").containsMatchIn(f.readText())
        }.map { it.name }.toList()
        assertTrue("ask with rememberLocationAsk instead: $offenders", offenders.isEmpty())
    }
}
