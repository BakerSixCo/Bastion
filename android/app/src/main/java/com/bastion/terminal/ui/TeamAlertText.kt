package com.bastion.terminal.ui

import com.bastion.terminal.link.AlertState
import com.bastion.terminal.link.CasevacState
import com.bastion.terminal.link.TakContact
import com.bastion.terminal.nav.Nav

/** Words for TAK team alerts and CASEVAC requests on Home. Every distance and bearing is computed by [Nav]. Pure. */
object TeamAlertText {
    fun act(atakInstalled: Boolean) = if (atakInstalled) "Answer, cancel or edit it in ATAK. BASTION only shows what the team network says."
    else "Alerts are answered in ATAK, which is not installed on this phone. BASTION only shows what the team network says."

    private fun where(lat: Double?, lon: Double?, from: Nav.Fix?): String {
        if (lat == null || lon == null || (lat == 0.0 && lon == 0.0)) return "no position sent"
        return Nav.legText(from, TakContact("", "", "", lat, lon, null, null, null, 0L)) ?: "position sent; no GPS fix here for distance"
    }

    fun alertTitle(a: AlertState) = "${a.alert.kind.label}: ${a.alert.sender}"

    fun alertDetail(a: AlertState, from: Nav.Fix?, now: Long): String {
        val heard = if (a.firstAt == a.lastAt) "heard ${Nav.ageText(a.firstAt, now)}"
        else "first heard ${Nav.ageText(a.firstAt, now)}, last ${Nav.ageText(a.lastAt, now)}"
        return "${where(a.alert.lat, a.alert.lon, from)} · $heard"
    }

    fun casevacTitle(c: CasevacState) = "CASEVAC request: ${c.casevac.title}"

    fun casevacDetail(c: CasevacState, from: Nav.Fix?, now: Long) =
        "Pickup site ${where(c.casevac.lat, c.casevac.lon, from)} · heard ${Nav.ageText(c.firstAt, now)}"

    /**
     * Shown, without a tap, when a CASEVAC arrives with no 9-line. Measured 12-02 (ATAK 5.5.1.8, Meshtastic Android
     * 2.8.4, radios on 2.8.3): Meshtastic's TAKPacket-SDK sends ATAK's CASEVAC as a plain marker, so the sender filled in
     * a 9-line that never crossed the mesh. Never say "none was sent".
     */
    const val NO_NINE_LINE = "No 9-line details arrived. Meshtastic currently sends an ATAK CASEVAC request as a map " +
        "marker only, so the sender's 9-line is lost on the way. Ask the sender for it by radio or chat."

    /** The 9-line text to show under a CASEVAC: always when it is missing, otherwise only when opened. */
    fun casevacBody(c: CasevacState, open: Boolean): String? = when {
        c.casevac.fields.isEmpty() -> NO_NINE_LINE
        open -> c.casevac.fields.joinToString("\n") { (k, v) -> "$k: $v" }
        else -> null
    }
}
