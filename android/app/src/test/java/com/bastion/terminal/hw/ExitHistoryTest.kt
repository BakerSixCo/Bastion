package com.bastion.terminal.hw

import android.app.ApplicationExitInfo
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Gap plan 5f: the exit record names each exit plainly and never carries the system's description text. */
class ExitHistoryTest {
    @Test
    fun everyAndroidReasonHasItsWords() {
        // The constants are inlined from the SDK at compile time, so this checks ExitHistory's numbers.
        val expected = mapOf(
            ApplicationExitInfo.REASON_EXIT_SELF to "closed itself",
            ApplicationExitInfo.REASON_SIGNALED to "stopped by a signal",
            ApplicationExitInfo.REASON_LOW_MEMORY to "low memory",
            ApplicationExitInfo.REASON_CRASH to "crash",
            ApplicationExitInfo.REASON_CRASH_NATIVE to "native crash",
            ApplicationExitInfo.REASON_ANR to "not responding (ANR)",
            ApplicationExitInfo.REASON_INITIALIZATION_FAILURE to "failed to start",
            ApplicationExitInfo.REASON_PERMISSION_CHANGE to "a permission changed",
            ApplicationExitInfo.REASON_EXCESSIVE_RESOURCE_USAGE to "used too many resources",
            ApplicationExitInfo.REASON_USER_REQUESTED to "force-stopped or closed from Recents",
            ApplicationExitInfo.REASON_USER_STOPPED to "stopped by the user",
            ApplicationExitInfo.REASON_DEPENDENCY_DIED to "something it needs stopped",
            ApplicationExitInfo.REASON_OTHER to "other",
            ApplicationExitInfo.REASON_FREEZER to "frozen by Android",
            ApplicationExitInfo.REASON_PACKAGE_STATE_CHANGE to "app turned off or on",
            ApplicationExitInfo.REASON_PACKAGE_UPDATED to "updated",
            ApplicationExitInfo.REASON_UNKNOWN to "unknown",
        )
        for ((code, words) in expected) assertEquals("reason $code", words, ExitHistory.reasonText(code))
    }

    @Test
    fun theReportListsExitsAndSaysWhenThereAreNone() {
        assertEquals(listOf("App exits · none recorded by Android."), ExitHistory.describeLines(emptyList(), 36))
        assertEquals(listOf("App exits · Android 11 or newer keeps this record."), ExitHistory.describeLines(null, 29))
        val lines = ExitHistory.describeLines(listOf(AppExit(0L, "crash", 0, 100), AppExit(0L, "low memory", 0, 400)), 36)
        assertEquals(3, lines.size)
        assertTrue(lines[1].endsWith(" · crash"))
        assertTrue(lines[2].endsWith(" · low memory"))
    }

    @Test
    fun theSystemDescriptionIsNeverRead() {
        val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
            .resolve("java/com/bastion/terminal/hw/ExitHistory.kt").readText()
        assertFalse("description can hold an exception message (user text)", ".description" in src || "getDescription" in src)
        assertFalse("no stack traces either", "traceInputStream" in src || "getTraceInputStream" in src)
    }
}
