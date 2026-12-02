package com.bastion.terminal.speech

import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.vosk.Model
import org.vosk.Recognizer

/**
 * Vosk on this phone, without the microphone: three questions spoken by Windows' offline voice (synthetic speech,
 * 16 kHz WAV in the test assets) go through the same Model and Recognizer push-to-talk uses. Proves the native
 * library loads (JNA, 16 KB-aligned build) and that the model recognises plain questions. Skipped when the speech model
 * is not on the device. Logs each transcript under "VoskCheck". Synthetic speech is easier than a person outdoors:
 * this is a floor, not the field accuracy (gap plan 4.5).
 */
@RunWith(AndroidJUnit4::class)
class VoskDeviceTest {
    private val cases = mapOf(
        "burn" to listOf("treat", "burn"),
        "water" to listOf("purify", "water"),
        "north" to listOf("find", "north", "night"),
    )

    @Test
    fun syntheticQuestionsAreRecognisedOnThePhone() {
        val target = InstrumentationRegistry.getInstrumentation().targetContext
        val dir = PushToTalk.get(target).modelDir()
        assumeTrue("no speech model on this device", dir != null)
        val assets = InstrumentationRegistry.getInstrumentation().context.assets
        val started = System.nanoTime()
        Model(dir!!.absolutePath).use { model ->
            Log.i(TAG, "model loaded in ${(System.nanoTime() - started) / 1_000_000} ms from ${dir.name}")
            for ((name, words) in cases) {
                val wav = assets.open("speech/$name.wav").use { it.readBytes() }
                val pcm = wav.copyOfRange(44, wav.size) // 16-bit mono 16 kHz after the standard 44-byte header
                val t0 = System.nanoTime()
                val text = Recognizer(model, PushToTalk.RATE).use { rec ->
                    var i = 0
                    while (i < pcm.size) {
                        val n = minOf(4096, pcm.size - i)
                        rec.acceptWaveForm(pcm.copyOfRange(i, i + n), n)
                        i += n
                    }
                    SpeechText.from(rec.finalResult).orEmpty()
                }
                Log.i(TAG, "$name: \"$text\" in ${(System.nanoTime() - t0) / 1_000_000} ms")
                assertTrue("$name heard as \"$text\"", words.all { it in text.split(' ') })
            }
        }
    }

    private companion object { const val TAG = "VoskCheck" }
}
