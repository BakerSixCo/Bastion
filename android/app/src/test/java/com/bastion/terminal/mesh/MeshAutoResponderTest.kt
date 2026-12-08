package com.bastion.terminal.mesh

import com.bastion.terminal.ai.CardChoiceEvidence
import com.bastion.terminal.ai.Card
import com.bastion.terminal.ai.CardRouter
import com.bastion.terminal.ai.CardStore
import com.bastion.terminal.mesh.MeshAutoResponder.CardMatch
import com.bastion.terminal.mesh.MeshAutoResponder.Command
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class MeshAutoResponderTest {
    private val question = "how do I sort the practice glyphs"
    private val first = "Place the pretend triangle in slot [2]."
    private val warning = "Keep the imaginary circles out of that slot."
    private val card = Card(
        id = "fake-glyph-sort", kind = "protocol", title = "Practice glyphs",
        asks = listOf(question), answer = listOf(first, "Count the make-believe squares."),
        warnings = listOf(warning), quotes = emptyList(), radio = listOf(first, warning),
    )
    private val unavailable =
        "BASTION: Not available by radio: Practice glyphs. Too long to send safely. Get to someone with BASTION or medical help."

    @Test
    fun sendsOnlyTheResolvedRadioLinesInOrderWithNoModelOrLibrary() = runBlocking {
        val cards = CardStore.parse(
            """
            {"cards":[{"id":"fake-glyph-sort","kind":"protocol","title":"Practice glyphs",
            "asks":["$question"],"answer":["$first","Count the make-believe squares."],
            "warnings":["$warning"],"quotes":[],"radio":["$first","$warning"]}]}
            """.trimIndent(),
        )
        val parts = MeshAutoResponder.answerFor("  HOW do I sort the   practice glyphs? ", cards)
        assertEquals(listOf("BASTION: Practice glyphs 1. $first 2. $warning"), parts)
        assertTrue(parts.all { MeshBridge.byteLength(it) <= 200 })
    }

    @Test
    fun matchedCardWithoutAValidRadioVersionGetsTheExactNotice() = runBlocking {
        assertEquals(listOf(unavailable), MeshAutoResponder.answerFor(question, listOf(card.copy(radio = emptyList()))))
        val extra = card.copy(radio = listOf(first, "An unapproved imaginary step."))
        assertEquals(listOf(unavailable), MeshAutoResponder.answerFor(question, listOf(extra)))
        val legacy = CardStore.parse(
            """{"cards":[{"id":"old-fake","kind":"protocol","title":"Practice glyphs",
                "asks":["$question"],"answer":["$first"],"quotes":[]}]}""",
        )
        assertEquals(listOf(unavailable), MeshAutoResponder.answerFor(question, legacy))
    }

    @Test
    fun unmatchedQuestionsGetTheExactNoticeWithNoModelOrLibrary() = runBlocking {
        val notice = listOf("BASTION: Not covered by radio.")
        assertEquals(notice, MeshAutoResponder.answerFor("should I discard the practice glyphs", listOf(card)))
        assertEquals(notice, MeshAutoResponder.answerFor(question, emptyList()))
    }

    @Test
    fun exactTitleAndUniqueSubjectMatchAreFoundByCode() = runBlocking {
        val unrelated = card.copy(id = "fake-moons", title = "Paper moons", asks = listOf("count the pretend moons"))
        val cards = listOf(card, unrelated)
        assertEquals(CardMatch.Found(card), MeshAutoResponder.matchCard(" PRACTICE   GLYPHS? ", cards))
        assertEquals(CardMatch.Found(card), MeshAutoResponder.matchCard("sort practice glyphs", cards))
    }

    @Test
    fun instructionCrossReferenceCannotTurnASoleCandidateIntoARadioMatch() = runBlocking {
        val folding = card.copy(
            title = "Fold practice glyphs",
            asks = listOf("how to fold practice glyphs"),
            answer = listOf("Sort practice glyphs with the other card."),
        )
        assertEquals(CardMatch.NotCovered, MeshAutoResponder.matchCard("sort practice glyphs", listOf(folding)))
    }

    @Test
    fun aSoleCandidateMustCoverRequestedIntentAsWellAsTopic() = runBlocking {
        assertEquals(CardMatch.NotCovered, MeshAutoResponder.matchCard("what causes practice glyphs", listOf(card)))
    }

    @Test
    fun aSpellingSlipIsNeverConfirmedWithoutTheAskerPicking() = runBlocking {
        // No model confirms a near miss (owner 2026-12-07): a lone weakly ranked card is not covered.
        val glimmer = card.copy(title = "Glimmer sigils", asks = listOf("sort glimmer sigils"))
        assertEquals(listOf("BASTION: Not covered by radio."), MeshAutoResponder.answerFor("sort glimer sigils", listOf(glimmer)))
    }

    @Test
    fun fallbackMenuNeedsStrongRankingAndCannotFillInAnUnsupportedIntent() = runBlocking {
        val glimmer = card.copy(title = "Glimmer sigils", asks = listOf("sort glimmer sigils"))
        val otherCards = (1..40).map { n ->
            card.copy(id = "paper-$n", title = "Fold paper moon $n", asks = listOf("fold paper moons"))
        }
        val cards = listOf(glimmer) + otherCards
        val typo = "sort glimer sigils"
        assertEquals(CardMatch.Menu(listOf(glimmer)), MeshAutoResponder.matchCard(typo, cards))
        assertEquals(CardMatch.NotCovered, MeshAutoResponder.matchCard(typo, listOf(glimmer)))
        val differentIntent = MeshAutoResponder.matchCard("sort glimer sigils for barter", cards)
        assertFalse(differentIntent is CardMatch.Found)
    }

    @Test
    fun cardsWithTheSameEvidenceAreNeverPickedByCode() = runBlocking {
        val cards = (1..8).map { n ->
            card.copy(id = "sigil-$n", title = "Glimmer sigils $n", asks = listOf("sort glimmer sigils"))
        }
        val match = MeshAutoResponder.matchCard("sort glimer sigils", cards)
        assertFalse(match is CardMatch.Found)
        if (match is CardMatch.Menu) assertTrue(match.cards.size <= 3)
    }

    @Test
    fun menuTitlesTakePrecedenceOverAnAliasAndNavigationVerbs() = runBlocking {
        val title = "Find the pretend glyphs"
        val intended = card.copy(title = title)
        val other = card.copy(id = "other-fake", asks = listOf(title))
        val cards = listOf(intended, other)
        assertEquals(CardMatch.Found(intended), MeshAutoResponder.matchCard(title, cards))
        assertNull(MeshAutoResponder.navigationTarget(title, cards, direct = true))
        assertEquals("base", MeshAutoResponder.navigationTarget("where is base", cards, direct = true))
    }

    @Test
    fun twoShortlistedCardsGiveAMenuOfOnlyThoseTitles() = runBlocking {
        val bodyOnly = card.copy(asks = listOf("what are practice glyphs"), answer = card.answer + "Sort the practice glyphs.")
        val other = card.copy(id = "other-fake", title = "Classroom glyphs", asks = listOf("sort the classroom practice glyphs"))
        val unrelated = card.copy(id = "fake-moons", title = "Paper moons", asks = listOf("count the pretend moons"))
        val cards = listOf(bodyOnly, other, unrelated)
        val question = "sort practice glyphs"
        val shortlist = CardRouter.candidates(question, cards)
            .filter { CardRouter.subjectMatches(question, it) }
        assertEquals(2, shortlist.size)
        val parts = MeshAutoResponder.answerFor(question, cards)
        assertEquals(1, parts.size)
        assertTrue(parts.single().startsWith("BASTION: Not sure which. Send one: "))
        assertTrue("?Practice glyphs" in parts.single() && "?Classroom glyphs" in parts.single())
        assertFalse("Paper moons" in parts.single())
    }

    @Test
    fun closeCardsOfferTheMenuAndAnExactTitleIsFound() = runBlocking {
        val other = card.copy(id = "other-fake", title = "Classroom glyphs")
        val cards = listOf(card, other)
        val expected = listOf("BASTION: Not sure which. Send one: ?Practice glyphs / ?Classroom glyphs")
        assertEquals(expected, MeshAutoResponder.answerFor("sort practice glyphs", cards))
        assertEquals(CardMatch.Found(other), MeshAutoResponder.matchCard("Classroom glyphs", cards))
    }

    @Test
    fun menuDropsWholeTitlesToFitOnePacket() = runBlocking {
        val cards = (1..4).map { i ->
            card.copy(id = "fake-$i", title = "$i" + "é".repeat(34))
        }
        val parts = MeshAutoResponder.answerFor(question, cards)
        val expected = "BASTION: Not sure which. Send one: " +
            cards.take(2).joinToString(" / ") { "?${it.title}" }
        assertEquals(listOf(expected), parts)
        assertTrue(MeshBridge.byteLength(parts.single()) <= 200)
    }

    @Test
    fun multipartUnavailableNoticeIsNumbered() = runBlocking {
        val title = "X".repeat(130)
        val parts = MeshAutoResponder.answerFor(question, listOf(card.copy(title = title, radio = emptyList())))
        assertEquals(2, parts.size)
        parts.forEachIndexed { index, text -> assertTrue(text.startsWith("BASTION ${index + 1}/2: ")) }
        assertTrue(parts.all { MeshBridge.byteLength(it) <= 200 })
        assertEquals(
            "Not available by radio: $title. Too long to send safely. Get to someone with BASTION or medical help.",
            parts.joinToString(" ") { it.substringAfter(": ") },
        )
    }

    @Test
    fun byteBudgetUsesTheRealPrefixAndAppliesToTheEntireReply() = runBlocking {
        val line = "é".repeat(91) + "x"
        val short = card.copy(title = "Demo", answer = listOf(line), radio = listOf(line))
        val onePart = MeshAutoResponder.answerFor(question, listOf(short))
        assertEquals(listOf("BASTION: Demo 1. $line"), onePart)
        assertEquals(200, MeshBridge.byteLength(onePart.single()))

        val ordered = (1..4).map { n -> "$n" + "é".repeat(88) + "." }
        val four = card.copy(title = "Demo", answer = ordered, radio = ordered)
        val parts = MeshAutoResponder.answerFor(question, listOf(four))
        assertEquals(4, parts.size)
        assertTrue(parts.all { MeshBridge.byteLength(it) <= 200 })
        assertEquals(
            "Demo " + ordered.mapIndexed { i, text -> "${i + 1}. $text" }.joinToString(" "),
            parts.joinToString(" ") { it.substringAfter(": ") },
        )
        val tooMany = card.copy(answer = ordered, radio = ordered + ordered.first())
        assertEquals(listOf(unavailable), MeshAutoResponder.answerFor(question, listOf(tooMany)))
        val tooLong = "🚀".repeat(60)
        val unbreakable = card.copy(answer = listOf(tooLong), radio = listOf(tooLong))
        assertEquals(listOf(unavailable), MeshAutoResponder.answerFor(question, listOf(unbreakable)))
    }

    @Test
    fun anEncounterCardReferenceIsNeverSentAsBiteTreatment() = runBlocking<Unit> {
        val cards = frozenBiteCards()
        val encounter = cards.single { it.id == "dangerous-animals-encounter" }
        val question = biteQuestion
        val shortlist = CardRouter.candidates(question, cards)
            .filter { CardRouter.subjectMatches(question, it) }
        assertEquals(2, shortlist.size)
        assertTrue(encounter in shortlist)
        assertFalse(CardChoiceEvidence.supportsChoice(question, encounter, cards))
        val result = MeshAutoResponder.matchCard(question, cards)
        assertTrue("Two close cards must give a menu or abstain", result !is CardMatch.Found)
    }

    @Test
    fun aTieInListedEvidenceGivesTheMenu() = runBlocking<Unit> {
        val first = frozenBiteCards().single { it.id == "animal-bite-first-aid" }
        val second = first.copy(id = "equal-evidence")

        val result = MeshAutoResponder.matchCard(biteQuestion, listOf(first, second))

        assertTrue(result is CardMatch.Menu)
        assertEquals(setOf(first.id, second.id), (result as CardMatch.Menu).cards.map { it.id }.toSet())
    }

    @Test
    fun theBiteCardStaysAvailable() = runBlocking<Unit> {
        val cards = frozenBiteCards()
        val bite = cards.single { it.id == "animal-bite-first-aid" }

        val result = MeshAutoResponder.matchCard(biteQuestion, cards)

        assertTrue(
            when (result) {
                is CardMatch.Found -> result.card.id == bite.id
                is CardMatch.Menu -> result.cards.any { it.id == bite.id }
                CardMatch.NotCovered -> false
            },
        )
    }

    private val biteQuestion = "stray dog bite broke skin do we need rabies shots"

    private fun frozenBiteCards(): List<Card> {
        val files = listOf("animal-bite-first-aid.json", "dangerous-animals-encounter.json")
        val fixtures = files.joinToString(",") { name ->
            requireNotNull(javaClass.getResourceAsStream("/radio/$name")).bufferedReader().use { it.readText() }
        }
        return CardStore.parse("""{"cards":[$fixtures]}""")
    }

    /** Standing rule: only a leading symbol is a command; everything else is chat. */
    @Test
    fun commandIn_onlyLeadingSymbolsAreCommands() {
        assertEquals(Command.Ask("how do I treat a burn"), MeshAutoResponder.commandIn("?how do I treat a burn"))
        assertEquals(Command.Ask("how do I treat a burn"), MeshAutoResponder.commandIn("  ? how do I treat a burn? "))
        assertEquals(Command.Locate("base"), MeshAutoResponder.commandIn("@base"))
        assertEquals(Command.Locate("Sim B"), MeshAutoResponder.commandIn("@ Sim B"))
        // Ordinary chat is never a command — not even a well-formed question, and not a word trigger.
        assertNull(MeshAutoResponder.commandIn("How do I deal with a sucking chest wound"))
        assertNull(MeshAutoResponder.commandIn("Where are you?"))
        assertNull(MeshAutoResponder.commandIn("bastion, symptoms of hypothermia"))
        assertNull(MeshAutoResponder.commandIn("Need water at checkpoint 2"))
        // Empty triggers and BASTION's own replies are ignored.
        assertNull(MeshAutoResponder.commandIn("?"))
        assertNull(MeshAutoResponder.commandIn("@"))
        assertNull(MeshAutoResponder.commandIn("AI: cool the burn with running water"))
        assertNull(MeshAutoResponder.commandIn("AI 1/2: 1. Cover the wound."))
        assertNull(MeshAutoResponder.commandIn("BASTION: Practice glyphs"))
        assertNull(MeshAutoResponder.commandIn("BASTION 1/2: Practice glyphs"))
        assertNull(MeshAutoResponder.commandIn("NAV: BASTION: 3.1 km at 183 deg S"))
    }

    @Test
    fun isPublicChannel_defaultPresetNamesArePublic() {
        assertTrue(MeshAutoResponder.isPublicChannel("LongFast"))
        assertTrue(MeshAutoResponder.isPublicChannel(" mediumslow "))
        assertTrue(MeshAutoResponder.isPublicChannel(""))
        assertFalse(MeshAutoResponder.isPublicChannel("Bastion"))
        assertFalse(MeshAutoResponder.isPublicChannel("Team Kestrel"))
    }
}
