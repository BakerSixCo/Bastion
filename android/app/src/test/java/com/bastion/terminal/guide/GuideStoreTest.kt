package com.bastion.terminal.guide

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate

/** The guide pages the phone ships (assets/knowledge/guides.json), and how a bad item is refused rather than shown. */
class GuideStoreTest {
    private val real = GuideStore.parse(GuideFilterTest.asset().readText())

    @Test
    fun theShippedGuidesAllPass() {
        assertEquals("nothing refused", emptyList<String>(), real.refused)
        assertEquals(57, real.pages.size)
        assertEquals(41, real.topics.size)
        val inTopics = real.topics.flatMap { it.pages }.toSet()
        assertEquals("every page is in a topic (two taps at most)", emptyList<String>(), real.pages.map { it.id }.filter { it !in inTopics })
        assertTrue("there are emergency tiles", real.pinned.isNotEmpty())
        assertTrue("every pinned name is a topic", real.pinned.all { it in real.topicByName })
        val rows = real.pages.flatMap { p -> p.sections.flatMap { it.rows } }
        assertTrue("no blank row", rows.none { it.text.isBlank() })
        assertTrue("every url is https", real.pages.all { it.url.startsWith("https://") })
        val tables = rows.filter { it.kind == GuideRow.Kind.TABLE }
        assertTrue("the shipped tables are there", tables.isNotEmpty())
        assertEquals("every table is drawn as a grid", emptyList<String>(), tables.filterNot { GuideText.cellsMatch(it) }.map { it.text.take(60) })
    }

    @Test
    fun aFilteredPageOpensAtTheMatchingHeading() {
        val r = real.filter.filter("snake")
        val page = real.byId.getValue(r.hits.first().id)
        val at = page.targetSection(r.hits.first().terms)
        assertTrue("a section is targeted", at >= 0)
        assertTrue(page.sections[at].path.toString(), GuideFilter.wordsOf(page.sections[at].path.joinToString(" ")).contains("snak"))
        assertEquals("from the index, the top", -1, page.targetSection(emptyList()))
    }

    @Test
    fun readerLines() {
        val p = real.pages.first()
        assertNull("the recheck day itself is still current", GuideText.stale(p, p.recheckBy))
        assertEquals("Not checked as current since ${GuideText.date(p.retrieved)}", GuideText.stale(p, p.recheckBy.plusDays(1)))
        assertEquals(
            "Reproduced word for word from ${p.publisher} (${p.url}). BASTION is not affiliated with or endorsed by " +
                "${p.publisher} or the U.S. Government. The original is free at the source.",
            GuideText.footer(p),
        )
        assertEquals("Checked current 7 December 2026", GuideText.checked(p.copy(retrieved = LocalDate.of(2026, 12, 7))))
        assertEquals("1 page", GuideText.pageCount(1))
        assertEquals("3 pages", GuideText.pageCount(3))
    }

    @Test
    fun aGoodFileReads() {
        val g = GuideStore.parse(file(listOf(page("a"), page("b")), listOf(topic("T", "a", "b")), listOf("T")))
        assertEquals(emptyList<String>(), g.refused)
        assertEquals(listOf("a", "b"), g.pages.map { it.id })
        assertEquals(listOf("T"), g.pinned)
    }

    @Test
    fun aPageMissingWhatItMustHaveIsRefused() {
        val bad = listOf(
            page("no-publisher").apply { remove("publisher") },
            page("no-url").apply { remove("url") },
            page("http").apply { put("url", "http://example.gov/page") },
            page("no-sha").apply { remove("sha256") },
            page("short-sha").apply { put("sha256", "abc") },
            page("no-sections").apply { put("sections", JSONArray()) },
            page("empty-section").apply { put("sections", JSONArray().put(JSONObject().put("path", JSONArray().put("H")).put("rows", JSONArray()))) },
            page("blank-row", rowText = "   "),
            page("odd-kind", kind = "image"),
            page("bad-date").apply { put("retrieved", "last week") },
            page("no-title").apply { put("title", "") },
            page("null-publisher").apply { put("publisher", JSONObject.NULL) },
        )
        val g = GuideStore.parse(file(bad + page("good"), listOf(topic("T", *(bad.map { it.getString("id") } + "good").toTypedArray())), emptyList()))
        assertEquals(listOf("good"), g.pages.map { it.id })
        assertEquals(bad.size, g.refused.count { !it.startsWith("topic") })
        assertEquals("the topic keeps only the page that passed", listOf("good"), g.topicByName.getValue("T").pages)
    }

    @Test
    fun topicsAndTilesPointingNowhereAreDropped() {
        val g = GuideStore.parse(
            file(
                listOf(page("a"), page("a"), page("b").apply { remove("sha256") }),
                listOf(topic("Only b", "b"), topic("Ghost", "zzz"), topic("A", "a", "zzz"), topic("A", "a")),
                listOf("Only b", "A", "Not a topic"),
            ),
        )
        assertEquals("a duplicate id is refused", listOf("a"), g.pages.map { it.id })
        assertEquals(listOf("A"), g.topics.map { it.name })
        assertEquals(listOf("a"), g.topicByName.getValue("A").pages)
        assertEquals(listOf("A"), g.pinned)
        assertTrue(g.refused.toString(), g.refused.any { "duplicate id" in it } && g.refused.any { "Not a topic" in it } && g.refused.any { "unknown page zzz" in it })
    }

    @Test
    fun aFileThatIsNotGuidesIsNotRead() {
        assertFalse(runCatching { GuideStore.parse("not json") }.isSuccess)
        assertFalse(runCatching { GuideStore.parse("{\"format\": 2, \"pages\": []}") }.isSuccess)
        assertFalse(runCatching { GuideStore.parse("{\"format\": 1}") }.isSuccess)
    }

    private fun file(pages: List<JSONObject>, topics: List<JSONObject>, pinned: List<String>): String = JSONObject()
        .put("format", 1)
        .put("pages", JSONArray(pages))
        .put("topics", JSONArray(topics))
        .put("pinned", JSONArray(pinned))
        .toString()

    private fun topic(name: String, vararg pages: String) =
        JSONObject().put("name", name).put("area", "First aid").put("pages", JSONArray(pages.toList()))

    private fun page(id: String, rowText: String = "Call 911.", kind: String = "prose") = JSONObject()
        .put("id", id)
        .put("title", "Title $id")
        .put("publisher", "Centers for Disease Control and Prevention")
        .put("url", "https://www.cdc.gov/$id.html")
        .put("sha256", "0".repeat(64))
        .put("edition", "2026-01-01")
        .put("retrieved", "2026-12-07")
        .put("recheckBy", "2027-12-07")
        .put("lastReviewed", JSONObject.NULL)
        .put("audience", "lay")
        .put("topics", JSONArray().put("T"))
        .put(
            "sections",
            JSONArray().put(
                JSONObject().put("path", JSONArray().put("Heading")).put("rows", JSONArray().put(JSONObject().put("kind", kind).put("text", rowText))),
            ),
        )
}
