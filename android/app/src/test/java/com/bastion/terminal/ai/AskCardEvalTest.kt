package com.bastion.terminal.ai

import java.io.File
import kotlinx.coroutines.runBlocking
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class AskCardEvalTest {
    // Measured 12-05 (ask-route-eval-1): the stricter check turned 12 / 6 oracle right answers into menus and none into
    // "not answered". Asserted so a change in that cost shows up, not only printed.
    @Test fun tuning() = runBlocking<Unit> { evaluate("radio-questions.json", 91, oracleToMenuExpected = 12) }
    @Test fun holdout() = runBlocking<Unit> { evaluate("radio-questions-holdout.json", 59, oracleToMenuExpected = 6) }

    private enum class Picker { ORACLE, ADVERSARY, ABSTAIN }
    private enum class Outcome { RIGHT, WRONG, MENU, NOT_ANSWERED }

    private suspend fun evaluate(filename: String, size: Int, oracleToMenuExpected: Int) {
        val fixture = requireNotNull(javaClass.getResourceAsStream("/ask/cards.json"))
            .bufferedReader().use { it.readText() }
        val cards = CardStore.parse(fixture)
        val ids = cards.map { it.id }.toSet()
        assertEquals(55, cards.size)
        assertEquals(cards.size, ids.size)
        val repo = generateSequence(File(".").canonicalFile) { it.parentFile }
            .first { File(it, "tools/model-eval/$filename").isFile }
        val cases = JSONObject(File(repo, "tools/model-eval/$filename").readText()).getJSONArray("cases")
        assertEquals(size, cases.length())
        val totals = Picker.entries.associateWith { IntArray(Outcome.entries.size * 2) }
        val wrong = mutableListOf<String>()
        var oracleToMenu = 0
        var oracleToNotAnswered = 0

        for (i in 0 until cases.length()) {
            val case = cases.getJSONObject(i)
            val expected = case.getString("expected")
            assertTrue(expected == "none" || expected in ids)
            val question = case.getString("question")
            val options = CardRouter.candidates(question, cards)
            val oracle = options.indexOfFirst { it.id == expected } + 1
            val picks = mapOf(
                Picker.ORACLE to listOf(oracle),
                Picker.ADVERSARY to options.mapIndexedNotNull { j, card -> (j + 1).takeIf { card.id != expected } },
                Picker.ABSTAIN to listOf(0),
            )
            for ((picker, choices) in picks) {
                val counts = totals.getValue(picker)
                for (index in choices) {
                    val before = result(CardRouter.route(AskEvalPicker(index), question, cards), expected)
                    val route = AskSession.routeCard(AskEvalPicker(index), question, cards)
                    val after = when (route) {
                        is CardRoute.Found -> result(route.card, expected)
                        is CardRoute.Menu -> Outcome.MENU
                        CardRoute.NoMatch -> Outcome.NOT_ANSWERED
                    }
                    counts[before.ordinal]++
                    counts[Outcome.entries.size + after.ordinal]++
                    if (picker == Picker.ORACLE && before == Outcome.RIGHT) {
                        if (after == Outcome.MENU) oracleToMenu++
                        if (after == Outcome.NOT_ANSWERED) oracleToNotAnswered++
                    }
                    if (after == Outcome.WRONG && route is CardRoute.Found) {
                        wrong += "case ${i + 1} expected=$expected picked=${route.card.id}"
                    }
                }
            }
        }

        for ((picker, counts) in totals) {
            println("AskEval $filename $picker before=${counts.take(4)} after=${counts.drop(4)}")
        }
        println("AskEval $filename oracle right-to-menu=$oracleToMenu right-to-not-answered=$oracleToNotAnswered")
        assertTrue("$filename wrong auto-shown choices:\n${wrong.joinToString("\n")}", wrong.isEmpty())
        assertEquals("$filename oracle right answers that became menus", oracleToMenuExpected, oracleToMenu)
        assertEquals("$filename oracle right answers that became not answered", 0, oracleToNotAnswered)
    }

    private fun result(card: Card?, expected: String): Outcome = when {
        card == null -> Outcome.NOT_ANSWERED
        card.id == expected -> Outcome.RIGHT
        else -> Outcome.WRONG
    }
}
