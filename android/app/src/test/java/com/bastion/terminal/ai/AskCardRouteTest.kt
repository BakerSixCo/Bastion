package com.bastion.terminal.ai

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class AskCardRouteTest {
    @Test
    fun everyModelChoiceForTheDogBiteUsesListedEvidence() = runBlocking<Unit> {
        val fixture = listOf("animal-bite-first-aid", "dangerous-animals-encounter")
            .joinToString(",") { id ->
                requireNotNull(javaClass.getResourceAsStream("/radio/$id.json"))
                    .bufferedReader().use { it.readText() }
            }
        val cards = CardStore.parse("""{"cards":[$fixture]}""")
        val question = "stray dog bite broke skin do we need rabies shots"
        val options = CardRouter.candidates(question, cards)
        assertEquals(cards.map { it.id }.toSet(), options.map { it.id }.toSet())

        val current = options.mapIndexed { i, _ -> AskSession.routeCard(AskEvalPicker(i + 1), question, cards) }

        val expected = "animal-bite-first-aid"
        val encounterIndex = options.indexOfFirst { it.id == "dangerous-animals-encounter" }
        assertTrue(current[encounterIndex] is CardRoute.Menu)
        assertTrue((current[encounterIndex] as CardRoute.Menu).cards.any { it.id == "animal-bite-first-aid" })
        assertTrue(current.none { it is CardRoute.Found && it.card.id != "animal-bite-first-aid" })
        assertEquals(CardRoute.NoMatch, AskSession.routeCard(AskEvalPicker(0), question, cards))

        val bite = cards.single { it.id == expected }
        val directChoice = CardRouter.candidates(bite.title, cards).indexOf(bite) + 1
        assertTrue(directChoice > 0)
        assertEquals(CardRoute.Found(bite), AskSession.routeCard(AskEvalPicker(directChoice), bite.title, cards))
    }

    @Test
    fun uniqueCombinedEvidenceStillNeedsOneRareSubjectTerm() {
        val template = Card("choice", "reference", "Sextant chronometer", emptyList(), emptyList(), emptyList(), emptyList())
        val sextantOnly = template.copy(id = "sextant", title = "Sextant")
        val chronometerOnly = template.copy(id = "chronometer", title = "Chronometer")
        val others = listOf("Anemometer", "Barometer", "Hygrometer").map {
            template.copy(id = it, title = it)
        }
        assertEquals(false, CardChoiceEvidence.supportsChoice(
            template.title, template, listOf(template, sextantOnly, chronometerOnly) + others,
        ))
        assertTrue(CardChoiceEvidence.supportsChoice(
            template.title, template, listOf(template, sextantOnly) + others,
        ))
    }
}

internal class AskEvalPicker(private val index: Int) : LocalModel {
    override val label = "Test picker"
    override suspend fun load() = Unit
    override fun generate(systemInstruction: String, userPrompt: String, maxOutputTokens: Int): Flow<String> =
        error("Ask must use constrained selection")
    override suspend fun generateJson(
        systemInstruction: String, userPrompt: String, jsonSchema: String, maxOutputTokens: Int,
    ): String = """{"choice":$index}"""
    override fun lastStats(): GenerationStats? = null
    override fun cancel() = Unit
    override fun close() = Unit
}
