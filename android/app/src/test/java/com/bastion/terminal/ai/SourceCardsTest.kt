package com.bastion.terminal.ai

import com.bastion.terminal.data.PageBox
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.time.LocalDate

/**
 * The source-card list in Ask (source-list-phone-1). Fixtures only: every card here is made up and says so; no real
 * source text.
 */
class SourceCardsTest {
    private val retrieved = LocalDate.of(2026, 11, 2)

    private fun card(
        id: String,
        title: String,
        asks: List<String>,
        audience: String = "lay",
        subjects: List<String> = listOf("burns"),
        lastReviewed: LocalDate? = LocalDate.of(2025, 6, 1),
        recheckBy: LocalDate = retrieved.plusMonths(12),
        label: String = "current",
        basis: String = "Fixture rights basis (fake)",
        doc: String = "docs/fixture-handbook.pdf",
        audienceStated: String? = null,
    ) = SourceCard(
        id = id, doc = doc, sha256 = "a".repeat(64), publisher = "Fixture Agency (fake)",
        document = "Fixture Handbook (fake)", edition = "2026-01-15", audience = audience,
        audienceStated = audienceStated, subjects = subjects,
        rights = SourceCard.Rights(basis, "Fixture Agency (fake)"), retrieved = retrieved,
        lastReviewed = lastReviewed, recheckBy = recheckBy, path = listOf("Chapter 1 Fake", title),
        pages = if (doc.endsWith(".pdf")) listOf(2, 3) else emptyList(),
        printed = if (doc.endsWith(".pdf")) listOf("ii", "7") else emptyList(),
        boxes = if (doc.endsWith(".pdf")) listOf(PageBox(2, 60f, 140f, 100f, 100f)) else emptyList(),
        inherited = listOf(SourceRow("FAKE FIXTURE WARNING: not real guidance.", "warning", path = listOf("Chapter 1 Fake"))),
        rows = listOf(SourceRow("FAKE FIXTURE TEXT for $title. Not real guidance.")),
        label = label, asks = asks,
    )

    private val burn = card("fx-burn", "1-2 Cooling a fake burn", listOf("how do I cool a burn", "what to put on a burn"))
    private val fire = card(
        "fx-fire", "3-1 Building a fake signal fire", listOf("how do I build a signal fire", "signal fire for rescue"),
        audience = "trained", subjects = listOf("signalling"), audienceStated = "soldiers",
    )
    private val tourniquetTrained = card(
        "fx-tq-trained", "2-4 Applying a fake tourniquet", listOf("how do I apply a tourniquet", "tourniquet on a leg"),
        audience = "trained", subjects = listOf("trauma-care"),
    )
    private val today = LocalDate.of(2026, 12, 7)

    // --- Never auto-opened -------------------------------------------------------------------------------------

    @Test fun aSingleCandidateIsListedNotOpened() {
        val view = SourceView.search("how do I cool a burn", listOf(burn, fire), today)
        assertEquals(listOf("fx-burn"), view.entries.map { it.id })
        assertNull("a search never opens a card, even when only one is listed", view.opened)
        assertFalse(view.noMatch)
    }

    @Test fun nothingOpensWithoutTheUsersChoice() {
        val cards = listOf(burn, fire, tourniquetTrained)
        for (q in listOf("how do I cool a burn", "signal fire", "burn", "fire", "tourniquet", "anything else")) {
            assertNull(q, SourceView.search(q, cards, today).opened)
        }
        val view = SourceView.search("how do I cool a burn", cards, today)
        assertEquals("fx-burn", view.open("fx-burn").opened?.id)
        assertNull("only a listed card opens", view.open("fx-tq-trained").opened)
        assertNull("an unknown id opens nothing", view.open("no-such-card").opened)
        assertNull(view.open("fx-burn").close().opened)
    }

    @Test fun seeAlsoOpensOnlyCardsOnThePhoneThatTheOpenCardNames() {
        val linked = burn.copy(seeAlso = listOf("fx-fire", "fx-missing", "fx-tq-trained"))
        val view = SourceView.search("how do I cool a burn", listOf(linked, fire, tourniquetTrained), today).open("fx-burn")
        assertEquals(listOf("fx-fire"), view.seeAlso.map { it.id })
        assertEquals("fx-fire", view.open("fx-fire").opened?.id)
        assertNull(view.close().open("fx-fire").opened)
    }

