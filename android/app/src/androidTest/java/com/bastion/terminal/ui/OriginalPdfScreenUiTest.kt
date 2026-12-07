package com.bastion.terminal.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.platform.app.InstrumentationRegistry
import com.bastion.terminal.data.FixturePdf
import com.bastion.terminal.data.MemoryHashCache
import com.bastion.terminal.data.PageTarget
import org.junit.After
import org.junit.Rule
import org.junit.Test

/** The original-page screen on the 3-page fixture: highlight state shown and announced, page turning, mismatch text. */
class OriginalPdfScreenUiTest {
    @get:Rule val compose = createComposeRule()

    private val context = InstrumentationRegistry.getInstrumentation().targetContext
    private val file = FixturePdf.write(context.cacheDir)
    private val target = PageTarget(file, FixturePdf.sha256(file), page = 2, boxes = FixturePdf.boxes.drop(1))

    @After fun cleanUp() {
        file.delete()
    }

    private fun waitFor(matcher: androidx.compose.ui.test.SemanticsMatcher) =
        compose.waitUntil(15_000) { compose.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }

    @Test fun matchingCopyHighlightsThePassageOnBothPages() {
        compose.setContent { MaterialTheme { OriginalPdfScreen(target, "Fixture", onClose = {}, hashCache = MemoryHashCache()) } }
        waitFor(hasContentDescription("Page 2 of 3, 1 highlighted area(s)"))
        compose.onNodeWithText("The passage continues on page 3.").assertExists()
        compose.onNodeWithText("Page 2 of 3 · printed page ii").assertExists()
        compose.onNodeWithText("Next").performClick()
        waitFor(hasContentDescription("Page 3 of 3, 1 highlighted area(s)"))
        compose.onNodeWithText("Page 3 of 3 · printed page 7").assertExists()
        compose.onNodeWithText("Previous").performClick()
        compose.onNodeWithText("Previous").performClick()
        waitFor(hasContentDescription("Page 1 of 3, no highlight"))
        compose.onNodeWithText("Go to the passage (page 2)").performClick()
        waitFor(hasContentDescription("Page 2 of 3, 1 highlighted area(s)"))
    }

    @Test fun differentCopyOpensWithTheHighlightOff() {
        val other = target.copy(sha256 = "0".repeat(64))
        compose.setContent { MaterialTheme { OriginalPdfScreen(other, "Fixture", onClose = {}, hashCache = MemoryHashCache()) } }
        waitFor(hasText(COPY_DIFFERS))
        waitFor(hasContentDescription("Page 2 of 3, no highlight"))
        compose.onNodeWithText("Next").performClick()
        waitFor(hasContentDescription("Page 3 of 3, no highlight"))
    }
}
