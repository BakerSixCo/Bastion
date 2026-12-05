package com.bastion.terminal.ui

import androidx.activity.ComponentActivity
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.bastion.terminal.link.LinkClient
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.Rule
import org.junit.runner.RunWith

/**
 * TAK team alerts on Home (owner 12-01), fed with sample CoT in ATAK's own format (simulated: no ATAK or radio). The
 * picture is held in memory only; the test cancels and deletes what it added.
 */
@RunWith(AndroidJUnit4::class)
class TeamAlertUiTest {
    @get:Rule
    val rule = createAndroidComposeRule<ComponentActivity>()

    private val link get() = LinkClient.get(rule.activity)

    private fun ev(uid: String, type: String, detail: String) =
        "<event version='2.0' uid='$uid' type='$type' time='2026-12-01T20:00:00.000Z' start='2026-12-01T20:00:00.000Z' " +
            "stale='2026-12-01T20:00:10.000Z' how='h-e'><point lat='39.75' lon='-105.0' hae='1600' ce='9999999.0' le='9999999.0'/>" +
            "<detail>$detail</detail></event>"

    private val alert = ev("TEST-RANGER-9-1-1", "b-a-o-tbl",
        "<link uid='TEST-RANGER' type='a-f-G-U-C' relation='p-p'/><contact callsign='TESTRANGER-Alert'/><emergency type='911 Alert'>TESTRANGER</emergency>")
    private val casevac = ev("TEST-CASEVAC-1", "b-r-f-h-c",
        "<_medevac_ title='TESTCASEVAC' freq='38.90' urgent='1' security='0' hlz_marking='2'/><contact callsign='TESTCASEVAC'/>")

    private fun feed(xml: String) = rule.runOnUiThread { link.onEvent(xml) }

    @After
    fun cleanUp() {
        feed(ev("TEST-RANGER-9-1-1", "b-a-o-can", "<emergency cancel='true'>TESTRANGER</emergency>"))
        feed(ev("del", "t-x-d-d", "<link uid='TEST-CASEVAC-1' relation='none' type='none'/>"))
    }

    @Test
    fun alertAndCasevacShowOnHomeAndHideHere() {
        rule.setContent { BastionTheme { TeamAlertBanner() } }
        feed(alert)
        feed(casevac)
        rule.onNodeWithText("911 alert: TESTRANGER").assertIsDisplayed()
        rule.onNodeWithText("CASEVAC request: TESTCASEVAC").assertIsDisplayed()
        // The 9-line opens in plain words.
        rule.onNodeWithText("Read 9-line").performClick()
        rule.onNodeWithText("Line 6 security at pickup site: N - No enemy troops in area", substring = true).assertIsDisplayed()
        // Repeats (ATAK re-sends every few seconds) do not add a second banner.
        feed(alert)
        assertEquals(1, rule.onAllNodesWithText("911 alert: TESTRANGER").fetchSemanticsNodes().size)
        // "Hide here" hides it on this phone only; the cancel from its sender removes it everywhere.
        rule.onAllNodesWithText("Hide here")[0].performClick()
        assertEquals(0, rule.onAllNodesWithText("911 alert: TESTRANGER").fetchSemanticsNodes().size)
        assertEquals(1, link.alerts.value.count { it.alert.uid == "TEST-RANGER-9-1-1" })
        feed(ev("TEST-RANGER-9-1-1", "b-a-o-can", "<emergency cancel='true'>TESTRANGER</emergency>"))
        assertEquals(0, link.alerts.value.count { it.alert.uid == "TEST-RANGER-9-1-1" })
    }
}
