package com.bastion.terminal.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasScrollToIndexAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import androidx.test.platform.app.InstrumentationRegistry
import com.bastion.terminal.ai.SourceCard
import com.bastion.terminal.ai.SourceRow
import com.bastion.terminal.ai.SourceText
import com.bastion.terminal.ai.SourceView
import com.bastion.terminal.data.FixturePdf
import com.bastion.terminal.data.MemoryHashCache
import org.junit.After
import org.junit.Rule
import org.junit.Test
import java.io.File
import java.security.MessageDigest
import java.time.LocalDate

/**
 * Ask's source-card list on 3 made-up fixtures (source-list-phone-1): a lay first-aid card from a PDF, a stale
 * trained-audience card from a saved web page, and a trained-audience medical card that must never be listed. Every
 * text here is fake and says so.
 */
class SourceListUiTest {
    @get:Rule val compose = createComposeRule()

    private val context = InstrumentationRegistry.getInstrumentation().targetContext
    private val today = LocalDate.of(2026, 12, 7)
    private val pdf = FixturePdf.write(context.cacheDir)
    private val html = File.createTempFile("source-list-fixture-", ".html", context.cacheDir).apply {
        writeText(
            """
            <html><head><title>Fixture</title></head><body>
            <header>FAKE SITE CHROME</header>
            <h1>Fixture Field Notes (fake)</h1>
            <p>FAKE FIXTURE INTRO. Not real guidance.</p>
            <h2>3-1 Building a fake signal fire</h2>
            <p>FAKE FIXTURE TEXT for a signal fire. Not real guidance.</p>
            <ul><li>FAKE STEP ONE</li><li>FAKE STEP TWO</li></ul>
            </body></html>
            """.trimIndent(),
        )
    }
    private val files = mapOf("fixture/handbook.pdf" to pdf, "fixture/field-notes.html" to html)

    private fun sha(file: File) = MessageDigest.getInstance("SHA-256").digest(file.readBytes()).joinToString("") { "%02x".format(it) }

    private val burn = SourceCard(
        id = "fx-burn", doc = "fixture/handbook.pdf", sha256 = FixturePdf.sha256(pdf),
        publisher = "Fixture Agency (fake)", document = "Fixture Handbook (fake)", edition = "2026-01-15",
        audience = "lay", subjects = listOf("burns"), rights = SourceCard.Rights("Fixture basis (fake)", "Fixture Agency (fake)"),
        retrieved = LocalDate.of(2026, 11, 2), lastReviewed = LocalDate.of(2025, 6, 1), recheckBy = LocalDate.of(2027, 11, 2),
        path = listOf("Chapter 1 Fake fixture chapter", "1-2 Cooling a fake burn"),
        pages = listOf(2, 3), printed = listOf("ii", "7"), boxes = FixturePdf.boxes.drop(1),
        inherited = listOf(
            SourceRow("FAKE FIXTURE WARNING: not real guidance.", "warning", path = listOf("Chapter 1 Fake fixture chapter", "1-0 Fake general warnings")),
        ),
        rows = listOf(
            SourceRow("FAKE FIXTURE TEXT for a fake burn. Not real guidance."),
            SourceRow("Fake item\tFake amount\nFIXTURE A\t1 fake unit", "table", listOf(listOf("Fake item", "Fake amount"), listOf("FIXTURE A", "1 fake unit"))),
        ),
        label = "current", asks = listOf("how do I cool a burn", "what to put on a burn"),
    )
    private val fire = SourceCard(
        id = "fx-fire", doc = "fixture/field-notes.html", sha256 = sha(html),
        publisher = "Fixture Service (fake)", document = "Fixture Field Notes (fake)", edition = "2025-09-30",
        audience = "trained", audienceStated = "soldiers", subjects = listOf("signalling"),
        rights = SourceCard.Rights("Fixture basis (fake)", ""),
        retrieved = LocalDate.of(2025, 10, 1), lastReviewed = null, recheckBy = LocalDate.of(2026, 10, 1),
        path = listOf("Fixture Field Notes (fake)", "3-1 Building a fake signal fire"),
        rows = listOf(SourceRow("FAKE FIXTURE TEXT for a signal fire. Not real guidance.")),
        label = "current", asks = listOf("how do I build a signal fire", "signal fire for rescue"),
    )
    private val tourniquetTrained = burn.copy(
        id = "fx-tq-trained", audience = "trained", subjects = listOf("trauma-care"),
        path = listOf("Chapter 2 Fake", "2-4 Applying a fake tourniquet"),
        asks = listOf("how do I apply a tourniquet", "tourniquet on a leg"),
    )
    private val cards = listOf(burn, fire, tourniquetTrained)

    @After fun cleanUp() {
        pdf.delete()
        html.delete()
    }

    /** What Ask does with the list: open a card only on a tap, Back returns to the list. */
    @Composable
    private fun Ask(question: String) {
        var view by remember { mutableStateOf(SourceView.search(question, cards, today)) }
        val opened = view.opened
        if (opened != null) {
            SourceCardScreen(
                opened, view.today, view.seeAlso,
                onOpen = { view = view.open(it) }, onClose = { view = view.close() },
                locate = { files[it] }, hashCache = MemoryHashCache(),
            )
        } else {
            SourceChoices(view) { view = view.open(it) }
        }
    }

