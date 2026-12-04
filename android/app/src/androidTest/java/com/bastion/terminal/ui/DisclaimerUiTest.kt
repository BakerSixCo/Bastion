package com.bastion.terminal.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import com.bastion.terminal.R
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test

class DisclaimerUiTest {
    @get:Rule val compose = createComposeRule()

    @Test fun gateCannotBeDismissedAndEmergencyReturnsToIt() {
        compose.setContent { MaterialTheme { DisclaimerGate(onAccepted = {}) } }
        compose.onNodeWithText("Before you use BASTION").assertIsDisplayed()
        InstrumentationRegistry.getInstrumentation().sendKeyDownUpSync(android.view.KeyEvent.KEYCODE_BACK)
        compose.onNodeWithText("Before you use BASTION").assertIsDisplayed()
        compose.onNodeWithText("Emergency guides").performClick()
        compose.onNodeWithText("EMERGENCY").assertIsDisplayed()
        compose.onNodeWithText("Close").performClick()
        compose.onNodeWithText("Before you use BASTION").assertIsDisplayed()
    }

    @Test fun acceptNeedsScrollAndCheckboxAndStringsAreVerbatim() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val text = context.getString(R.string.disclaimer_short) + "\n\n" + context.getString(R.string.disclaimer_terms)
        assertEquals("0869b572f735902a3f080b308b3bb40ad1615d91566f994ce5d624f00688b874", Disclaimer.hash(text))
        compose.setContent { MaterialTheme { DisclaimerGate(onAccepted = {}) } }
        val agree = compose.onNodeWithText("I agree")
        agree.assertIsNotEnabled()
        agree.performScrollTo().assertIsNotEnabled()
        compose.onNodeWithText("I have read and agree to these terms").performClick()
        agree.assertIsEnabled()
    }
}
