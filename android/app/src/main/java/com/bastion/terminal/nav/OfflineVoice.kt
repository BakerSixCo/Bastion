package com.bastion.terminal.nav

/**
 * Which text-to-speech voice BASTION may use: only one that works with no network (gap plan 4a, 2026-12-01). A voice
 * that needs the network would hand the text to another app that may send it out, and BASTION never sends anything
 * out. Plain data so it is tested on the JVM (OfflineVoiceTest); RouteSession maps Android's `Voice` onto [Option].
 */
object OfflineVoice {
    /**
     * [network]: `Voice.isNetworkConnectionRequired`. [notInstalled]: the voice lists Android's "notInstalled" feature
     * (its data still has to be downloaded). [quality]: `Voice.getQuality()`, higher is better.
     */
    data class Option(
        val name: String,
        val language: String,
        val country: String,
        val network: Boolean,
        val notInstalled: Boolean,
        val quality: Int,
    )

    /** Android's `TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED`. */
    const val NOT_INSTALLED = "notInstalled"

    /** The best installed voice that needs no network, in [language] (the asked [country] first); null when none. */
    fun pick(options: List<Option>, language: String = "en", country: String = "US"): Option? =
        options.asSequence()
            .filter { !it.network && !it.notInstalled && it.language.equals(language, ignoreCase = true) }
            .sortedWith(compareByDescending<Option> { it.country.equals(country, ignoreCase = true) }.thenByDescending { it.quality })
            .firstOrNull()

    /** Said on screen when there is no voice BASTION may use: directions stay on screen, nothing is spoken. */
    const val NONE = "No offline voice on this phone, so directions are shown on screen only."
}
