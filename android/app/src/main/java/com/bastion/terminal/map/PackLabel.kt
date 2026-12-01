package com.bastion.terminal.map

/**
 * The name a person reads for a map pack (screen tour 12-01: the route card said "state-id"). Pack names stay as
 * built (`map-build.ps1` writes `state-xx` for state packs); only the screen text changes. Unknown names are shown
 * as they are.
 */
object PackLabel {
    private val STATES = mapOf(
        "al" to "Alabama", "ak" to "Alaska", "az" to "Arizona", "ar" to "Arkansas", "ca" to "California",
        "co" to "Colorado", "ct" to "Connecticut", "de" to "Delaware", "dc" to "District of Columbia",
        "fl" to "Florida", "ga" to "Georgia", "hi" to "Hawaii", "id" to "Idaho", "il" to "Illinois",
        "in" to "Indiana", "ia" to "Iowa", "ks" to "Kansas", "ky" to "Kentucky", "la" to "Louisiana",
        "me" to "Maine", "md" to "Maryland", "ma" to "Massachusetts", "mi" to "Michigan", "mn" to "Minnesota",
        "ms" to "Mississippi", "mo" to "Missouri", "mt" to "Montana", "ne" to "Nebraska", "nv" to "Nevada",
        "nh" to "New Hampshire", "nj" to "New Jersey", "nm" to "New Mexico", "ny" to "New York",
        "nc" to "North Carolina", "nd" to "North Dakota", "oh" to "Ohio", "ok" to "Oklahoma", "or" to "Oregon",
        "pa" to "Pennsylvania", "ri" to "Rhode Island", "sc" to "South Carolina", "sd" to "South Dakota",
        "tn" to "Tennessee", "tx" to "Texas", "ut" to "Utah", "vt" to "Vermont", "va" to "Virginia",
        "wa" to "Washington", "wv" to "West Virginia", "wi" to "Wisconsin", "wy" to "Wyoming",
    )
    private val STATE = Regex("""^state-([a-z]{2})(.*)$""", RegexOption.IGNORE_CASE)

    fun of(name: String): String {
        val m = STATE.find(name.trim()) ?: return name
        val state = STATES[m.groupValues[1].lowercase()] ?: return name
        val rest = m.groupValues[2].trim().trimStart('-', ' ')
        return if (rest.isEmpty()) "$state state map" else "$state state map ($rest)"
    }
}
