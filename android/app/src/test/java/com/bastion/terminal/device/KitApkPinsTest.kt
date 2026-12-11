package com.bastion.terminal.device

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class KitApkPinsTest {
    private val manifest = generateSequence(File(".").canonicalFile) { it.parentFile }
        .map { File(it, "tools/kit-manifest.json") }.first { it.isFile }.readText()

    @Test
    fun allKitAppsHavePinsAndBothIdentityChecksMustMatch() {
        val pins = KitApkPins.parse(manifest)
        val items = JSONObject(manifest).getJSONArray("items")
        val apps = (0 until items.length()).map(items::getJSONObject).filter { it.getString("kind") == "app" }
        assertEquals(
            setOf("com.geeksville.mesh", "com.atakmap.app.civ", "org.kiwix.kiwixmobile.standalone", "org.fdroid.fdroid"),
            apps.map { it.getString("package") }.toSet(),
        )
        for (app in apps) {
            val appId = app.getString("package")
            val cert = app.getString("signing_cert_sha256")
            val pin = checkNotNull(pins.find(app.getString("sha256")))
            assertTrue(pin.matches(appId, listOf(cert)))
            assertFalse(pin.matches("com.example.other", listOf(cert)))
            assertFalse(pin.matches(appId, listOf("0".repeat(64))))
            assertFalse(pin.matches(appId, emptyList()))
            assertFalse(pin.matches(appId, listOf(cert, "0".repeat(64))))
        }
        assertNull(pins.find("0".repeat(64)))
        assertEquals("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            KitApkPins.sha256("abc".toByteArray()))
    }

    @Test(expected = IllegalArgumentException::class)
    fun malformedCertificatePinRejectsTheManifest() {
        val json = JSONObject(manifest)
        val items = json.getJSONArray("items")
        (0 until items.length()).map(items::getJSONObject).first { it.getString("kind") == "app" }
            .put("signing_cert_sha256", "")
        KitApkPins.parse(json.toString())
    }
}
