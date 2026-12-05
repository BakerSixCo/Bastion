package com.bastion.terminal.ui

import androidx.activity.ComponentActivity
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipeUp
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.unit.Density
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Gap plan 5e: every main screen at 200% font size (Android's largest setting) keeps its words whole. Standard
 * method: Android accessibility testing at large font scales; the check reads each text's own layout through
 * semantics while the screen is scrolled to the end. Clipping is checked by eye on screenshots (status.md).
 * Read-only: no setting on the device changes (the font scale is set for this composition only).
 */
@RunWith(AndroidJUnit4::class)
class FontScaleUiTest {
    @get:Rule
    val rule = createAndroidComposeRule<ComponentActivity>()

    private fun big(content: @Composable () -> Unit) {
        rule.setContent {
            val d = LocalDensity.current
            CompositionLocalProvider(LocalDensity provides Density(d.density, fontScale = 2f)) { BastionTheme { content() } }
        }
        rule.waitForIdle()
    }

    /**
     * Texts broken in the middle of a word ("Message|s", "Librar|y": found at 200% on the emulator, 12-01), collected
     * while scrolling through the screen. Read from each text's own layout: a line that ends between two letters.
     * (TextLayoutResult.hasVisualOverflow was tried first and flagged text that fits, so it is not used.)
     */
    private fun brokenWords(screens: Int = 8): Set<String> {
        val bad = linkedSetOf<String>()
        val hasLayout = SemanticsMatcher.keyIsDefined(SemanticsActions.GetTextLayoutResult)
        repeat(screens) {
            for (node in rule.onAllNodes(hasLayout, useUnmergedTree = true).fetchSemanticsNodes()) {
                val results = mutableListOf<TextLayoutResult>()
                node.config.getOrNull(SemanticsActions.GetTextLayoutResult)?.action?.invoke(results)
                for (r in results) {
                    val text = r.layoutInput.text.text
                    for (line in 0 until r.lineCount - 1) {
                        val end = r.getLineEnd(line, visibleEnd = true)
                        if (end in 1 until text.length && text[end - 1].isLetterOrDigit() && text[end].isLetterOrDigit()) {
                            bad += text.take(40)
                        }
                    }
                }
            }
            runCatching { rule.onRoot().performTouchInput { swipeUp() } }
            rule.waitForIdle()
        }
        return bad
    }

    @Test
    fun homeAt200Percent() {
        big { HomeScreen() }
        assertEquals("Home: words broken at 200%", emptySet<String>(), brokenWords())
    }

    @Test
    fun askAt200Percent() {
        big { AskScreen(onOpen = { _, _ -> }, onOpenZim = { _, _, _ -> }) }
        assertEquals("Ask: words broken at 200%", emptySet<String>(), brokenWords())
    }

    @Test
    fun emergencyAt200Percent() {
        big { EmergencyScreen(onClose = {}) }
        assertEquals("Emergency: words broken at 200%", emptySet<String>(), brokenWords())
    }

    @Test
    fun meshAt200Percent() {
        big { MeshScreen(onAsk = {}) }
        assertEquals("Mesh: words broken at 200%", emptySet<String>(), brokenWords())
    }

    @Test
    fun libraryAt200Percent() {
        big { LibraryScreen(onOpen = { _, _ -> }) }
        assertEquals("Library: words broken at 200%", emptySet<String>(), brokenWords())
    }

    @Test
    fun settingsAt200Percent() {
        big { SettingsScreen(onClose = {}) }
        assertEquals("Settings: words broken at 200%", emptySet<String>(), brokenWords())
    }

    @Test
    fun navigationBarAt200Percent() {
        big { BastionApp() }
        assertEquals("Bottom bar and Home: words broken at 200%", emptySet<String>(), brokenWords(screens = 2))
    }
}