    private fun show(question: String) = compose.setContent { MaterialTheme { Ask(question) } }

    private fun waitFor(matcher: SemanticsMatcher) =
        compose.waitUntil(15_000) { compose.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }

    private fun scrollTo(text: String) = compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasText(text))

    @Test fun aSingleCandidateIsListedAndOpensOnlyOnATap() {
        show("how do I cool a burn")
        compose.onNodeWithText("1-2 Cooling a fake burn").assertExists()
        compose.onNodeWithText("Fixture Agency (fake)").assertExists()
        compose.onNodeWithText("For the public").assertExists()
        compose.onNodeWithText("Edition 2026-01-15").assertExists()
        compose.onNodeWithText("Checked current 2 November 2026").assertExists()
        compose.onNodeWithText("Publisher last reviewed 1 June 2025").assertExists()
        compose.onAllNodesWithText(SourceText.TEST_BANNER).assertCountEquals(0)
        compose.onAllNodesWithText("Not checked as current", substring = true).assertCountEquals(0)
        // Only one candidate, and still nothing opened by itself.
        compose.onAllNodesWithText("FAKE FIXTURE TEXT", substring = true).assertCountEquals(0)
        compose.onAllNodesWithText(SourceText.UNCHANGED, substring = true).assertCountEquals(0)
        compose.onAllNodesWithText("2-4 Applying a fake tourniquet").assertCountEquals(0)

        compose.onNodeWithText("1-2 Cooling a fake burn").performClick()
        compose.onNodeWithText(
            "From Fixture Agency (fake), Fixture Handbook (fake), 2026-01-15, pages ii–7. The publisher's text, unchanged.",
        ).assertExists()
        compose.onNodeWithText("Credit: Fixture Agency (fake)").assertExists()
        scrollTo("Chapter 1 Fake fixture chapter › 1-0 Fake general warnings")
        compose.onNodeWithText("Chapter 1 Fake fixture chapter › 1-0 Fake general warnings").assertExists()
        compose.onNodeWithText("FAKE FIXTURE WARNING: not real guidance.").assertExists()
        scrollTo("FAKE FIXTURE TEXT for a fake burn. Not real guidance.")
        scrollTo("FIXTURE A")
        compose.onNodeWithText("1 fake unit").assertExists()

        scrollTo("Open the page")
        compose.onNodeWithText("Open the page").performClick()
        waitFor(hasContentDescription("Page 2 of 3, 1 highlighted area(s)"))
        compose.onNodeWithText("Page 2 of 3 · printed page ii").assertExists()
        compose.onNodeWithText("← Back").performClick()
        compose.onNodeWithText("← Back to the list").performClick()
        compose.onNodeWithText("1-2 Cooling a fake burn").assertExists()
        compose.onAllNodesWithText(SourceText.UNCHANGED, substring = true).assertCountEquals(0)
    }

    @Test fun aStaleTrainedSourceSaysSoAndOpensItsSavedPage() {
        show("how do I build a signal fire")
        compose.onNodeWithText("3-1 Building a fake signal fire").assertExists()
        compose.onNodeWithText("Written for soldiers").assertExists()
        compose.onNodeWithText("Checked current 1 October 2025").assertExists()
        compose.onNodeWithText("Not checked as current since 1 October 2025").assertExists()
        // The page prints no review date, so there is no such line.
        compose.onAllNodesWithText("Publisher last reviewed", substring = true).assertCountEquals(0)

        compose.onNodeWithText("3-1 Building a fake signal fire").performClick()
        compose.onNodeWithText("Not checked as current since 1 October 2025").assertExists()
        compose.onNodeWithText(
            "From Fixture Service (fake), Fixture Field Notes (fake), 2025-09-30. The publisher's text, unchanged.",
        ).assertExists()
        compose.onNodeWithText("Open the page").performClick()
        waitFor(hasText("This copy is the one the card was made from."))
        waitFor(hasText("3-1 Building a fake signal fire"))
        compose.onNodeWithText("FAKE FIXTURE TEXT for a signal fire. Not real guidance.").assertExists()
        compose.onAllNodesWithText("FAKE SITE CHROME").assertCountEquals(0)
    }

    @Test fun noCandidateSaysNoMatchingSourceFound() {
        show("how far can a horse walk in a day")
        compose.onNodeWithText(SourceText.NO_MATCH).assertExists()
        for (title in listOf("1-2 Cooling a fake burn", "3-1 Building a fake signal fire", "2-4 Applying a fake tourniquet")) {
            compose.onAllNodesWithText(title).assertCountEquals(0)
        }
    }

    @Test fun aNonLayMedicalCardIsNeverListed() {
        show("how do I apply a tourniquet")
        compose.onNodeWithText(SourceText.NO_MATCH).assertExists()
        compose.onAllNodesWithText("2-4 Applying a fake tourniquet").assertCountEquals(0)
    }
}
