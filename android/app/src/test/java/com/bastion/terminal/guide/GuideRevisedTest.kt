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
 * The phone's Guides meaning search ranks as guide-challenge-4's frozen primary does on the PC
 * (`guide_tags.revised_candidate`, golden file from `tools/knowledge/source-pilot/guide_tags_build.py`): both vector
 * assets are the built ones and match the Guides pages; the setting is the PC's; with the PC's own scores every case
 * gives the PC's hybrid list, tag ranking (terms, unknown words, word scores) and revised list and unknown words; and
 * with the PC's question vectors the phone computes the PC's scores and lists the PC's pages. The question vectors the
 * phone computes itself are checked on a device (`GuideMeaningParityTest`).
 */
class GuideRevisedTest {
    /** Shared with the device parity test, so it lives in the androidTest assets. */
    private val golden = JSONObject(file("src/androidTest/assets/guides-revised-golden.json").readText())
    private val guides = GuideStore.parse(GuideFilterTest.asset().readText())
    private val tagBytes = file("src/main/assets/${GuideTagVectors.ASSET}").readBytes()
    private val nameBytes = file("src/main/assets/${GuideVectors.ASSET}").readBytes()
    private val tagVectors = GuideTagVectors.parse(tagBytes)
    private val tags = GuideTags(guides, tagVectors)
    private val hybrid = GuideHybrid(guides, GuideVectors.parse(nameBytes))
    private val revised = GuideRevised(hybrid, tags)
    private val cases = golden.getJSONArray("cases")

    @Test
    fun theVectorsAreTheBuiltOnesForThesePages() {
        val v = golden.getJSONObject("vectors")
        val t = v.getJSONObject("tags")
        assertEquals(t.getString("file"), GuideTagVectors.ASSET.substringAfterLast('/'))
        assertEquals(t.getString("sha256"), sha256(tagBytes))
        assertEquals(t.getInt("rows"), tagVectors.rows)
        assertEquals(t.getInt("dim"), tagVectors.dim)
        assertEquals(t.getInt("pages"), tagVectors.ids.size)
        assertNull(tagVectors.mismatch(guides))
        val h = v.getJSONObject("hybrid")
        assertEquals(h.getString("file"), GuideVectors.ASSET.substringAfterLast('/'))
        assertEquals(h.getString("sha256"), sha256(nameBytes))
        assertEquals(hybrid.ids, tags.ids)
    }

