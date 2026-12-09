package com.bastion.terminal.guide

import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.json.JSONObject
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import kotlin.math.abs
import kotlin.math.sqrt

/**
 * Trinity step 4, the phone-vs-PC parity check for the Guides meaning hybrid: this device embeds every golden question
 * itself (EmbeddingGemma 2 on LiteRT-LM, CPU) and must list what the PC's frozen hybrid listed. The rule was written
 * into the golden file before any phone ran (its "parity" field):
 * - every case lists the PC's pages in the PC's order, except that a case may differ only where a page's PC score is
 *   within 0.005 of a floor, and at most 1% of cases may differ;
 * - for the cases with a PC question vector, this device's vector has cosine at least 0.999 with it.
 *
 * Skipped when the model is not on the device (`tools/provision.ps1` copies it). Logs every difference and a SUMMARY
 * under "GuideParity", with the time per question.
 */
@RunWith(AndroidJUnit4::class)
class GuideMeaningParityTest {
    @Test
    fun thePhoneListsWhatThePcListed() {
        val target = InstrumentationRegistry.getInstrumentation().targetContext
        val model = GuideMeaning.find(target.externalMediaDirs.filterNotNull())
        assumeTrue("no meaning model on this device", model != null)
        val assets = InstrumentationRegistry.getInstrumentation().context.assets
        val golden = JSONObject(assets.open("guides-hybrid-golden.json").bufferedReader().use { it.readText() })
        val guides = GuideStore.parse(target.assets.open(GuideStore.ASSET).bufferedReader().use { it.readText() })
        val hybrid = GuideHybrid(guides, GuideVectors.parse(target.assets.open(GuideVectors.ASSET).use { it.readBytes() }))

        val opened = System.nanoTime()
        val meaning = GuideMeaning.open(model!!, File(target.cacheDir, "parity-test").apply { mkdirs() })
        Log.i(TAG, "engine opened in ${(System.nanoTime() - opened) / 1_000_000} ms")

        val cases = golden.getJSONArray("cases")
        val times = ArrayList<Long>()
        var differ = 0
        val notBorderline = ArrayList<String>()
        var worstCosine = 1.0
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val q = c.getString("q")
            val t0 = System.nanoTime()
            val v = meaning.queryVector(q)
            times += (System.nanoTime() - t0) / 1_000_000
            val got = hybrid.filter(q, v).hits.map { it.id }
            val want = (0 until c.getJSONArray("pages").length()).map { c.getJSONArray("pages").getString(it) }
            c.optJSONArray("vector")?.let { pc ->
                var dot = 0.0; var a = 0.0; var b = 0.0
                for (k in 0 until pc.length()) {
                    val x = pc.getDouble(k); val y = v[k].toDouble()
                    dot += x * y; a += x * x; b += y * y
                }
                worstCosine = minOf(worstCosine, dot / sqrt(a * b))
            }
            if (got == want) continue
            differ++
            val pcScores = (0 until c.getJSONArray("top").length()).associate { k ->
                c.getJSONArray("top").getJSONArray(k).let { it.getString(0) to it.getDouble(1) }
            }
            val changed = (got.toSet() union want.toSet()) - (got.toSet() intersect want.toSet())
            val reorderedOnly = changed.isEmpty()
            val borderline = !reorderedOnly && changed.all { id ->
                pcScores[id]?.let { s -> abs(s - GuideHybrid.HIGH) <= 0.005 || abs(s - GuideHybrid.LOW) <= 0.005 } == true
            }
            Log.i(TAG, "DIFF \"$q\": PC $want, phone $got, ${if (borderline) "borderline" else "NOT borderline"}")
            if (!borderline) notBorderline += q
        }
        times.sort()
        val summary = "SUMMARY ${cases.length()} cases, $differ differ (${notBorderline.size} not borderline), " +
            "worst cosine with PC vectors ${"%.6f".format(worstCosine)}, median ${times[times.size / 2]} ms, " +
            "90th ${times[times.size * 9 / 10]} ms per question"
        Log.i(TAG, summary)
        assertTrue(summary, notBorderline.isEmpty())
        assertTrue(summary, differ <= cases.length() / 100)
        assertTrue(summary, worstCosine >= 0.999)
    }

    private companion object {
        const val TAG = "GuideParity"
    }
}
