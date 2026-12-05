package com.bastion.terminal.ui

import com.bastion.terminal.link.Affiliation
import com.bastion.terminal.link.AlertKind
import com.bastion.terminal.link.AlertState
import com.bastion.terminal.link.CasevacState
import com.bastion.terminal.link.TakAlert
import com.bastion.terminal.link.TakCasevac
import com.bastion.terminal.link.TakContact
import com.bastion.terminal.nav.Nav
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class TeamAlertTextTest {
    private val alert = AlertState(TakAlert("u", AlertKind.IN_CONTACT, "RANGER", "r", 39.76, -105.0, 0, null), firstAt = 0, lastAt = 0)

    @Test
    fun alert_saysWhoHowFarAndWhenFromComputedNumbers() {
        assertEquals("Troops in contact: RANGER", TeamAlertText.alertTitle(alert))
        // 0.01° of latitude due north is about 1.1 km: the bearing and distance come from Nav, never from text.
        val d = TeamAlertText.alertDetail(alert, Nav.Fix(39.75, -105.0), now = 30_000)
        assertTrue(d, d.startsWith("1.1 km at 000° N") && d.endsWith("heard just now"))
        assertTrue(TeamAlertText.alertDetail(alert, null, 0).startsWith("position sent; no GPS fix here"))
        val noPos = alert.copy(alert = alert.alert.copy(lat = null, lon = null))
        assertTrue(TeamAlertText.alertDetail(noPos, Nav.Fix(39.75, -105.0), 0).startsWith("no position sent"))
        val repeated = alert.copy(lastAt = 10 * 60_000)
        assertTrue(TeamAlertText.alertDetail(repeated, null, 12 * 60_000).endsWith("first heard 12 min ago, last 2 min ago"))
        assertTrue("ATAK" in TeamAlertText.act(false) && "not installed" in TeamAlertText.act(false))
    }

    @Test
    fun casevac_missingNineLineIsExplainedWithoutATap() {
        val bare = CasevacState(TakCasevac("c", "MONARCH.1", 39.0, -105.0, emptyList(), 0, null), firstAt = 0)
        // Shown whether or not the user opened it, and it never claims the sender sent none.
        assertEquals(TeamAlertText.NO_NINE_LINE, TeamAlertText.casevacBody(bare, open = false))
        assertTrue("lost on the way" in TeamAlertText.NO_NINE_LINE && "Ask the sender" in TeamAlertText.NO_NINE_LINE)
        assertTrue("were sent" !in TeamAlertText.NO_NINE_LINE)
        val full = bare.copy(casevac = bare.casevac.copy(fields = listOf("Line 2 radio frequency" to "38.90", "Line 3 urgent patients" to "1")))
        assertEquals(null, TeamAlertText.casevacBody(full, open = false))
        assertEquals("Line 2 radio frequency: 38.90\nLine 3 urgent patients: 1", TeamAlertText.casevacBody(full, open = true))
    }

    @Test
    fun mapStyle_affiliationColoursAndStaleLabels() {
        assertEquals(0xFF80E0FF, TakMapStyle.affiliation(Affiliation.FRIEND))
        assertEquals(0xFFFF8080, TakMapStyle.affiliation(Affiliation.HOSTILE))
        // A sender's translucent colour is drawn opaque; none sent → default blue.
        assertEquals(0xFFFF0000, TakMapStyle.drawing(0x20FF0000))
        assertEquals(0xFF1565C0, TakMapStyle.drawing(null))
        val c = TakContact("x", "Truck - 2", "a-h-G", 40.0, -105.0, null, null, null, seenAt = 0, staleAt = 60_000)
        assertEquals("Truck (hostile)", TakMapStyle.label(c, 30_000))
        assertEquals("Truck (hostile) · 2 min ago", TakMapStyle.label(c, 120_000))
    }
}
