package com.bastion.terminal.ui

import androidx.activity.ComponentActivity
import androidx.compose.ui.test.assertHeightIsAtLeast
import androidx.compose.ui.test.assertIsOff
import androidx.compose.ui.test.assertIsOn
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isToggleable
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.unit.dp
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** The bleach calculator's "cloudy" choice is one toggle, words included (screen tour 12-01: the words did nothing). */
@RunWith(AndroidJUnit4::class)
class CalcUiTest {
    @get:Rule
    val rule = createAndroidComposeRule<ComponentActivity>()

    private val words = "Water is cloudy, colored or very cold"

    @Test
    fun tappingTheWordsTogglesCloudy() {
        rule.setContent { BastionTheme { BleachCalculator() } }
        val row = rule.onNode(isToggleable() and hasText(words))
        row.assertIsOff()
        row.assertHeightIsAtLeast(48.dp)
        // A tap on the words themselves (not the box) turns it on, and again off.
        rule.onNodeWithText(words, useUnmergedTree = true).performClick()
        row.assertIsOn()
        rule.onNodeWithText(words, useUnmergedTree = true).performClick()
        row.assertIsOff()
    }
}
