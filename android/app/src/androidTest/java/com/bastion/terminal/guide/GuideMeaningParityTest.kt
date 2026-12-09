package com.bastion.terminal.guide

import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import kotlin.math.abs
import kotlin.math.sqrt

/**
 * The phone-vs-PC parity check for the Guides tag search (build-sheet decision 21): this device embeds every golden
 * question itself (EmbeddingGemma 2 on LiteRT-LM, CPU) and must list what the PC's frozen setting listed
 * (guide_tags_build.py's golden file). The rule was written into the golden file before any phone ran (its "parity"
 * field):
 * - every case lists the PC's pages in the PC's order, except that a case may differ only where a page's PC meaning
 *   score is within 0.005 of a floor (low, high, or the nearest not-covered entry plus the margin), and at most 1% of
 *   cases may differ;
 * - for the cases with a PC query vector, this device's vector has cosine at least 0.999 with it.
 * It also ranks every case with the PC's own cosines on this device's runtime (logarithms, sums, stemmer), which must
 * give exactly the PC's pages and word scores.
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
        val golden = JSONObject(assets.open("guides-tags-golden.json").bufferedReader().use { it.readText() })
        val guides = GuideStore.parse(target.assets.open(GuideStore.ASSET).bufferedReader().use { it.readText() })
        val loaded = System.nanoTime()
        val tags = GuideTags(guides, GuideVectors.parse(target.assets.open(GuideVectors.ASSET).use { it.readBytes() }))
        Log.i(TAG, "vectors read in ${(System.nanoTime() - loaded) / 1_000_000} ms")

        val opened = System.nanoTime()
        val meaning = GuideMeaning.open(model!!, File(target.cacheDir, "parity-test").apply { mkdirs() })
        Log.i(TAG, "engine opened in ${(System.nanoTime() - opened) / 1_000_000} ms")

        val cases = golden.getJSONArray("cases")
        val embedMs = ArrayList<Double>()
        val rankMs = ArrayList<Double>()
        var differ = 0
        val notBorderline = ArrayList<String>()
        val exactWrong = ArrayList<String>()
        var worstCosine = 1.0
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val q = c.getString("q")
            val want = strings(c.getJSONArray("pages"))
            val pcAll = c.getJSONArray("all").let { a -> FloatArray(a.length()) { a.getDouble(it).toFloat() } }
            val pcDecoy = c.getDouble("decoy")

            // This runtime, the PC's cosines: exactly the PC's pages and word scores.
            val exact = tags.rank(q, pcAll, pcDecoy.toFloat())
            val tag = c.getJSONObject("tag")
            if (exact.pages.map { tags.ids[it] } != want || exact.tag.keys != tag.keyNames() ||
                tag.keyNames().any { tag.getDouble(it) != exact.tag.getValue(it) }
            ) {
                exactWrong += q
                Log.i(TAG, "EXACT \"$q\": PC $want, phone ${exact.pages.map { tags.ids[it] }}")
            }

            // This device's own question vector, through what the screen calls.
            val t0 = System.nanoTime()
            val v = meaning.queryVector(q)
            val t1 = System.nanoTime()
            val got = tags.filter(q, v).hits.map { it.id }
            val t2 = System.nanoTime()
            embedMs += (t1 - t0) / 1e6
            rankMs += (t2 - t1) / 1e6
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
            val floors = listOf(GuideTags.LOW, GuideTags.HIGH, pcDecoy + GuideTags.MARGIN)
            val changed = (got.toSet() union want.toSet()) - (got.toSet() intersect want.toSet())
            val borderline = changed.isNotEmpty() && changed.all { id ->
                val pc = pcAll[tags.ids.indexOf(id)].toDouble()
                floors.any { f -> abs(pc - f) <= 0.005 }
            }
            Log.i(TAG, "DIFF \"$q\": PC $want, phone $got, ${if (borderline) "borderline" else "NOT borderline"}")
            if (!borderline) notBorderline += q
        }
        embedMs.sort()
        rankMs.sort()
        val summary = "SUMMARY ${cases.length()} cases, $differ differ (${notBorderline.size} not borderline), " +
            "${exactWrong.size} differ with the PC's cosines, worst cosine with PC vectors ${"%.6f".format(worstCosine)}, " +
            "embedding median ${"%.1f".format(embedMs[embedMs.size / 2])} ms (90th ${"%.1f".format(embedMs[embedMs.size * 9 / 10])}), " +
            "scoring and ranking median ${"%.1f".format(rankMs[rankMs.size / 2])} ms (90th ${"%.1f".format(rankMs[rankMs.size * 9 / 10])}) per question"
        Log.i(TAG, summary)
        assertTrue(summary, exactWrong.isEmpty())
        assertTrue(summary, notBorderline.isEmpty())
        assertTrue(summary, differ <= cases.length() / 100)
        assertTrue(summary, worstCosine >= 0.999)
    }

    private fun strings(a: JSONArray) = (0 until a.length()).map { a.getString(it) }

    private fun JSONObject.keyNames(): Set<String> = keys().asSequence().toSet()

    private companion object {
        const val TAG = "GuideParity"
    }
}
