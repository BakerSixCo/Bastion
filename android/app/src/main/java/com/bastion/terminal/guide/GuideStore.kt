package com.bastion.terminal.guide

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDate

/** One row of a publisher's section, exactly as the publisher wrote it. */
data class GuideRow(val kind: Kind, val text: String, val cells: List<List<String>>? = null, val caption: String? = null) {
    enum class Kind { PROSE, LIST, WARNING, TABLE }
}

/** A section of a page: its heading path (outermost first; empty for text before the first heading) and its rows. */
data class GuideSection(val path: List<String>, val rows: List<GuideRow>)

/** The publisher's own "last reviewed" or "last updated" line, and its date when it has one. */
data class GuideReviewed(val text: String?, val date: String?)

/** An official page, word for word (`tools/knowledge/source-pilot/guides_build.py` writes them). */
data class GuidePage(
    val id: String,
    val title: String,
    val publisher: String,
    val url: String,
    val sha256: String,
    val edition: String,
    val retrieved: LocalDate,
    val recheckBy: LocalDate,
    val lastReviewed: GuideReviewed?,
    val audience: String,
    val topics: List<String>,
    val sections: List<GuideSection>,
) {
    /** What the filter matches: the stemmed words of the title, the topic names and every heading. */
    fun filterWords(stemmer: GuideFilter.Stemmer = GuideFilter.Stemmer.LIGHT): Set<String> {
        val heads = sections.flatMap { it.path }.toSortedSet()
        return GuideFilter.wordsOf((listOf(title) + topics + heads).joinToString(" "), stemmer).toSet()
    }

    /**
     * Where a page opened from a filter result starts: the first section whose own heading holds one of the matched
     * [terms], else the first whose heading path does; -1 (the top) when none does or there are no terms.
     */
    fun targetSection(terms: List<String>): Int {
        if (terms.isEmpty()) return -1
        val own = sections.indexOfFirst { s -> s.path.lastOrNull()?.let { h -> GuideFilter.wordsOf(h).any { it in terms } } == true }
        if (own >= 0) return own
        return sections.indexOfFirst { s -> GuideFilter.wordsOf(s.path.joinToString(" ")).any { it in terms } }
    }
}

/** A topic name from the register's index, its area, and the pages under it. */
data class GuideTopic(val name: String, val area: String, val pages: List<String>)

/** What was read: the pages and topics that passed, the pinned emergency topics, and what was refused and why. */
class Guides(val pages: List<GuidePage>, val topics: List<GuideTopic>, val pinned: List<String>, val refused: List<String>) {
    val byId: Map<String, GuidePage> = pages.associateBy { it.id }
    val topicByName: Map<String, GuideTopic> = topics.associateBy { it.name }
    val filter: GuideFilter by lazy { GuideFilter(pages.map { GuideFilter.Doc(it.id, it.filterWords()) }) }

    /**
     * The meaning search (guide-challenge-4's revised), set by [GuideStore.load] when both vector files match these
     * pages; null otherwise, with [meaningRefused] saying why. It still needs the model on the phone ([GuideMeaning]).
     */
    @Volatile var revised: GuideRevised? = null
    @Volatile var meaningRefused: String? = null

    /** The meaning hybrid's word part (Snowball stemmer, guide_v2.py); not shown on its own. */
    val snowballFilter: GuideFilter by lazy {
        val s = GuideFilter.Stemmer.SNOWBALL
        GuideFilter(pages.map { GuideFilter.Doc(it.id, it.filterWords(s)) }, stemmer = s)
    }
}

/**
 * The Guides screen's pages (owner 12-07 "Proceed"): `assets/knowledge/guides.json`, read once off the main thread
 * and kept. Each item is checked and refused on its own (fail closed): a page with no sections, an empty section, a
 * blank or unknown row, a missing title, publisher, https url or sha256, or unreadable dates is dropped; topic entries
 * that point at a dropped or unknown page are dropped, and topics left empty with them. Nothing is ever repaired or
 * reworded. When the file cannot be read at all, or no page passes, [load] returns null and the screen says so.
 */
object GuideStore {
    const val ASSET = "knowledge/guides.json"
    private const val FORMAT = 1

    @Volatile private var cached: Guides? = null

    /** The guides if they have been read already (so a screen opened again draws at once), else null. */
    fun cached(): Guides? = cached

    /** The guides, or null when they could not be loaded. Off the main thread; parsed once. */
    suspend fun load(context: Context): Guides? = cached ?: withContext(Dispatchers.IO) {
        synchronized(this@GuideStore) {
            cached ?: runCatching {
                context.applicationContext.assets.open(ASSET).bufferedReader(Charsets.UTF_8).use { it.readText() }
            }.mapCatching { parse(it) }.getOrNull()?.takeIf { it.pages.isNotEmpty() }?.also { g ->
                runCatching {
                    val assets = context.applicationContext.assets
                    val names = assets.open(GuideVectors.ASSET).use { it.readBytes() }
                    val tags = assets.open(GuideTagVectors.ASSET).use { it.readBytes() }
                    GuideRevised(GuideHybrid(g, GuideVectors.parse(names)), GuideTags(g, GuideTagVectors.parse(tags)))
                }.onSuccess { g.revised = it }.onFailure { g.meaningRefused = it.message ?: it.javaClass.simpleName }
                cached = g
            }
        }
    }

