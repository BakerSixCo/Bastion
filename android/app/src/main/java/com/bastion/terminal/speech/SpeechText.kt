package com.bastion.terminal.speech

import org.json.JSONObject

/**
 * Turning the recogniser's output into question text (gap plan 4.3). Vosk answers in JSON: `{"text": "..."}` for a
 * finished phrase, `{"partial": "..."}` while listening. Pure, JVM-tested (SpeechTextTest).
 *
 * A transcript is model output: it only ever goes into the Guides filter or library search's question box, shown and
 * editable, never onto the radio (owner 12-01: no dictation into radio messages).
 */
object SpeechText {
    /** What the small model often "hears" in noise; alone, it is not a question. */
    private val FILLERS = setOf("the", "a", "uh", "um", "huh", "hmm", "ah", "oh", "and")

    /** The words in a Vosk result or partial result; null when nothing usable was said. */
    fun from(json: String?): String? {
        if (json.isNullOrBlank()) return null
        val o = runCatching { JSONObject(json) }.getOrNull() ?: return null
        val raw = o.optString("text").ifBlank { o.optString("partial") }
        val text = raw.trim().replace(Regex("\\s+"), " ")
        return text.takeUnless { it.isEmpty() || it.lowercase() in FILLERS }
    }

    /** Shown beside the microphone and on the permission request. */
    const val PRIVACY = "BASTION listens only while the microphone button is on. Speech is turned into text on this " +
        "phone; nothing is recorded or sent."

    const val NO_MODEL = "Voice: no speech model on this phone. Copy the kit's speech folder to BASTION's folder, " +
        "then open this screen again."
}
