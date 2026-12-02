package com.bastion.terminal.speech

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.vosk.Model
import org.vosk.Recognizer
import org.vosk.android.RecognitionListener
import org.vosk.android.SpeechService
import java.io.File

/**
 * Push-to-talk for Ask (gap plan 4b; owner 12-01: RECORD_AUDIO, push-to-talk only, Vosk). One phrase per press: the
 * microphone opens on the person's tap and closes at the end of the phrase, on a second tap, or after [MAX_MS]. No
 * wake word, no listening in the background, no audio stored or sent: Vosk works on this phone, in memory.
 */
class PushToTalk private constructor(private val app: Context) {
    sealed interface State {
        data class NoModel(val reason: String) : State
        data object Idle : State
        data object Loading : State
        data class Listening(val partial: String) : State
        data class Heard(val text: String) : State
        data class Failed(val reason: String) : State
    }

    private val _state = MutableStateFlow<State>(State.Idle)
    val state: StateFlow<State> = _state
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private var model: Model? = null
    private var recognizer: Recognizer? = null
    private var service: SpeechService? = null
    private var focus: AudioFocusRequest? = null

    @Suppress("DEPRECATION")
    fun modelDir(): File? = SpeechModels.find(app.externalMediaDirs.filterNotNull())

    /** Re-checks for the model (after the kit is copied); leaves a phrase in progress alone. */
    fun refresh() {
        if (_state.value is State.Listening || _state.value is State.Loading) return
        _state.value = if (modelDir() == null) State.NoModel(SpeechText.NO_MODEL) else State.Idle
    }

    fun micAllowed(): Boolean =
        app.checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED

    /** Opens the microphone for one phrase. The caller has asked for the permission already. */
    @SuppressLint("MissingPermission")
    fun start() {
        if (_state.value is State.Listening || _state.value is State.Loading) return
        if (!micAllowed()) { _state.value = State.Failed("The microphone is not allowed."); return }
        val dir = modelDir() ?: run { _state.value = State.NoModel(SpeechText.NO_MODEL); return }
        _state.value = State.Loading
        scope.launch {
            val m = model ?: withContext(Dispatchers.IO) { runCatching { Model(dir.absolutePath) }.getOrNull() }
                ?.also { model = it }
            if (m == null) { _state.value = State.Failed("The speech model could not be opened."); return@launch }
            try {
                val rec = Recognizer(m, RATE).also { recognizer = it }
                val svc = SpeechService(rec, RATE).also { service = it }
                takeFocus()
                _state.value = State.Listening("")
                svc.startListening(listener, MAX_MS)
            } catch (e: Exception) {
                release()
                _state.value = State.Failed("The microphone could not be opened.")
            }
        }
    }

    /** Second tap: closes the microphone and keeps what was heard. */
    fun stop() {
        val svc = service
        if (svc != null) svc.stop() else if (_state.value is State.Listening) finish(null)
    }

    /** The screen took the text or showed the problem. */
    fun consumed() {
        if (_state.value is State.Heard || _state.value is State.Failed) _state.value = State.Idle
    }

    private val listener = object : RecognitionListener {
        override fun onPartialResult(hypothesis: String?) {
            if (_state.value is State.Listening) _state.value = State.Listening(SpeechText.from(hypothesis).orEmpty())
        }
        override fun onResult(hypothesis: String?) = finish(SpeechText.from(hypothesis)) // the phrase ended
        override fun onFinalResult(hypothesis: String?) = finish(SpeechText.from(hypothesis))
        override fun onError(exception: Exception?) {
            release()
            _state.value = State.Failed("The microphone stopped.")
        }
        override fun onTimeout() { service?.stop() }
    }

    private fun finish(text: String?) {
        val now = _state.value as? State.Listening ?: return
        val heard = text ?: now.partial.ifBlank { null }
        runCatching { service?.cancel() }
        release()
        _state.value = if (heard == null) State.Failed("Nothing was heard. Try again, closer to the phone.") else State.Heard(heard)
    }

    private fun release() {
        runCatching { service?.shutdown() }
        service = null
        runCatching { recognizer?.close() }
        recognizer = null
        dropFocus()
    }

    /** Pauses other sound (route directions, media) while listening: Android's transient audio focus. */
    private fun takeFocus() {
        val am = app.getSystemService(AudioManager::class.java) ?: return
        val req = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_EXCLUSIVE)
            .setAudioAttributes(
                AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANT)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build(),
            )
            .build()
        if (am.requestAudioFocus(req) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED) focus = req
    }

    private fun dropFocus() {
        val req = focus ?: return
        app.getSystemService(AudioManager::class.java)?.abandonAudioFocusRequest(req)
        focus = null
    }

    companion object {
        const val RATE = 16_000f
        const val MAX_MS = 12_000

        // Holds the application context only (get() passes applicationContext), which lives as long as the process.
        @SuppressLint("StaticFieldLeak")
        @Volatile private var inst: PushToTalk? = null
        fun get(context: Context): PushToTalk =
            inst ?: synchronized(this) { inst ?: PushToTalk(context.applicationContext).also { inst = it } }
    }
}
