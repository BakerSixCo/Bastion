package com.bastion.terminal.ai

import android.os.ParcelFileDescriptor
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.bastion.terminal.mesh.MeshAutoResponder
import com.bastion.terminal.mesh.MeshAutoResponder.CardMatch
import org.json.JSONObject
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Match both radio question sets against test-only copies of all source cards, on the device, with the production
 * matcher. It is code only in every build (owner 2026-12-07: no model pick step for the radio).
 * Stage bastion-radio-cards.json, bastion-radio-questions.json and bastion-radio-questions-holdout.json
 * under /data/local/tmp. The test reads those files as shell and keeps the cards local to the test.
 */
@RunWith(AndroidJUnit4::class)
class RadioCardEvalTest {
    @Test
    fun matchTuningCorpus() {
        evaluate("radio-questions.json", minimumCases = 80, minimumNone = 20)
    }

    @Test
    fun matchHoldoutCorpus() {
        evaluate("radio-questions-holdout.json", minimumCases = 40, minimumNone = 12)
    }

    private fun evaluate(filename: String, minimumCases: Int, minimumNone: Int) {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        fun readStaged(name: String): String {
            val file = "/data/local/tmp/$name"
            val descriptor = instrumentation.uiAutomation.executeShellCommand("cat $file")
            return ParcelFileDescriptor.AutoCloseInputStream(descriptor).bufferedReader().use { it.readText() }
                .also { check(it.startsWith("{")) { "stage $file before running RadioCardEvalTest" } }
        }

        val cards = CardStore.parse(readStaged("bastion-radio-cards.json"))
        val cardIds = cards.map { it.id }.toSet()
        val cases = JSONObject(readStaged("bastion-$filename")).getJSONArray("cases")
        check(cardIds.size >= 55 && cardIds.size == cards.size) { "stage the full set of unique real cards" }
        check(cases.length() >= minimumCases) { "stage the complete $filename corpus" }
        var right = 0
        var wrong = 0
        var menuWithExpected = 0
        var menuWithoutExpected = 0
        var menuOnNone = 0
        var notCovered = 0
        var noneCases = 0
        for (i in 0 until cases.length()) {
            val case = cases.getJSONObject(i)
            val question = case.getString("question")
            val expected = case.getString("expected")
            if (expected == "none") noneCases++ else check(expected in cardIds) {
                "$filename: unknown expected card $expected"
            }
            when (val decision = MeshAutoResponder.matchCard(question, cards)) {
                is CardMatch.Found -> if (decision.card.id == expected) right++ else {
                    wrong++
                    Log.i(TAG, "WRONG corpus=$filename case=${i + 1} expected=$expected picked=${decision.card.id}")
                }
                is CardMatch.Menu -> when {
                    expected == "none" -> menuOnNone++
                    decision.cards.any { it.id == expected } -> menuWithExpected++
                    else -> menuWithoutExpected++
                }
                CardMatch.NotCovered -> notCovered++
            }
        }
        Log.i(
            TAG,
            "SUMMARY mode=code-only corpus=$filename cards=${cards.size} cases=${cases.length()} right-card=$right wrong-card=$wrong " +
                "menu-with-expected=$menuWithExpected menu-without-expected=$menuWithoutExpected " +
                "menu-on-none=$menuOnNone not-covered=$notCovered",
        )
        check(noneCases >= minimumNone) { "$filename needs at least $minimumNone unmatched cases" }
        check(wrong == 0) { "$filename: $wrong wrong matches" }
    }

    private companion object { const val TAG = "RadioEval" }
}