    // --- No match -------------------------------------------------------------------------------------------------

    @Test fun noMatchingSourceFound() {
        val view = SourceView.search("how far can a horse walk in a day", listOf(burn, fire), today)
        assertTrue(view.noMatch)
        assertTrue(view.entries.isEmpty())
        assertNull(view.opened)
        assertEquals("No matching source found", SourceText.NO_MATCH)
        assertTrue(SourceView.search("how do I cool a burn", emptyList(), today).noMatch)
        assertTrue(SourceView.search("   ", listOf(burn), today).noMatch)
    }

    @Test fun aSharedWordWithoutTheSubjectIsNotACandidate() {
        // "burn" is in the question, but "barrel" is a subject term no card covers: the subject check drops it.
        assertTrue(SourceView.search("how do I burn trash in a barrel", listOf(burn, fire), today).noMatch)
    }

    // --- Stale banner and dates -----------------------------------------------------------------------------------

    @Test fun staleBannerStartsTheDayAfterRecheckBy() {
        val c = burn.copy(recheckBy = LocalDate.of(2027, 11, 2))
        assertNull(SourceText.stale(c, LocalDate.of(2027, 11, 1)))
        assertNull("the recheck day itself is still current", SourceText.stale(c, LocalDate.of(2027, 11, 2)))
        assertEquals("Not checked as current since 2 November 2026", SourceText.stale(c, LocalDate.of(2027, 11, 3)))
        assertEquals("Not checked as current since 2 November 2026", SourceText.stale(c, LocalDate.of(2030, 1, 1)))
    }

    @Test fun twoDatesAndTheNullLastReviewed() {
        assertEquals("Checked current 2 November 2026", SourceText.checked(burn))
        assertEquals("Publisher last reviewed 1 June 2025", SourceText.reviewed(burn))
        assertNull("no line when the page prints no review date", SourceText.reviewed(burn.copy(lastReviewed = null)))
        assertTrue(SourceCardRules.problems(burn.copy(lastReviewed = null)).isEmpty())
    }

    @Test fun recheckByIsAtMostTwelveMonthsAfterRetrieved() {
        assertTrue(SourceCardRules.problems(burn.copy(recheckBy = retrieved.plusMonths(12))).isEmpty())
        assertTrue(SourceCardRules.problems(burn.copy(recheckBy = retrieved.plusMonths(12).plusDays(1))).isNotEmpty())
        assertTrue(SourceCardRules.problems(burn.copy(recheckBy = retrieved.minusDays(1))).isNotEmpty())
        assertTrue(SourceCardRules.problems(burn.copy(lastReviewed = retrieved.plusDays(1))).isNotEmpty())
    }

    // --- Audience -------------------------------------------------------------------------------------------------

    @Test fun aNonLayMedicalCardIsNeverListed() {
        // Its asks match the question exactly; it is still never listed, through the store or directly.
        val refused = SourceCardStore.accept(listOf("tq.json" to tourniquetTrained))
        assertTrue(refused.cards.isEmpty())
        assertTrue(refused.refused.single().contains("medical, but not a lay-audience source"))
        for (q in listOf("how do I apply a tourniquet", "tourniquet on a leg", "Applying a fake tourniquet")) {
            assertTrue(q, SourceView.search(q, listOf(tourniquetTrained, burn), today).entries.none { it.id == "fx-tq-trained" })
            assertTrue(q, SourceShortlist.find(q, listOf(tourniquetTrained)).isEmpty())
        }
        for (audience in listOf("trained", "official", "clinician")) {
            assertTrue(audience, SourceShortlist.find("how do I cool a burn", listOf(burn.copy(audience = audience))).isEmpty())
        }
        // Unknown subjects cannot be shown to be non-medical: lay sources only.
        assertTrue(SourceShortlist.find("signal fire", listOf(fire.copy(subjects = emptyList()))).isEmpty())
        // A clinician source is never listed, medical or not.
        assertTrue(SourceShortlist.find("signal fire", listOf(fire.copy(audience = "clinician"))).isEmpty())
    }

