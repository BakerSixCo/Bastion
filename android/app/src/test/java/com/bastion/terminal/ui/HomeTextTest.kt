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
        val waiting = HomeText.position(true, true, null, null)
        assertEquals("Waiting for GPS…", waiting.main)
        assertTrue(waiting.detail.contains("Without online GPS assistance"))
        assertTrue(waiting.detail.contains("several minutes outdoors under open sky"))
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
        assertEquals("Battery 82%", HomeText.battery(82, false))
        assertEquals("GPS off", HomeText.gps(true, false, false))
        assertEquals("GPS searching", HomeText.gps(true, true, false))
        assertEquals("Radio unknown", HomeText.RADIO)
    }

    /** A grid that is not current is headed and flagged as last known, in every state that shows one. */
    @Test
    fun anOldGridIsHeadedLastKnown() {
        val fresh = HomeText.position(true, true, boise, 12_000)
        assertTrue(fresh.grid)
        assertEquals("Your position", HomeText.positionTitle(fresh))
        val stale = HomeText.position(true, true, boise, HomeText.STALE_MS + 1)
        assertTrue(stale.grid)
        assertEquals("Last known position", HomeText.positionTitle(stale))
        val off = HomeText.position(true, gpsOn = false, fix = boise, ageMs = 3 * 3_600_000L)
        assertEquals("Last known position", HomeText.positionTitle(off))
        // States that show no grid are not grids, whatever they say.
        listOf(
            HomeText.position(false, true, boise, 1_000), HomeText.position(true, false, null, null),
            HomeText.position(true, true, null, null), HomeText.position(true, true, Nav.Fix(85.0, 10.0), 1_000),
        ).forEach { assertFalse(it.main, it.grid); assertEquals("Your position", HomeText.positionTitle(it)) }
        // Whenever a grid is shown, current and the title agree.
        for (age in listOf(0L, HomeText.STALE_MS, HomeText.STALE_MS + 1, 86_400_000L)) {
            val p = HomeText.position(true, true, boise, age)
            assertEquals(p.current, HomeText.positionTitle(p) == "Your position")
        }
    }

    /** A copied grid that is not current carries its age, so it is never pasted somewhere as where you are now. */
    @Test
    fun aCopiedOldGridSaysHowOld() {
        val fresh = HomeText.position(true, true, boise, 12_000)
        assertEquals(fresh.main, HomeText.gridToCopy(fresh))
        val stale = HomeText.position(true, true, boise, 10 * 60_000L)
        assertEquals("${stale.main} (last fix 10 min ago)", HomeText.gridToCopy(stale))
        val off = HomeText.position(true, gpsOn = false, fix = boise, ageMs = 3 * 3_600_000L)
        assertEquals("${off.main} (last fix 3 h ago)", HomeText.gridToCopy(off))
        assertEquals("no grid, nothing to copy", null, HomeText.gridToCopy(HomeText.position(true, true, null, null)))
    }

    @Test
    fun aGridIsSpokenOneCharacterAtATime() {
        assertEquals("1 1 T N K 6 4 3 6 2 9 4 8", HomeText.spokenGrid("11T NK 6436 2948"))
    }

    /** Low battery is said in words, not only in colour (WCAG 1.4.1), and never while charging. */
    @Test
    fun lowBatteryIsSaidInWords() {
        assertEquals("Battery 15% (low)", HomeText.battery(15, false))
        assertTrue(HomeText.batteryLow(15, false))
        assertEquals("Battery 16%", HomeText.battery(16, false))
        assertFalse(HomeText.batteryLow(16, false))
        assertEquals("Battery 9% (charging)", HomeText.battery(9, true))
        assertFalse(HomeText.batteryLow(9, true))
        assertFalse("unknown is not low", HomeText.batteryLow(null, false))
        assertEquals("Status: Battery 9% (low), GPS off, Radio unknown", HomeText.statusSpoken(HomeText.battery(9, false), "GPS off"))
    }

    /** Four across on a phone like a launcher; fewer, wider tiles as the font grows; never under 2 or over 8. */
    @Test
    fun appColumnsFollowWidthAndFontSize() {
        assertEquals(4, HomeText.appColumns(328f, 1f))     // 360 dp phone, 16 dp margins
        assertEquals(4, HomeText.appColumns(379f, 1f))     // 411 dp phone
        assertEquals(2, HomeText.appColumns(328f, 1.5f))   // wider tiles: "Meshtastic" stays whole
        assertEquals(2, HomeText.appColumns(328f, 2f))     // 200% font
        assertEquals(2, HomeText.appColumns(200f, 1f))     // a narrow split-screen pane
        assertEquals(8, HomeText.appColumns(1200f, 1f))
        assertEquals(4, HomeText.appColumns(328f, 0.85f))  // a small font does not shrink the targets
    }
}
