package com.bastion.terminal.guide

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.security.MessageDigest

/**
 * The phone's meaning hybrid ranks as the PC's frozen hybrid did (guide_hybrid.py build's golden file): the vectors
 * asset is the built one and matches the Guides pages, the Snowball word part gives the PC's rare-word pages for every
 * case, and with the PC's own question vectors the phone lists the PC's pages in the PC's order. The question vectors
 * the phone computes itself are checked on a device (`GuideMeaningParityTest`).
 */
class GuideHybridTest {
    /** Shared with the device parity test, so it lives in the androidTest assets. */
    private val golden = JSONObject(
        sequenceOf(File("src/androidTest/assets/guides-hybrid-golden.json"), File("app/src/androidTest/assets/guides-hybrid-golden.json"))
            .first { it.isFile }.readText(),
    )
    private val guides = GuideStore.parse(GuideFilterTest.asset().readText())
    private val bytes = sequenceOf(File("src/main/assets/${GuideVectors.ASSET}"), File("app/src/main/assets/${GuideVectors.ASSET}")).first { it.isFile }.readBytes()
    private val vectors = GuideVectors.parse(bytes)

    @Test
    fun theVectorsAreTheBuiltOnesForThesePages() {
        val sha = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it.toInt() and 255) }
        val v = golden.getJSONObject("vectors")
        assertEquals(v.getString("sha256"), sha)
        assertEquals(v.getInt("rows"), vectors.rows)
        assertEquals(v.getInt("dim"), vectors.dim)
        assertNull(vectors.mismatch(guides))
        assertEquals(golden.getDouble("high"), GuideHybrid.HIGH, 0.0)
        assertEquals(golden.getDouble("low"), GuideHybrid.LOW, 0.0)
        assertEquals(golden.getString("query"), GuideHybrid.QUERY)
        assertEquals(golden.getJSONObject("model").getString("sha256"), GuideMeaning.SHA256)
    }

    @Test
    fun theWordPartGivesThePcsRareWordPages() {
        val words = GuideFilter(
            guides.pages.map { GuideFilter.Doc(it.id, it.filterWords(GuideFilter.Stemmer.SNOWBALL)) },
            limit = guides.pages.size,
            stemmer = GuideFilter.Stemmer.SNOWBALL,
        )
        val cases = golden.getJSONArray("cases")
        assertTrue(cases.length() > 500)
        val wrong = ArrayList<String>()
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val r = words.filter(c.getString("q"))
            if (r.hits.map { it.id }.toSet() != strings(c.getJSONArray("rare")).toSet() || r.unknown != strings(c.getJSONArray("unknown"))) {
                wrong += c.getString("q")
            }
        }
        assertEquals(emptyList<String>(), wrong)
    }

    @Test
    fun withThePcsQuestionVectorsThePhoneListsThePcsPages() {
        val hybrid = GuideHybrid(guides, vectors)
        val cases = golden.getJSONArray("cases")
        var checked = 0
        val wrong = ArrayList<String>()
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val v = c.optJSONArray("vector") ?: continue
            val q = FloatArray(v.length()) { v.getDouble(it).toFloat() }
            val r = hybrid.filter(c.getString("q"), q)
            if (r.hits.map { it.id } != strings(c.getJSONArray("pages"))) wrong += "${c.getString("q")}: ${r.hits.map { it.id }}"
            val scores = hybrid.scores(q)
            val top = c.getJSONArray("top")
            for (k in 0 until top.length()) {
                val (id, s) = top.getJSONArray(k).let { it.getString(0) to it.getDouble(1) }
                assertEquals("${c.getString("q")} $id", s, scores.getValue(id), 1e-5)
            }
            checked++
        }
        assertTrue("cases with a PC question vector", checked > 50)
        assertEquals(emptyList<String>(), wrong)
    }

    @Test
    fun vectorsForOtherPagesAreRefused() {
        val other = GuideVectors(vectors.dim, vectors.ids.map { "$it-x" }, vectors.page, vectors.names, vectors.values)
        assertEquals("the vectors are for other pages", other.mismatch(guides))
    }

    private fun strings(a: JSONArray) = (0 until a.length()).map { a.getString(it) }
}
