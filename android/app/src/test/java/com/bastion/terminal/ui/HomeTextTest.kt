package com.bastion.terminal.ui

import com.bastion.terminal.nav.Nav
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Home says every state plainly (CLAUDE.md "Honest states everywhere"; `nav-home-1` item 3). */
class HomeTextTest {
    private val boise = Nav.Fix(43.6150, -116.2023, accuracyM = 7.6f)

    @Test
    fun noPermissionNoGpsNoFix() {
        assertEquals("Location not allowed", HomeText.position(permission = false, gpsOn = true, fix = boise, ageMs = 1_000).main)
        assertEquals("Location is off", HomeText.position(true, gpsOn = false, fix = null, ageMs = null).main)
        assertEquals("Waiting for GPS…", HomeText.position(true, true, null, null).main)
    }

    @Test
    fun currentFixShowsGridAccuracyAndAge() {
        val p = HomeText.position(true, true, boise, 12_000)
        assertTrue(p.current)
        assertTrue("an 8-figure MGRS grid", Regex("""^11T [A-Z]{2} \d{4} \d{4}$""").matches(p.main))
        assertEquals("± 8 m · 12 s ago", p.detail)
    }

    @Test
    fun oldFixIsNeverShownAsCurrent() {
        val stale = HomeText.position(true, true, boise, 10 * 60_000L)
        assertFalse(stale.current)
        assertTrue(stale.detail.startsWith("Last fix 10 min ago"))
        val off = HomeText.position(true, gpsOn = false, fix = boise, ageMs = 3 * 3_600_000L)
        assertFalse(off.current)
        assertEquals("Location is off. Last fix 3 h ago.", off.detail)
    }

    @Test
    fun outsideTheGridIsSaid() {
        assertEquals("Outside the MGRS grid", HomeText.position(true, true, Nav.Fix(85.0, 10.0), 1_000).main)
    }

    @Test
    fun meshBatteryGpsRadio() {
        assertEquals("Mesh inbox is off. Turn it on in Mesh.", HomeText.mesh(false, 3, "Alpha"))
        assertEquals("No new messages", HomeText.mesh(true, 0, null))
        assertEquals("1 new message from Alpha", HomeText.mesh(true, 1, "Alpha"))
        assertEquals("4 new messages, newest from Alpha", HomeText.mesh(true, 4, "Alpha"))
        assertEquals("Battery unknown", HomeText.battery(null, false))
        assertEquals("Battery 82% (charging)", HomeText.battery(82, true))
        assertEquals("GPS off", HomeText.gps(true, false, false))
        assertEquals("GPS searching", HomeText.gps(true, true, false))
        assertEquals("Radio unknown", HomeText.RADIO)
    }
}