    @Test fun trainedSourcesOnNonMedicalTopicsAreListedAfterLaySources() {
        val layFire = card("fx-fire-lay", "Signal fire basics (fake)", listOf("how do I build a signal fire"), subjects = listOf("signalling"))
        val view = SourceView.search("how do I build a signal fire", listOf(fire, layFire), today)
        assertEquals(listOf("fx-fire-lay", "fx-fire"), view.entries.map { it.id })
        assertEquals("For the public", SourceText.audience(layFire))
        assertEquals("Written for soldiers", SourceText.audience(fire))
        assertEquals("Written for trained responders", SourceText.audience(fire.copy(audienceStated = null)))
    }

    @Test fun atMostFiveCandidates() {
        val many = (1..8).map { card("fx-burn-$it", "Fake burn section $it", listOf("how do I cool a burn")) }
        val view = SourceView.search("how do I cool a burn", many, today)
        assertEquals(5, view.entries.size)
        assertNull(view.opened)
    }

    // --- Other rules ---------------------------------------------------------------------------------------------

    @Test fun refusedCardsAreReportedAndNeverListed() {
        val bad = listOf(
            burn.copy(id = "fx-old", label = "historic"),
            burn.copy(id = "fx-norights", rights = SourceCard.Rights("", "")),
            burn.copy(id = "fx-path", doc = "../outside.pdf"),
            burn.copy(id = "fx-sha", sha256 = "XYZ"),
            burn.copy(id = "fx-rows", rows = emptyList()),
            burn.copy(id = "fx-printed", printed = listOf("ii")),
            burn.copy(id = "fx-box", boxes = listOf(PageBox(9, 1f, 2f, 3f, 1f))),
            burn.copy(id = "fx-inherited", inherited = listOf(SourceRow("FAKE", path = emptyList()))),
            burn.copy(id = "fx-kind", doc = "docs/fixture.txt"),
        )
        val loaded = SourceCardStore.accept(bad.map { "${it.id}.json" to it } + ("dup.json" to burn) + ("dup2.json" to burn))
        assertEquals(listOf("fx-burn"), loaded.cards.map { it.id })
        assertEquals(bad.size + 1, loaded.refused.size)
        assertTrue(loaded.refused.last().endsWith("duplicate id"))
        for (c in bad) assertTrue(c.id, SourceShortlist.find("how do I cool a burn", listOf(c)).isEmpty())
    }

    @Test fun bannerNamesPublisherDocumentEditionAndPage() {
        assertEquals(
            "From Fixture Agency (fake), Fixture Handbook (fake), 2026-01-15, pages ii–7. The publisher's text, unchanged.",
            SourceText.banner(burn),
        )
        val onePage = burn.copy(pages = listOf(5), printed = listOf(null), boxes = emptyList())
        assertEquals("From Fixture Agency (fake), Fixture Handbook (fake), 2026-01-15, page 5. The publisher's text, unchanged.", SourceText.banner(onePage))
        val noLabels = burn.copy(printed = listOf(null, "7"))
        assertEquals("pages 2–3", SourceText.pages(noLabels))
        val html = burn.copy(doc = "docs/fixture-page.html", pages = emptyList(), printed = emptyList(), boxes = emptyList())
        assertTrue(SourceCardRules.problems(html).isEmpty())
        assertEquals("From Fixture Agency (fake), Fixture Handbook (fake), 2026-01-15. The publisher's text, unchanged.", SourceText.banner(html))
    }

    @Test fun aTableIsAGridOnlyWhenItsCellsSayWhatItsTextSays() {
        val text = "Fake item\tFake amount\nFIXTURE A\t1 fake unit"
        assertTrue(SourceText.cellsMatch(listOf(listOf("Fake item", "Fake amount"), listOf("FIXTURE A", "1 fake unit")), text))
        // A merged cell is stored at its top-left slot with an empty string after it.
        assertTrue(SourceText.cellsMatch(listOf(listOf("Fake heading", ""), listOf("FIXTURE A", "1")), "Fake heading\nFIXTURE A\t1"))
        assertFalse("a lost cell", SourceText.cellsMatch(listOf(listOf("Fake item", "Fake amount"), listOf("FIXTURE A", "")), text))
        assertFalse("a changed number", SourceText.cellsMatch(listOf(listOf("Fake item", "Fake amount"), listOf("FIXTURE A", "2 fake unit")), text))
        assertFalse("ragged rows", SourceText.cellsMatch(listOf(listOf("Fake item", "Fake amount"), listOf("FIXTURE A 1 fake unit")), text))
        assertFalse("no cells", SourceText.cellsMatch(emptyList(), text))
    }

