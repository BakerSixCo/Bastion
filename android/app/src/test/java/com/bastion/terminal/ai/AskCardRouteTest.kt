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

        val legacy = options.mapIndexed { i, _ -> CardRouter.route(Picker(i + 1), question, cards) }
        val current = options.mapIndexed { i, _ -> AskSession.routeCard(Picker(i + 1), question, cards) }

        val expected = "animal-bite-first-aid"
        println("AskRoute forced choices=${options.size} " +
            "before right=${legacy.count { it?.id == expected }} " +
            "wrong=${legacy.count { it != null && it.id != expected }} " +
            "after right=${current.count { it is CardRoute.Found && it.card.id == expected }} " +
            "wrong=${current.count { it is CardRoute.Found && it.card.id != expected }} " +
            "menu=${current.count { it is CardRoute.Menu }} " +
            "no-match=${current.count { it == CardRoute.NoMatch }}")

        val encounterIndex = options.indexOfFirst { it.id == "dangerous-animals-encounter" }
        assertEquals("dangerous-animals-encounter", legacy[encounterIndex]?.id)
        assertTrue(current[encounterIndex] is CardRoute.Menu)
        assertTrue((current[encounterIndex] as CardRoute.Menu).cards.any { it.id == "animal-bite-first-aid" })
        assertTrue(current.none { it is CardRoute.Found && it.card.id != "animal-bite-first-aid" })
        assertEquals(CardRoute.NoMatch, AskSession.routeCard(Picker(0), question, cards))

        val bite = cards.single { it.id == expected }
        val directChoice = CardRouter.candidates(bite.title, cards).indexOf(bite) + 1
        assertTrue(directChoice > 0)
        assertEquals(CardRoute.Found(bite), AskSession.routeCard(Picker(directChoice), bite.title, cards))
    }

    private class Picker(private val index: Int) : LocalModel {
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
}
