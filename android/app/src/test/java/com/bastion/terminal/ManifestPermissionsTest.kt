package com.bastion.terminal

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * Every permission BASTION asks for is a deliberate, documented choice: a new one fails this test until it is added
 * here with its reason (2026-12-01, after lint found BiometricPrompt used without USE_BIOMETRIC).
 */
class ManifestPermissionsTest {
    private val main = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
    private val manifest = main.resolve("AndroidManifest.xml").readText()

    /** Permission -> why (owner decision or the feature that needs it). */
    private val allowed = mapOf(
        "android.permission.INTERNET" to "loopback TAK link only (owner 2026-11-22; NetworkGuardTest)",
        "android.permission.ACCESS_FINE_LOCATION" to "GPS position (nav/LocationSource)",
        "android.permission.ACCESS_COARSE_LOCATION" to "asked together with FINE on Android 12+ (ui/LocationAsk)",
        "android.permission.USE_BIOMETRIC" to "Settings' screen-lock gate through BiometricPrompt",
        "android.permission.RECORD_AUDIO" to "push-to-talk in Ask only (owner 2026-12-01, Vosk on the phone)",
        "android.permission.FOREGROUND_SERVICE" to "always-on BastionService (owner 2026-11-22)",
        "android.permission.FOREGROUND_SERVICE_SPECIAL_USE" to "BastionService type",
        "android.permission.FOREGROUND_SERVICE_LOCATION" to "BastionService location for @ locate",
        "android.permission.POST_NOTIFICATIONS" to "the service's permanent notification and TAK team alerts",
        "android.permission.VIBRATE" to "TAK team alerts: slow, quiet vibration played by BASTION (owner 2026-12-01)",
        "android.permission.REQUEST_INSTALL_PACKAGES" to "device manager installs kit APKs from the phone",
    )

    private fun declared(): Set<String> =
        Regex("""<uses-permission[^>]*android:name="([^"]+)"""").findAll(manifest).map { it.groupValues[1] }.toSet()

    @Test
    fun onlyTheListedPermissions() {
        assertEquals("a new permission needs a documented reason here", allowed.keys, declared())
    }

    @Test
    fun neverBluetoothOrAllFiles() {
        val d = declared()
        assertTrue("no Bluetooth: the phone's radio belongs to Meshtastic (CLAUDE.md)", d.none { "BLUETOOTH" in it })
        assertTrue("no MANAGE_EXTERNAL_STORAGE without a documented decision", "android.permission.MANAGE_EXTERNAL_STORAGE" !in d)
    }

    @Test
    fun biometricPromptNeedsItsPermission() {
        val usesPrompt = main.walkTopDown().filter { it.extension == "kt" }.any { "BiometricPrompt" in it.readText() }
        if (usesPrompt) assertTrue("BiometricPrompt throws without USE_BIOMETRIC", "android.permission.USE_BIOMETRIC" in declared())
    }
}
