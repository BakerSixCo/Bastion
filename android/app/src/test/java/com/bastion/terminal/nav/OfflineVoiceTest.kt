package com.bastion.terminal.nav

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * Directions are spoken only with a voice that needs no network (gap plan 4a, 2026-12-01): a network voice would hand
 * the words to another app that may send them out.
 */
class OfflineVoiceTest {
    private fun v(name: String, lang: String = "en", country: String = "US", network: Boolean = false, notInstalled: Boolean = false, q: Int = 300) =
        OfflineVoice.Option(name, lang, country, network, notInstalled, q)

    @Test
    fun aNetworkOrMissingVoiceIsNeverChosen() {
        assertNull("only network voices: silent", OfflineVoice.pick(listOf(v("cloud", network = true, q = 500))))
        assertNull("only a voice still to download: silent", OfflineVoice.pick(listOf(v("pack", notInstalled = true))))
        assertNull("no English voice: silent", OfflineVoice.pick(listOf(v("de", lang = "de"))))
        assertNull("nothing at all: silent", OfflineVoice.pick(emptyList()))
    }

    @Test
    fun theBestInstalledLocalVoiceWins() {
        val voices = listOf(
            v("cloud-best", network = true, q = 500),
            v("gb-local", country = "GB", q = 400),
            v("us-low", q = 200),
            v("us-high", q = 400),
        )
        assertEquals("us-high", OfflineVoice.pick(voices)?.name)
        assertEquals("another country beats nothing", "gb-local", OfflineVoice.pick(listOf(v("gb-local", country = "GB"), v("x", network = true)))?.name)
    }

    @Test
    fun routeSessionSpeaksOnlyWithTheOfflineVoice() {
        val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        val rs = src.resolve("java/com/bastion/terminal/ui/RouteSession.kt").readText()
        assertTrue("say() waits for an offline voice", "if (voiceOn && offlineVoiceReady) tts?.speak(" in rs)
        assertTrue("the voice is chosen by OfflineVoice.pick", "OfflineVoice.pick(options)" in rs)
        assertTrue("no other place speaks", src.walkTopDown().filter { it.extension == "kt" && it.name != "RouteSession.kt" }
            .none { ".speak(" in it.readText() && "TextToSpeech" in it.readText() })
        assertTrue("TTS engines are visible on Android 11+", "android.intent.action.TTS_SERVICE" in src.resolve("AndroidManifest.xml").readText())
    }
}
