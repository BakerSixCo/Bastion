package com.bastion.terminal.ui

import com.bastion.terminal.map.Mgrs
import com.bastion.terminal.nav.GpsReading
import com.bastion.terminal.nav.Nav
import kotlin.math.roundToInt

/**
 * What Home says, as plain functions (unit-tested in HomeTextTest). Every state is said plainly; nothing is guessed
 * (CLAUDE.md "Honest states everywhere").
 */
internal object HomeText {
    /** A fix older than this is shown as a last-known position, not a current one. */
    const val STALE_MS = 2 * 60_000L

    /** At or below this, and not charging, the battery is called low (Android's own low-battery level). */
    const val LOW_BATTERY = 15

    /**
     * [grid]: [main] is an MGRS grid (not a state like "Location is off"). [current]: the fix is fresh; a grid that is
     * not current is a last-known position and must be shown as one ([positionTitle]).
     */
    data class Position(val main: String, val detail: String, val current: Boolean, val grid: Boolean = false, val age: String? = null)

    /** The position card's heading: an old grid is never headed as where you are now. */
    fun positionTitle(p: Position): String = if (p.grid && !p.current) "Last known position" else "Your position"

    /** What "Copy grid" copies: the grid, and how old it is when it is not current, so a pasted grid is never taken as now. */
    fun gridToCopy(p: Position): String? = when {
        !p.grid -> null
        p.current -> p.main
        else -> "${p.main} (last fix ${p.age ?: "time unknown"})"
    }

    /**
     * A grid for a screen reader, one character at a time ("1 1 T N K 4 2…"), the way grids are read aloud; otherwise
     * TalkBack reads the digit groups as thousands.
     */
    fun spokenGrid(grid: String): String = grid.filter { !it.isWhitespace() }.toList().joinToString(" ")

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
        if (gpsOn && !permission) return Position("Location not allowed", "Allow BASTION to use GPS to see your grid here.", false)
        val grid = fix?.takeIf { permission }?.let { Mgrs.format(it.lat, it.lon) }
        val last = if (fix != null && ageMs != null) {
            val acc = fix.accuracyM?.let { "± ${it.roundToInt()} m · " }.orEmpty()
            if (grid.isNullOrBlank()) null else Triple(grid, acc, age(ageMs))
        } else null
        if (!gpsOn) return if (last != null) Position(last.first, "Location is off. Last fix ${last.third}.", false, grid = true, age = last.third)
        else Position("Location is off", "Turn on Location in Phone settings to see your grid.", false)
        if (fix != null && grid.isNullOrBlank()) return Position("Outside the MGRS grid", "MGRS covers 80°S to 84°N.", ageMs != null && ageMs <= STALE_MS)
        if (last == null) return Position("Waiting for GPS…", GpsReading.FIRST_FIX, false)
        return if (ageMs!! <= STALE_MS) Position(last.first, "${last.second}${last.third}", true, grid = true, age = last.third)
        else Position(last.first, "Last fix ${last.third}. Waiting for a new one… ${GpsReading.FIRST_FIX}", false, grid = true, age = last.third)
    }

    /** Shown until the inbox has been read; "No new messages" is only said once it is known. */
    const val MESH_CHECKING = "Checking messages…"

    fun mesh(accessOn: Boolean, unread: Int, newestSender: String?): String = when {
        !accessOn -> "Mesh inbox is off. Turn it on in Mesh."
        unread == 0 -> "No new messages"
        unread == 1 -> "1 new message" + (newestSender?.let { " from $it" } ?: "")
        else -> "$unread new messages" + (newestSender?.let { ", newest from $it" } ?: "")
    }

    fun battery(percent: Int?, charging: Boolean): String =
        when {
            percent == null -> "Battery unknown"
            charging -> "Battery $percent% (charging)"
            percent <= LOW_BATTERY -> "Battery $percent% (low)"
            else -> "Battery $percent%"
        }

    /** Low and not charging: the status line marks it (in words, "low", and in colour). */
    fun batteryLow(percent: Int?, charging: Boolean): Boolean = percent != null && percent <= LOW_BATTERY && !charging

    /** One sentence for a screen reader instead of three fragments. */
    fun statusSpoken(battery: String, gps: String): String = "Status: $battery, $gps, $RADIO"

    /**
     * Columns in the Apps grid: tiles at least 76 dp wide (4 across on a 360 dp phone, like a launcher), wider as the
     * font grows so names still fit (3 across at 150% font and above). Never fewer than 3 or more than 8.
     */
    fun appColumns(widthDp: Float, fontScale: Float): Int =
        // Large fonts get fewer, wider tiles so labels stay whole ("Meshtasti|c" at 200% in three columns, 12-01).
        (widthDp / (76f * fontScale.coerceIn(1f, 2f))).toInt().coerceIn(2, 8)

    /** Short GPS word for the status line. */
    fun gps(permission: Boolean, gpsOn: Boolean, current: Boolean): String = when {
        !gpsOn -> "GPS off"
        !permission -> "GPS not allowed"
        current -> "GPS fix"
        else -> "GPS searching"
    }

    /** BASTION cannot see the radio: the Meshtastic app holds it (CLAUDE.md Mesh notes). */
    const val RADIO = "Radio unknown"
}
