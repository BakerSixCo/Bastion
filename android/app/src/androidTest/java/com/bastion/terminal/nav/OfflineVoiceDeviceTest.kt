package com.bastion.terminal.nav

import android.speech.tts.TextToSpeech
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/**
 * Which voices this phone has, and whether BASTION would speak (gap plan 4.4: the main voice risk on a phone with no
 * Google account). Reads only; logs a summary under "OfflineVoice" (no text is spoken).
 */
@RunWith(AndroidJUnit4::class)
class OfflineVoiceDeviceTest {
    @Test
    fun listsVoicesAndNeverPicksANetworkOne() {
        val ctx = InstrumentationRegistry.getInstrumentation().targetContext
        val ready = CountDownLatch(1)
        var status = TextToSpeech.ERROR
        lateinit var tts: TextToSpeech
        InstrumentationRegistry.getInstrumentation().runOnMainSync {
            tts = TextToSpeech(ctx) { s -> status = s; ready.countDown() }
        }
        assertTrue("the speech engine answered within 20 s", ready.await(20, TimeUnit.SECONDS))
        try {
            val voices = if (status == TextToSpeech.SUCCESS) tts.voices?.toList().orEmpty() else emptyList()
            val options = voices.map {
                OfflineVoice.Option(it.name, it.locale.language, it.locale.country, it.isNetworkConnectionRequired,
                    it.features?.contains(OfflineVoice.NOT_INSTALLED) == true, it.quality)
            }
            val en = options.filter { it.language == "en" }
            val chosen = OfflineVoice.pick(options)
            Log.i("OfflineVoice", "engine=${tts.defaultEngine} status=$status voices=${options.size} en=${en.size} " +
                "enLocal=${en.count { !it.network && !it.notInstalled }} enNetwork=${en.count { it.network }} " +
                "enNotInstalled=${en.count { it.notInstalled }} chosen=${chosen?.name ?: "none (silent)"}")
            if (chosen != null) assertFalse("never a network voice", chosen.network || chosen.notInstalled)
        } finally {
            tts.shutdown()
        }
    }
}
