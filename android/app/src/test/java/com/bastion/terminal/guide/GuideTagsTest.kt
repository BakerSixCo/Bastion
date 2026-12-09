package com.bastion.terminal.guide

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.security.MessageDigest

/**
 * The phone's tag search ranks as the PC's frozen setting does (guide_tags_build.py's golden file, guide_tags.py
 * `gated(**FINAL)`): the vectors asset is the built one and matches the Guides pages; every page's terms, every case's
 * terms, unknown words and word scores are the PC's; with the PC's own cosines every case lists the PC's pages in the
 * PC's order; and with the PC's question vectors the phone computes the PC's cosines. The question vectors the phone
 * computes itself are checked on a device (`GuideMeaningParityTest`).
 */
class GuideTagsTest {
    /** Shared with the device parity test, so it lives in the androidTest assets. */
    private val golden = JSONObject(
        sequenceOf(File("src/androidTest/assets/guides-tags-golden.json"), File("app/src/androidTest/assets/guides-tags-golden.json"))
            .first { it.isFile }.readText(),
    )
    private val guides = GuideStore.parse(GuideFilterTest.asset().readText())
    private val bytes = sequenceOf(File("src/main/assets/${GuideVectors.ASSET}"), File("app/src/main/assets/${GuideVectors.ASSET}")).first { it.isFile }.readBytes()
    private val vectors = GuideVectors.parse(bytes)
    private val tags = GuideTags(guides, vectors)
    private val cases = golden.getJSONArray("cases")

