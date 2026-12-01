package com.bastion.terminal.ai

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * Release builds never show AI-written answers (CLAUDE.md, card-first architecture). Found missing in code by the
 * 2026-11-30 design audit, item 1. Source-level guard in the style of NetworkGuardTest: the debug JVM test cannot run
 * the release value of BuildConfig.DEBUG, so it checks that every path to generation passes the policy first.
 */
class AiAnswerGateTest {
    private val src = sequenceOf(File("src/main/java"), File("app/src/main/java")).first { it.isDirectory }

    private fun read(path: String) = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith(path) }.readText()

    @Test
    fun policyIsTheDebugFlagAndNothingElse() {
        val policy = read("ai/AiAnswerPolicy.kt")
        assertTrue(
            "generationAllowed must be exactly BuildConfig.DEBUG",
            Regex("""val generationAllowed: Boolean get\(\) = BuildConfig\.DEBUG\s""").containsMatchIn(policy),
        )
    }

    @Test
    fun askChecksThePolicyBeforeTwoPaths() {
        val ask = read("ai/AskSession.kt")
        val gate = ask.indexOf("if (!AiAnswerPolicy.generationAllowed) { answer = AiAnswerPolicy.NOT_VERIFIED")
        val generate = ask.indexOf("CheckedAnswer.twoPaths(")
        assertTrue("AskSession must gate generation on AiAnswerPolicy", gate >= 0)
        assertTrue("the gate must come before CheckedAnswer.twoPaths", generate > gate)
    }

    @Test
    fun onlyAskSessionWritesAnswersForTheUser() {
        // Other callers of twoPaths (evals) live under src/androidTest, never in the app's main code.
        val callers = src.walkTopDown()
            .filter { it.isFile && it.extension == "kt" && it.readText().contains("CheckedAnswer.twoPaths(") }
            .map { it.invariantSeparatorsPath.substringAfter("terminal/") }
            .toList()
        assertEquals(listOf("ai/AskSession.kt"), callers)
    }
}