    @Test fun pageTargetCarriesTheSectionsPagesBoxesAndLabels() {
        val target = burn.pageTarget(File("fixture.pdf"))!!
        assertEquals(2, target.page)
        assertEquals("a".repeat(64), target.sha256)
        assertEquals(burn.boxes, target.boxes)
        assertEquals(mapOf(2 to "ii", 3 to "7"), target.printed)
        assertNull(burn.copy(doc = "docs/x.html", pages = emptyList(), printed = emptyList(), boxes = emptyList()).pageTarget(File("x.html")))
    }

    @Test fun parsesTheCardFormat() {
        val json = """
            {"id": "fx-parse", "doc": "docs/fixture-handbook.pdf", "sha256": "${"b".repeat(64)}",
             "publisher": "Fixture Agency (fake)", "document": "Fixture Handbook (fake)", "edition": "2026-01-15",
             "audience": "lay", "subjects": ["burns"], "rights": {"basis": "Fixture basis (fake)", "attribution": "Fixture credit (fake)"},
             "retrieved": "2026-11-02", "lastReviewed": null, "recheckBy": "2027-11-02",
             "path": ["Chapter 1 Fake", "1-2 Fake section"], "pages": [2, 3], "printed": ["ii", null],
             "boxes": [[2, 60, 140, 100, 100], [3, 30, 120, 70, 40]], "words": 12,
             "inherited": [{"path": ["Chapter 1 Fake"], "text": "FAKE WARNING", "kind": "warning"}],
             "rows": [{"text": "FAKE ROW"}, {"text": "A\tB\n1\t2", "kind": "table", "cells": [["A", "B"], ["1", "2"]]}],
             "label": "current", "see_also": ["fx-other"], "asks": ["fake question"]}
        """.trimIndent()
        val c = SourceCardParser.parseFile(json, test = true).single()
        assertEquals("fx-parse", c.id)
        assertNull(c.lastReviewed)
        assertEquals(LocalDate.of(2027, 11, 2), c.recheckBy)
        assertEquals(listOf("ii", null), c.printed)
        assertEquals(PageBox(3, 30f, 120f, 70f, 40f), c.boxes[1])
        assertEquals(listOf(listOf("A", "B"), listOf("1", "2")), c.rows[1].cells)
        assertEquals(listOf("Chapter 1 Fake"), c.inherited.single().path)
        assertEquals("1-2 Fake section", c.title)
        assertTrue(c.test)
        assertTrue(SourceCardRules.problems(c).isEmpty())
        val bundle = SourceCardParser.parseFile("""{"cards": [$json, ${json.replace("fx-parse", "fx-parse-2")}]}""", test = false)
        assertEquals(listOf("fx-parse", "fx-parse-2"), bundle.map { it.id })
        val badBox = JSONObject(json).apply { put("boxes", org.json.JSONArray("[[2, 100, 140, 60, 100]]")) }.toString()
        assertTrue(runCatching { SourceCardParser.parseFile(badBox, test = true) }.isFailure)
    }

    /** The phone's medical set is the library's (`tools/library/overlap.py`), so the audience rule means the same. */
    @Test fun medicalAreasMatchTheLibrary() {
        val repo = generateSequence(File(".").canonicalFile) { it.parentFile }.first { File(it, "tools/library/overlap.py").isFile }
        val py = File(repo, "tools/library/overlap.py").readText()
        val block = py.substringAfter("MEDICAL = frozenset({").substringBefore("})")
        val areas = Regex("\"([a-z-]+)\"").findAll(block).map { it.groupValues[1] }.toSet()
        assertEquals(areas, SourceCardRules.MEDICAL)
    }
}