    @Test
    fun theVectorsAreTheBuiltOnesForThesePages() {
        val sha = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it.toInt() and 255) }
        val v = golden.getJSONObject("vectors")
        assertEquals(v.getString("sha256"), sha)
        assertEquals(v.getInt("rows"), vectors.rows)
        assertEquals(v.getInt("dim"), vectors.dim)
        assertEquals(v.getInt("pages"), vectors.ids.size)
        assertNull(vectors.mismatch(guides))
    }

    @Test
    fun theSettingIsThePcsFrozenOne() {
        val f = golden.getJSONObject("final")
        assertEquals(f.getDouble("low"), GuideTags.LOW, 0.0)
        assertEquals(f.getDouble("high"), GuideTags.HIGH, 0.0)
        assertEquals(f.getDouble("common"), GuideTags.COMMON, 0.0)
        assertEquals(f.getDouble("min_score"), GuideTags.MIN_SCORE, 0.0)
        assertEquals(f.getDouble("margin"), GuideTags.MARGIN, 0.0)
        assertEquals(f.getInt("fuse"), GuideTags.FUSE)
        assertTrue("keywords are matched to tags by words, not by meaning", f.isNull("tau"))
        assertEquals(golden.getInt("limit"), GuideFilter.LIMIT)
        assertEquals(golden.getString("query"), GuideTags.QUERY)
        assertEquals(golden.getJSONObject("model").getString("sha256"), GuideMeaning.SHA256)
        assertEquals(golden.getJSONObject("model").getString("file"), GuideMeaning.FILE)
    }

    @Test
    fun everyPagesTermsAreThePcs() {
        val want = golden.getJSONObject("pageTerms")
        assertEquals(want.keyNames(), tags.ids.toSet())
        val wrong = tags.ids.withIndex().filter { (i, id) ->
            val pc = strings(want.getJSONArray(id))
            pc.size != pc.toSet().size || tags.pageTerms[i] != pc.toSet()
        }.map { it.value }
        assertEquals(emptyList<String>(), wrong)
    }

    @Test
    fun withThePcsCosinesEveryCaseListsThePcsPages() {
        assertTrue("the golden file has its cases", cases.length() > 1000)
        val wrong = ArrayList<String>()
        for (k in 0 until cases.length()) {
            val c = cases.getJSONObject(k)
            val q = c.getString("q")
            val all = c.getJSONArray("all").let { a -> FloatArray(a.length()) { a.getDouble(it).toFloat() } }
            // The PC's cosines are float32 values written in full; reading them back as floats is exact.
            for (i in all.indices) assertEquals(c.getJSONArray("all").getDouble(i), all[i].toDouble(), 0.0)
            val r = tags.rank(q, all, c.getDouble("decoy").toFloat())
            assertEquals(q, strings(c.getJSONArray("terms")), r.terms)
            assertEquals(q, strings(c.getJSONArray("unknown")), r.unknown)
            val tag = c.getJSONObject("tag")
            assertEquals(q, tag.keyNames(), r.tag.keys)
            for (id in tag.keyNames()) assertEquals("$q $id", tag.getDouble(id), r.tag.getValue(id), 1e-9)
            val got = r.pages.map { tags.ids[it] }
            if (got != strings(c.getJSONArray("pages"))) wrong += "\"$q\": PC ${strings(c.getJSONArray("pages"))}, phone $got"
        }
        assertEquals(emptyList<String>(), wrong)
    }

    @Test
    fun withThePcsQuestionVectorsThePhoneComputesThePcsCosines() {
        var checked = 0
        val wrong = ArrayList<String>()
        for (k in 0 until cases.length()) {
            val c = cases.getJSONObject(k)
            val v = c.optJSONArray("vector") ?: continue
            val q = c.getString("q")
            val s = tags.scores(FloatArray(v.length()) { v.getDouble(it).toFloat() })
            val all = c.getJSONArray("all")
            for (i in 0 until all.length()) assertEquals("$q ${tags.ids[i]}", all.getDouble(i), s.all[i].toDouble(), 1e-5)
            assertEquals("$q not covered", c.getDouble("decoy"), s.decoy.toDouble(), 1e-5)
            // What the screen shows: the user's own words, never tag text, and nothing for a page listed by meaning alone.
            val shown = tags.filter(q, FloatArray(v.length()) { v.getDouble(it).toFloat() })
            assertTrue(shown.meaning)
            val typed = GuideFilter.tokens(q).toSet()
            for (hit in shown.hits) {
                if (!hit.words.all { it in typed }) wrong += "\"$q\" ${hit.id}: ${hit.words}"
                if (hit.words.isEmpty() != hit.terms.isEmpty()) wrong += "\"$q\" ${hit.id}: terms ${hit.terms}"
            }
            checked++
        }
        assertTrue("cases with a PC question vector", checked > 100)
        assertEquals(emptyList<String>(), wrong)
    }

    @Test
    fun vectorsForOtherPagesOrNamesAreRefused() {
        val other = GuideVectors(vectors.dim, vectors.ids.map { "$it-x" }, vectors.page, vectors.kind, vectors.texts, vectors.halves)
        assertEquals("the vectors are for other pages", other.mismatch(guides))
        assertThrows(IllegalArgumentException::class.java) { GuideTags(guides, other) }
        val first = (0 until vectors.rows).first { vectors.kind[it] == GuideVectors.NAME }
        val renamed = vectors.texts.toMutableList().also { it[first] = it[first] + " (changed)" }
        val changed = GuideVectors(vectors.dim, vectors.ids, vectors.page, vectors.kind, renamed, vectors.halves)
        assertEquals("the names of ${vectors.ids[vectors.page[first]]} changed since the vectors were built", changed.mismatch(guides))
    }

    @Test
    fun halvesAreDecodedExactly() {
        val cases = mapOf(
            0x0000 to 0f, 0x3c00 to 1f, 0xc000 to -2f, 0x3555 to 0.33325195f, 0x7bff to 65504f,
            0x0001 to Math.scalb(1f, -24), 0x03ff to Math.scalb(1023f, -24), 0x0400 to Math.scalb(1f, -14),
            0x7c00 to Float.POSITIVE_INFINITY, 0xfc00 to Float.NEGATIVE_INFINITY,
        )
        cases.forEach { (h, f) -> assertEquals("%04x".format(h), f.toRawBits(), GuideVectors.half(h).toRawBits()) }
        assertEquals((-0f).toRawBits(), GuideVectors.half(0x8000).toRawBits())
        assertTrue(GuideVectors.half(0x7e00).isNaN())
    }

    @Test
    fun wordScoresAreSummedAsPythonSums() {
        // Python 3.12: sum([0.1] * 10) == 1.0 and sum([0.1, 0.2, 0.3]) == 0.6 (Neumaier), not 0.9999999999999999 and
        // 0.6000000000000001 as a plain loop gives.
        assertEquals(1.0, GuideTags.pySum(List(10) { 0.1 }), 0.0)
        assertEquals(0.6, GuideTags.pySum(listOf(0.1, 0.2, 0.3)), 0.0)
        assertEquals(0.0, GuideTags.pySum(emptyList()), 0.0)
    }

    private fun strings(a: JSONArray) = (0 until a.length()).map { a.getString(it) }

    private fun JSONObject.keyNames(): Set<String> = keys().asSequence().toSet()
}
