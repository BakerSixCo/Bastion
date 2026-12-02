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
}
