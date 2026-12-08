package com.bastion.terminal.ui

import com.bastion.terminal.map.Mgrs
import com.bastion.terminal.nav.Nav
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.Locale
import kotlin.math.abs
import kotlin.math.roundToInt

/**
 * What the EMERGENCY position page says (borrow-features trinity 2026-12-07, 3/3:
 * `docs/kb-research/borrow-features-trinity-2026-12-07/consensus.md`). The phone's GPS position in large print, to read
 * out or send, and one fixed help message with it. The message goes to Meshtastic only when the user taps, and the
 * user presses Send there. Every value is computed from the fix ([Mgrs] and this file), never written by a model. The
 * page never says the message was delivered or that rescue is coming. Unit-tested in PositionTextTest.
 */
internal object PositionText {
    const val TITLE = "My position"
    const val SUBTITLE = "Grid and latitude/longitude to read out or send"
    const val SEND = "Send HELP by mesh"
    const val SEND_HOW = "Meshtastic opens with this message. You press Send there."
    const val COPY = "Copy position"

    /** Claude's sealed answer, kept by all three: a mesh message is not a rescue call. */
    const val NOT_RESCUE = "This may reach no one. It does not call rescue."
    const val REAL_RESCUE = "If your phone has any signal, call 911. Without signal, a personal locator beacon, a " +
        "satellite messenger or your phone's satellite SOS (if it has one) can reach rescue."
    const val HANDED = "Handed to Meshtastic. Press Send there. BASTION cannot tell whether anyone receives it."
    const val NO_MESHTASTIC = "Meshtastic is not installed, so BASTION cannot hand this to a radio. Read the position out instead."
    const val SHARE_FAILED = "Meshtastic could not be opened. Read the position out instead."
    const val NO_FIX_MESSAGE = "HELP NEEDED. My phone has no GPS position yet. Sent from BASTION."

    /**
     * Latitude and longitude for the screen, one per line, with hemisphere letters: a minus sign is easily lost when
     * read aloud. Five decimals is about 1 m, finer than any phone GPS fix.
     */
    fun latLonLines(lat: Double, lon: Double): List<String> =
        listOf("${deg(lat)}° ${ns(lat)}", "${deg(lon)}° ${ew(lon)}")

    /**
     * The position as one line of plain ASCII: the grid (if inside MGRS), latitude/longitude, accuracy and the fix's
     * clock time with its zone. A clock time stays true when the text is read later; "2 min ago" would not. Radio-only
     * Meshtastic devices may not draw ° or ±, so neither is used.
     */
    fun position(fix: Nav.Fix, zone: ZoneId = ZoneId.systemDefault()): String {
        val grid = Mgrs.format(fix.lat, fix.lon).ifBlank { null }
        val where = listOfNotNull(grid, "${deg(fix.lat)}${ns(fix.lat)} ${deg(fix.lon)}${ew(fix.lon)}").joinToString(" / ")
        val acc = fix.accuracyM?.let { ", accuracy ${it.roundToInt()} m" }.orEmpty()
        val time = fixTime(fix, zone)?.let { ", fix $it" }.orEmpty()
        return "$where$acc$time"
    }

    /**
     * The one fixed help message. A fix older than [HomeText.STALE_MS] (or of unknown age) is called the last known
     * position. Without a fix it says so; it never guesses one. One whole message, never split (CLAUDE.md Mesh notes).
     */
    fun message(fix: Nav.Fix?, ageMs: Long?, zone: ZoneId = ZoneId.systemDefault()): String {
        if (fix == null) return NO_FIX_MESSAGE
        val head = if (ageMs == null || ageMs > HomeText.STALE_MS) "HELP NEEDED. Last known position" else "HELP NEEDED at"
        return "$head ${position(fix, zone)}. Sent from BASTION."
    }

    private fun deg(v: Double) = String.format(Locale.US, "%.5f", abs(v))
    private fun ns(lat: Double) = if (lat >= 0) "N" else "S"
    private fun ew(lon: Double) = if (lon >= 0) "E" else "W"

    private fun fixTime(fix: Nav.Fix, zone: ZoneId): String? =
        if (fix.time <= 0L) null
        else DateTimeFormatter.ofPattern("HH:mm z", Locale.US).withZone(zone).format(Instant.ofEpochMilli(fix.time))
}