    /** Pure: reads the whole file, refusing items one by one. Throws only when the file itself is not guides data. */
    fun parse(json: String): Guides {
        val root = JSONObject(json)
        require(root.opt("format") == FORMAT) { "unknown format" }
        val refused = ArrayList<String>()
        val pages = ArrayList<GuidePage>()
        val pageArray = root.getJSONArray("pages")
        for (i in 0 until pageArray.length()) {
            val o = pageArray.optJSONObject(i)
            val label = (o?.opt("id") as? String)?.takeIf { it.isNotBlank() } ?: "page ${i + 1}"
            try {
                if (o == null) throw Bad("not an object")
                val p = page(o)
                if (pages.any { it.id == p.id }) throw Bad("duplicate id")
                pages += p
            } catch (e: Bad) {
                refused += "$label: ${e.message}"
            }
        }
        val ids = pages.map { it.id }.toSet()
        val topics = ArrayList<GuideTopic>()
        val topicArray = root.optJSONArray("topics") ?: JSONArray()
        for (i in 0 until topicArray.length()) {
            val o = topicArray.optJSONObject(i)
            val name = (o?.opt("name") as? String)?.takeIf { it.isNotBlank() }
            if (o == null || name == null) { refused += "topic ${i + 1}: no name"; continue }
            if (topics.any { it.name == name }) { refused += "topic $name: duplicate"; continue }
            val listed = strings(o.optJSONArray("pages"))
            if (listed == null) { refused += "topic $name: no page list"; continue }
            listed.filter { it !in ids }.forEach { refused += "topic $name: unknown page $it" }
            val kept = listed.filter { it in ids }.distinct()
            if (kept.isEmpty()) { refused += "topic $name: no readable page"; continue }
            val area = (o.opt("area") as? String)?.takeIf { it.isNotBlank() } ?: "Other"
            topics += GuideTopic(name, area, kept)
        }
        val names = topics.map { it.name }.toSet()
        val pinned = ArrayList<String>()
        strings(root.optJSONArray("pinned")).orEmpty().forEach { n ->
            if (n in names) { if (n !in pinned) pinned += n } else refused += "pinned $n: not a topic"
        }
        return Guides(pages, topics, pinned, refused)
    }

    private class Bad(message: String) : Exception(message)

    private fun page(o: JSONObject): GuidePage {
        fun text(key: String): String = (o.opt(key) as? String)?.takeIf { it.isNotBlank() } ?: throw Bad("no $key")
        fun date(key: String): LocalDate = runCatching { LocalDate.parse(text(key)) }.getOrElse { throw Bad("bad $key") }
        val id = text("id")
        val url = text("url")
        if (!url.startsWith("https://") || url.any { it.isWhitespace() }) throw Bad("url is not https")
        val sha = text("sha256")
        if (sha.length != 64 || sha.any { it !in "0123456789abcdef" }) throw Bad("bad sha256")
        val sectionArray = o.optJSONArray("sections") ?: throw Bad("no sections")
        if (sectionArray.length() == 0) throw Bad("no sections")
        val sections = (0 until sectionArray.length()).map { i ->
            val s = sectionArray.optJSONObject(i) ?: throw Bad("section ${i + 1} is not an object")
            val path = strings(s.optJSONArray("path")) ?: throw Bad("section ${i + 1} has no path")
            if (path.any { it.isBlank() }) throw Bad("section ${i + 1} has a blank heading")
            val rowArray = s.optJSONArray("rows") ?: throw Bad("section ${i + 1} has no rows")
            if (rowArray.length() == 0) throw Bad("section ${i + 1} has no rows")
            GuideSection(path, (0 until rowArray.length()).map { j -> row(rowArray.optJSONObject(j), "section ${i + 1} row ${j + 1}") })
        }
        val reviewed = o.optJSONObject("lastReviewed")?.let { r ->
            GuideReviewed((r.opt("text") as? String)?.takeIf { it.isNotBlank() }, (r.opt("date") as? String)?.takeIf { it.isNotBlank() })
        }?.takeIf { it.text != null || it.date != null }
        return GuidePage(
            id = id,
            title = text("title"),
            publisher = text("publisher"),
            url = url,
            sha256 = sha,
            edition = o.opt("edition") as? String ?: "",
            retrieved = date("retrieved"),
            recheckBy = date("recheckBy"),
            lastReviewed = reviewed,
            audience = o.opt("audience") as? String ?: "",
            topics = strings(o.optJSONArray("topics")) ?: emptyList(),
            sections = sections,
        )
    }

    private fun row(o: JSONObject?, where: String): GuideRow {
        if (o == null) throw Bad("$where is not an object")
        val kind = when (o.opt("kind")) {
            "prose" -> GuideRow.Kind.PROSE
            "list" -> GuideRow.Kind.LIST
            "warning" -> GuideRow.Kind.WARNING
            "table" -> GuideRow.Kind.TABLE
            else -> throw Bad("$where has an unknown kind")
        }
        val text = (o.opt("text") as? String)?.takeIf { it.isNotBlank() } ?: throw Bad("$where is blank")
        val cells = o.optJSONArray("cells")?.let { a ->
            (0 until a.length()).map { i -> strings(a.optJSONArray(i)) ?: throw Bad("$where has unreadable cells") }
        }
        val caption = (o.opt("caption") as? String)?.takeIf { it.isNotBlank() }
        return GuideRow(kind, text, cells, caption)
    }

    /** A JSON array of strings, or null when it is missing or holds anything else. */
    private fun strings(a: JSONArray?): List<String>? {
        if (a == null) return null
        return (0 until a.length()).map { i -> a.opt(i) as? String ?: return null }
    }
}
