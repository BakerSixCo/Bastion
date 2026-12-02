package com.bastion.terminal.nav

import android.content.Intent
import android.os.Build
import android.speech.RecognitionSupport
import android.speech.RecognitionSupportCallback
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

/**
 * Gap plan 4.4, the check before any speech-input code: does this phone have an on-device recogniser, and is English
 * installed for it? Reads only: no microphone, no audio, no download (never `triggerModelDownload`). Logs a summary
 * under "SpeechCheck".
 */
@RunWith(AndroidJUnit4::class)
class SpeechCapabilityDeviceTest {
    @Test
    fun onDeviceRecognitionAndEnglishPack() {
        val ctx = InstrumentationRegistry.getInstrumentation().targetContext
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) {
            Log.i(TAG, "sdk=${Build.VERSION.SDK_INT}: on-device recognition needs Android 12")
            return
        }
        val available = SpeechRecognizer.isOnDeviceRecognitionAvailable(ctx)
        Log.i(TAG, "onDeviceAvailable=$available anyRecognizer=${SpeechRecognizer.isRecognitionAvailable(ctx)}")
        if (!available || Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) return

        val done = CountDownLatch(1)
        var summary = "no answer"
        val executor = Executors.newSingleThreadExecutor()
        lateinit var recognizer: SpeechRecognizer
        InstrumentationRegistry.getInstrumentation().runOnMainSync {
            recognizer = SpeechRecognizer.createOnDeviceSpeechRecognizer(ctx)
            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US")
            recognizer.checkRecognitionSupport(intent, executor, object : RecognitionSupportCallback {
                override fun onSupportResult(s: RecognitionSupport) {
                    summary = "installed=${s.installedOnDeviceLanguages} pending=${s.pendingOnDeviceLanguages} " +
                        "supportedNotInstalled=${s.supportedOnDeviceLanguages.size} online=${s.onlineLanguages.size}"
                    done.countDown()
                }
                override fun onError(error: Int) { summary = "checkRecognitionSupport error $error"; done.countDown() }
            })
        }
        assertTrue("the recogniser answered within 20 s", done.await(20, TimeUnit.SECONDS))
        Log.i(TAG, summary)
        InstrumentationRegistry.getInstrumentation().runOnMainSync { recognizer.destroy() }
        executor.shutdown()
    }

    private companion object { const val TAG = "SpeechCheck" }
}
