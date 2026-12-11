package com.bastion.terminal.ui

import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Wiring checks. Actual capture and task thumbnails are checked on Android. */
class SecureScreenTest {
    private val src = sequenceOf(File("src/main/java"), File("app/src/main/java")).first { it.isDirectory }
    private fun read(file: String) = src.walkTopDown().first { it.name == file }.readText()

    @Test
    fun sensitiveSurfacesProtectTheirWindow() {
        val screens = mapOf(
            "LockUi.kt" to "fun LockScreen(",
            "MeshScreen.kt" to "fun MeshScreen(",
            "EmergencyScreen.kt" to "private fun LogView(",
            "LibraryScreen.kt" to "fun LibraryScreen(",
            "ReaderScreen.kt" to "fun ReaderScreen(",
            "GuidesScreen.kt" to "private fun LibrarySearch(",
        )
        for ((file, function) in screens) {
            val body = read(file).substringAfter(function, "").substringBefore("\n}")
            assertTrue(file, "SecureScreen(" in body)
        }
        val flags = read("SecureScreen.kt")
        assertTrue("addFlags(FLAG_SECURE)" in flags && "clearFlags(FLAG_SECURE)" in flags)
        assertTrue("SecureFlagPolicy.SecureOn" in read("MeshReplyDialog.kt"))
        assertTrue("SecureFlagPolicy.SecureOn" in read("MeshCompose.kt"))
    }

    @Test
    fun leavingTheActivityRevokesTheSessionBeforeStopReturns() {
        val stop = read("MainActivity.kt").substringAfter("override fun onStop()").substringBefore("\n    }")
        assertTrue("AppLock.lockSession()" in stop && "super.onStop()" in stop)
    }
}
