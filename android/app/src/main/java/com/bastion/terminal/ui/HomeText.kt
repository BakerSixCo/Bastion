package com.bastion.terminal.ui

import com.bastion.terminal.map.Mgrs
import com.bastion.terminal.nav.Nav
import kotlin.math.roundToInt

/**
 * What Home says, as plain functions (unit-tested in HomeTextTest). Every state is said plainly; nothing is guessed
 * (CLAUDE.md "Honest states everywhere").
 */
internal object HomeText {
    /** A fix older than this is shown as a last-known position, not a current one. */
    const val STALE_MS = 2 * 60_000L

    data class Position(val main: String, val detail: String, val current: Boolean)

    fun age(ms: Long): String = when {
        ms < 0 -> "just now"
        ms < 60_000 -> "${ms / 1000} s ago"
        ms < 3_600_000 -> "${ms / 60_000} min ago"
        ms < 48 * 3_600_000L -> "${ms / 3_600_000} h ago"
        else -> "${ms / (24 * 3_600_000L)} days ago"
    }

    /**
     * [permission]: BASTION may use GPS. [gpsOn]: Android's Location setting. [ageMs]: how old [fix] is (null when
     * there is no fix).
     */
    fun position(permission: Boolean, gpsOn: Boolean, fix: Nav.Fix?, ageMs: Long?): Position {
        if (!permission) return Position("Location not allowed", "Allow BASTION to use GPS to see your grid here.", false)
        val grid = fix?.let { Mgrs.format(it.lat, it.lon) }
        val last = if (fix != null && ageMs != null) {
            val acc = fix.accuracyM?.let { "± ${it.roundToInt()} m · " }.orEmpty()
            if (grid.isNullOrBlank()) null else Triple(grid, acc, age(ageMs))
        } else null
        if (!gpsOn) return if (last != null) Position(last.first, "Location is off. Last fix ${last.third}.", false)
        else Position("Location is off", "Turn on Location in Phone settings to see your grid.", false)
        if (fix != null && grid.isNullOrBlank()) return Position("Outside the MGRS grid", "MGRS covers 80°S to 84°N.", ageMs != null && ageMs <= STALE_MS)
        if (last == null) return Position("Waiting for GPS…", "A first fix outdoors can take a minute or more.", false)
        return if (ageMs!! <= STALE_MS) Position(last.first, "${last.second}${last.third}", true)
        else Position(last.first, "Last fix ${last.third}. Waiting for a new one…", false)
    }

    fun mesh(accessOn: Boolean, unread: Int, newestSender: String?): String = when {
        !accessOn -> "Mesh inbox is off. Turn it on in Mesh."
        unread == 0 -> "No new messages"
        unread == 1 -> "1 new message" + (newestSender?.let { " from $it" } ?: "")
        else -> "$unread new messages" + (newestSender?.let { ", newest from $it" } ?: "")
    }

    fun battery(percent: Int?, charging: Boolean): String =
        if (percent == null) "Battery unknown" else "Battery $percent%" + if (charging) " (charging)" else ""

    /** Short GPS word for the status line. */
    fun gps(permission: Boolean, gpsOn: Boolean, current: Boolean): String = when {
        !permission -> "GPS not allowed"
        !gpsOn -> "GPS off"
        current -> "GPS fix"
        else -> "GPS searching"
    }

    /** BASTION cannot see the radio: the Meshtastic app holds it (CLAUDE.md Mesh notes). */
    const val RADIO = "Radio unknown"
}
