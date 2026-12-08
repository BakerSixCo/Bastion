package com.bastion.terminal.ui

import android.content.Intent
import androidx.activity.ComponentActivity
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.SemanticsNodeInteraction
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertHeightIsAtLeast
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.assertTouchHeightIsEqualTo
import androidx.compose.ui.test.assertTouchWidthIsEqualTo
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isHeading
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.longClick
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.unit.dp
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.bastion.terminal.security.AppLock
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertSame
import org.junit.Assume.assumeFalse
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Home, Apps, Settings and the app shell, driven on the device (Compose UI tests; review `docs/home-review-2026-12-01.md`).
 * Nothing here changes the device: the Apps grid is given its own list, and the only setting touched (colours) is put
 * back afterwards.
 */
@RunWith(AndroidJUnit4::class)
class HomeUiTest {
    @get:Rule
    val rule = createAndroidComposeRule<ComponentActivity>()

    private val ctx get() = rule.activity
    private val themeBefore = ThemeChoice.mode.value

    @After
    fun restore() {
        ThemeChoice.mode.value = themeBefore
    }

    private fun top(n: SemanticsNodeInteraction) = n.fetchSemanticsNode().boundsInRoot.top

    @Test
    fun homeIsInFieldOrderWithHeadings() {
        rule.setContent { BastionTheme { HomeScreen() } }
        rule.waitForIdle()
        val order = listOf(
            rule.onNodeWithText("EMERGENCY"),
            rule.onNode(hasText("Apps") and isHeading()),
            rule.onNode((hasText("Your position") or hasText("Last known position")) and isHeading()),
            rule.onNodeWithText("Mesh"),
            rule.onNodeWithText("Search the library"),
        ).map { top(it) }
        assertEquals("emergency, apps, position, mesh, library search: $order", order.sorted(), order)
        rule.onNodeWithText("EMERGENCY").assertIsDisplayed().assertHeightIsAtLeast(48.dp)
        rule.onNodeWithText("Open map").performScrollTo().assertHeightIsAtLeast(48.dp)
    }

    @Test
    fun quickAskSendsTheQuestion() {
        var asked: String? = null
        rule.setContent { BastionTheme { HomeScreen(onAsk = { asked = it }) } }
        rule.onNodeWithText("Search the library").performScrollTo().performTextInput("  how to purify water ")
        rule.onNodeWithContentDescription("Search").performClick()
        rule.waitForIdle()
        assertEquals("how to purify water", asked)
    }

    @Test
    fun coloursFollowTheChoice() {
        var used: ColorScheme? = null
        rule.setContent { BastionTheme { used = MaterialTheme.colorScheme } }
        ThemeChoice.mode.value = ThemeChoice.Mode.LIGHT
        rule.waitForIdle()
        assertSame(LightColors, used)
        ThemeChoice.mode.value = ThemeChoice.Mode.DARK
        rule.waitForIdle()
        assertSame(DarkColors, used)
    }

    /** Remove only in edit mode, a tap does nothing while editing, Undo puts the app back, Done leaves edit mode. */
    @Test
    fun appsEditModeAndUndo() {
        // Two added apps, so edit mode stays open after one is removed (it closes when nothing is left to remove).
        val apps = mutableListOf("one.app" to "Field Notes", "two.app" to "Tide Tables")
        val source = AppsSource(
            list = { listOf(AppTile("phone", "Phone", Intent(Intent.ACTION_DIAL), false, null)) +
                apps.map { (pkg, label) -> AppTile(pkg, label, Intent(), true, null) } },
            remove = { _, pkg -> apps.removeAll { it.first == pkg }; "Removed Field Notes." },
            add = { _, pkg -> apps += pkg to "Field Notes"; "Added Field Notes." },
        )
        var undo: (() -> Unit)? = null
        var said: String? = null
        rule.setContent { BastionTheme { AppsGrid(onMessage = {}, onUndoable = { m, u -> said = m; undo = u }, source = source) } }
        rule.waitForIdle()
        val badge = hasContentDescription("Remove Field Notes from Home")
        rule.onAllNodes(badge).assertCountEquals(0)
        rule.onNodeWithText("Field Notes").assertHeightIsAtLeast(48.dp).performTouchInput { longClick() }
        rule.waitForIdle()
        rule.onNodeWithText("Done").assertIsDisplayed()
        rule.onNodeWithText("Phone").assertIsNotEnabled()
        rule.onAllNodesWithContentDescription("Remove Phone from Home").assertCountEquals(0)   // defaults stay
        rule.onNode(badge).performClick()
        rule.waitForIdle()
        assertEquals("Removed Field Notes.", said)
        rule.onAllNodes(hasText("Field Notes")).assertCountEquals(0)
        rule.runOnIdle { undo!!.invoke() }
        rule.waitForIdle()
        rule.onNodeWithText("Field Notes").assertIsDisplayed()
        rule.onNodeWithText("Done").performClick()
        rule.onAllNodes(badge).assertCountEquals(0)
        rule.onNode(hasText("Add app") and hasClickAction()).assertIsDisplayed()
    }

    @Test
    fun settingsSectionsAreHeadingsAndTheDeviceManagerIsGuarded() {
        var closed = false
        rule.setContent { BastionTheme { SettingsScreen(onClose = { closed = true }) } }
        rule.waitForIdle()
        listOf("Library and AI", "Security", "Screen", "Apps", "Phone", "Device manager", "Storage", "About").forEach {
            rule.onNode(hasText(it) and isHeading()).assertExists()
        }
        rule.onNode(hasText("Settings") and isHeading()).assertExists()
        val kind = AdminGateKind.of(
            AppLock.hasAppPin(ctx),
            ctx.getSystemService(android.app.KeyguardManager::class.java).isDeviceSecure,
        )
        when (kind) {
            AdminGateKind.APP_PIN -> rule.onNodeWithText("Enter the app PIN to change how BASTION manages this phone.").assertExists()
            AdminGateKind.SCREEN_LOCK -> rule.onNodeWithText("Confirm screen lock").assertExists()
            AdminGateKind.NONE -> rule.onNodeWithText(AdminGateKind.NO_LOCK_WARNING).assertExists()
        }
        rule.onNodeWithContentDescription("Back").performClick()
        rule.runOnIdle { assertEquals(true, closed) }
    }

    /** The gear opens Settings and its back arrow returns; Back from another tab returns to Home. */
    @Test
    fun gearAndBackReturnHome() {
        assumeFalse("an app PIN is set on this device, so BASTION opens to its lock screen", AppLock.needsPin(ctx))
        rule.setContent { BastionTheme { BastionApp() } }
        rule.waitForIdle()
        rule.onNode(hasText("BASTION") and isHeading()).assertIsDisplayed()
        // Material icon buttons draw 40 dp but take touches over 48 dp (minimumInteractiveComponentSize): check the touch area.
        rule.onNodeWithContentDescription("Settings").assertTouchHeightIsEqualTo(48.dp).assertTouchWidthIsEqualTo(48.dp).performClick()
        rule.onNode(hasText("Phone settings") and hasClickAction()).assertExists()
        rule.onNodeWithContentDescription("Back").performClick()
        rule.onNode(hasText("BASTION") and isHeading()).assertIsDisplayed()
        rule.onNode(hasText("Library") and hasClickAction()).performClick()
        rule.onNode(hasText("Library") and isHeading()).assertIsDisplayed()
        rule.runOnUiThread { rule.activity.onBackPressedDispatcher.onBackPressed() }
        rule.onNode(hasText("BASTION") and isHeading()).assertIsDisplayed()
    }
}