    @Test
    fun theSettingIsThePcsFrozenOne() {
        assertEquals("tags", golden.getString("order"))
        val f = golden.getJSONObject("final")
        assertEquals(f.getDouble("low"), GuideTags.LOW, 0.0)
        assertEquals(f.getDouble("high"), GuideTags.HIGH, 0.0)
        assertEquals(f.getDouble("common"), GuideTags.COMMON, 0.0)
        assertEquals(f.getDouble("min_score"), GuideTags.MIN_SCORE, 0.0)
        assertEquals(f.getDouble("margin"), GuideTags.MARGIN, 0.0)
        assertEquals(f.getInt("fuse"), GuideTags.FUSE)
        assertTrue("keywords are matched to tags by words, not by meaning", f.isNull("tau"))
        assertEquals(golden.getDouble("high"), GuideHybrid.HIGH, 0.0)
        assertEquals(golden.getDouble("low"), GuideHybrid.LOW, 0.0)
        assertEquals(golden.getInt("limit"), GuideFilter.LIMIT)
        assertEquals(golden.getString("query"), GuideHybrid.QUERY)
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
    fun withThePcsScoresEveryCaseListsThePcsPages() {
        assertTrue("the golden file has its cases", cases.length() > 1000)
        var listing = 0
        val wrong = ArrayList<String>()
        for (k in 0 until cases.length()) {
            val c = cases.getJSONObject(k)
            val q = c.getString("q")
            val h = c.getJSONObject("hybrid")
            val t = c.getJSONObject("tags")
            val best = h.getJSONArray("best").let { a -> DoubleArray(a.length()) { a.getDouble(it) } }
            val all = t.getJSONArray("all").let { a -> FloatArray(a.length()) { a.getDouble(it).toFloat() } }
            // The PC's tag cosines are float32 values written in full; reading them back as floats is exact.
            for (i in all.indices) assertEquals(t.getJSONArray("all").getDouble(i), all[i].toDouble(), 0.0)
            val decoy = t.getDouble("decoy").toFloat()

            val hr = hybrid.rank(q, best)
            assertEquals(q, strings(h.getJSONArray("pages")), hr.hits.map { it.id })
            assertEquals(q, strings(c.getJSONArray("unknown")), hr.unknown)

            val tr = tags.rank(q, all, decoy)
            assertEquals(q, strings(t.getJSONArray("terms")), tr.terms)
            assertEquals(q, strings(t.getJSONArray("unknown")), tr.unknown)
            val tag = t.getJSONObject("tag")
            assertEquals(q, tag.keyNames(), tr.tag.keys)
            for (id in tag.keyNames()) assertEquals("$q $id", tag.getDouble(id), tr.tag.getValue(id), 1e-9)
            assertEquals(q, strings(t.getJSONArray("pages")), tr.pages.map { tags.ids[it] })

            val want = strings(c.getJSONArray("pages"))
            assertEquals(q, want, GuideRevised.order(strings(h.getJSONArray("pages")), strings(t.getJSONArray("pages"))))
            val r = revised.rank(q, best, all, decoy)
            val got = r.hits.map { it.id }
            if (got != want || r.unknown != strings(c.getJSONArray("unknown"))) {
                wrong += "\"$q\": PC $want ${c.getJSONArray("unknown")}, phone $got ${r.unknown}"
            }
            if (want.isNotEmpty()) listing++
        }
        assertEquals(emptyList<String>(), wrong)
        assertTrue("cases that list a page", listing > 500)
    }

    @Test
    fun withThePcsQuestionVectorsThePhoneListsThePcsPages() {
        var checked = 0
        val wrong = ArrayList<String>()
        for (k in 0 until cases.length()) {
            val c = cases.getJSONObject(k)
            val v = c.optJSONArray("vector") ?: continue
            val q = c.getString("q")
            val vec = FloatArray(v.length()) { v.getDouble(it).toFloat() }
            val s = tags.scores(vec)
            val all = c.getJSONObject("tags").getJSONArray("all")
            for (i in 0 until all.length()) assertEquals("$q ${tags.ids[i]}", all.getDouble(i), s.all[i].toDouble(), 1e-5)
            assertEquals("$q not covered", c.getJSONObject("tags").getDouble("decoy"), s.decoy.toDouble(), 1e-5)
            val best = c.getJSONObject("hybrid").getJSONArray("best")
            val hb = hybrid.best(vec)
            for (i in 0 until best.length()) assertEquals("$q ${hybrid.ids[i]}", best.getDouble(i), hb[i], 1e-5)
            val shown = revised.filter(q, vec)
            val want = strings(c.getJSONArray("pages"))
            if (shown.hits.map { it.id } != want || shown.unknown != strings(c.getJSONArray("unknown"))) {
                wrong += "\"$q\": PC $want, phone ${shown.hits.map { it.id }}"
            }
            // What the screen shows: the user's own words, never tag text, and nothing for a page listed by meaning alone.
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
    fun theHybridDecidesWhetherAnythingIsListed() {
        assertEquals(emptyList<String>(), GuideRevised.order(emptyList(), listOf("a", "b")))
        assertEquals(listOf("b", "c", "a"), GuideRevised.order(listOf("a", "b"), listOf("b", "c")))
        assertEquals(listOf("t1", "t2", "t3", "t4", "t5"), GuideRevised.order(listOf("h1"), listOf("t1", "t2", "t3", "t4", "t5")))
        assertEquals(listOf("t1", "h1", "h2", "h3", "h4"), GuideRevised.order(listOf("h1", "h2", "h3", "h4", "h5"), listOf("t1")))
    }

    @Test
    fun vectorsForOtherPagesOrNamesAreRefused() {
        val v = tagVectors
        val other = GuideTagVectors(v.dim, v.ids.map { "$it-x" }, v.page, v.kind, v.texts, v.halves)
        assertEquals("the vectors are for other pages", other.mismatch(guides))
        assertThrows(IllegalArgumentException::class.java) { GuideTags(guides, other) }
        val first = (0 until v.rows).first { v.kind[it] == GuideTagVectors.NAME }
        val renamed = v.texts.toMutableList().also { it[first] = it[first] + " (changed)" }
        val changed = GuideTagVectors(v.dim, v.ids, v.page, v.kind, renamed, v.halves)
        assertEquals("the names of ${v.ids[v.page[first]]} changed since the vectors were built", changed.mismatch(guides))
    }

    @Test
    fun halvesAreDecodedExactly() {
        val cases = mapOf(
            0x0000 to 0f, 0x3c00 to 1f, 0xc000 to -2f, 0x3555 to 0.33325195f, 0x7bff to 65504f,
            0x0001 to Math.scalb(1f, -24), 0x03ff to Math.scalb(1023f, -24), 0x0400 to Math.scalb(1f, -14),
            0x7c00 to Float.POSITIVE_INFINITY, 0xfc00 to Float.NEGATIVE_INFINITY,
        )
        cases.forEach { (h, f) -> assertEquals("%04x".format(h), f.toRawBits(), GuideTagVectors.half(h).toRawBits()) }
        assertEquals((-0f).toRawBits(), GuideTagVectors.half(0x8000).toRawBits())
        assertTrue(GuideTagVectors.half(0x7e00).isNaN())
    }

    @Test
    fun wordScoresAreSummedAsPythonSums() {
        // Python 3.12: sum([0.1] * 10) == 1.0 and sum([0.1, 0.2, 0.3]) == 0.6 (Neumaier), not 0.9999999999999999 and
        // 0.6000000000000001 as a plain loop gives.
        assertEquals(1.0, GuideTags.pySum(List(10) { 0.1 }), 0.0)
        assertEquals(0.6, GuideTags.pySum(listOf(0.1, 0.2, 0.3)), 0.0)
        assertEquals(0.0, GuideTags.pySum(emptyList()), 0.0)
    }

    private fun file(path: String) = sequenceOf(File(path), File("app/$path")).first { it.isFile }

    private fun sha256(b: ByteArray) = MessageDigest.getInstance("SHA-256").digest(b).joinToString("") { "%02x".format(it.toInt() and 255) }

    private fun strings(a: JSONArray) = (0 until a.length()).map { a.getString(it) }

    private fun JSONObject.keyNames(): Set<String> = keys().asSequence().toSet()
}
