package com.bastion.terminal.guide

import java.nio.ByteBuffer
import java.nio.ByteOrder

/**
 * The page-name vectors of the meaning hybrid. Every name of every Guides page (its title, topic names and publisher
 * headings; never its text) was embedded once on the PC by EmbeddingGemma 2 on LiteRT-LM 0.19.1, the app's runtime:
 * `tools/knowledge/source-pilot/guide_hybrid.py build`, asset `knowledge/guides-vectors.bin`. The phone embeds only the
 * question ([GuideMeaning]).
 */
class GuideVectors(
    val dim: Int,
    /** Page ids in the PC's page order (ties in the ranking go to the earlier page, as on the PC). */
    val ids: List<String>,
    /** The page index of each row. */
    val page: IntArray,
    /** The name each row embeds. */
    val names: List<String>,
    /** Row-major, [dim] floats per row, unit length. */
    val values: FloatArray,
) {
    val rows: Int get() = page.size

    /** Each page's best cosine with [q] (unit length, as the rows are), in [ids] order; -1 for a page with no row. */
    fun best(q: FloatArray): DoubleArray {
        require(q.size == dim) { "query vector has ${q.size} values, not $dim" }
        val out = DoubleArray(ids.size) { -1.0 }
        for (r in 0 until rows) {
            var s = 0.0
            val o = r * dim
            for (k in 0 until dim) s += q[k].toDouble() * values[o + k].toDouble()
            if (s > out[page[r]]) out[page[r]] = s
        }
        return out
    }

    /** Null when these vectors are for exactly [guides]' pages and names; otherwise why not (fail closed). */
    fun mismatch(guides: Guides): String? {
        if (ids.toSet() != guides.byId.keys) return "the vectors are for other pages"
        val have = HashMap<String, MutableSet<String>>()
        for (r in 0 until rows) have.getOrPut(ids[page[r]]) { HashSet() } += names[r]
        for (p in guides.pages) {
            val want = (listOf(p.title) + p.topics + p.sections.flatMap { it.path }).toSet()
            if (have[p.id] != want) return "the names of ${p.id} changed since the vectors were built"
        }
        return null
    }

    companion object {
        const val ASSET = "knowledge/guides-vectors.bin"

        /**
         * Little-endian: "BGV1", int32 dim, int32 pages, int32 rows; per page an int16 byte length and its UTF-8 id;
         * per row an int32 page index, an int16 byte length and the UTF-8 name, then dim float32 values.
         */
        fun parse(bytes: ByteArray): GuideVectors {
            val b = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
            val magic = ByteArray(4).also { b.get(it) }
            require(String(magic, Charsets.US_ASCII) == "BGV1") { "not a guide vectors file" }
            val dim = b.int
            val pages = b.int
            val rows = b.int
            require(dim in 1..8192 && pages in 1..100_000 && rows in 1..1_000_000) { "bad header" }
            fun text(): String = ByteArray(b.short.toInt()).also { b.get(it) }.toString(Charsets.UTF_8)
            val ids = List(pages) { text() }
            val page = IntArray(rows)
            val names = ArrayList<String>(rows)
            val values = FloatArray(rows * dim)
            for (r in 0 until rows) {
                page[r] = b.int
                require(page[r] in 0 until pages) { "row $r points at no page" }
                names += text()
                for (k in 0 until dim) values[r * dim + k] = b.float
            }
            require(!b.hasRemaining()) { "trailing bytes" }
            return GuideVectors(dim, ids, page, names, values)
        }
    }
}

/**
 * The Guides topic filter with meaning-based ranking: guide-challenge-1's frozen "hybrid"
 * (`tools/knowledge/source-pilot/guide_hybrid.py`; `docs/chatgpt-tasks/guide-challenge-1-report.md`). A page is listed
 * when its best name scores at least [HIGH] against the question, or when it holds a rare query word (the common-terms
 * rule with the Snowball stemmer, guide_v2.py) and scores at least [LOW]; best score first, at most [GuideFilter.LIMIT].
 * Words no page holds are named on screen, as with word search. On the sealed set it found the right page for 80 of
 * 166 lay situations against 69 for word search, and listed nothing for 105 of 188 uncovered topics against 33.
 * Since guide-challenge-4 it is the listing gate of [GuideRevised]: whether anything is listed, and the unknown words.
 * Nothing here answers a question: it only orders page names.
 */
class GuideHybrid(guides: Guides, private val vectors: GuideVectors) {
    private val words = GuideFilter(
        guides.pages.map { GuideFilter.Doc(it.id, it.filterWords(GuideFilter.Stemmer.SNOWBALL)) },
        limit = guides.pages.size,
        stemmer = GuideFilter.Stemmer.SNOWBALL,
    )

    init {
        vectors.mismatch(guides)?.let { throw IllegalArgumentException(it) }
    }

    /** The pages for [query], given its question vector [q] (from [GuideMeaning.queryVector]). */
    fun filter(query: String, q: FloatArray): GuideFilter.Result = rank(query, vectors.best(q))

    /** The pages for [query], given each page's best score [best] ([GuideVectors.best], in [ids] order). */
    fun rank(query: String, best: DoubleArray): GuideFilter.Result {
        require(best.size == vectors.ids.size) { "${best.size} scores for ${vectors.ids.size} pages" }
        val w = words.filter(query)
        val rare = w.hits.associateBy { it.id }
        val listed = vectors.ids.indices
            .sortedWith(compareBy<Int> { -best[it] }.thenBy { it })
            .filter { best[it] >= HIGH || (vectors.ids[it] in rare && best[it] >= LOW) }
            .take(GuideFilter.LIMIT)
        val hits = listed.map { i ->
            val id = vectors.ids[i]
            rare[id] ?: GuideFilter.Hit(id, emptyList(), emptyList())
        }
        return GuideFilter.Result(w.terms, hits, w.unknown, w.unknownWords)
    }

    /** Page ids in the PC's page order. */
    val ids: List<String> get() = vectors.ids

    /** Each page's best score for [q], in [ids] order. */
    fun best(q: FloatArray): DoubleArray = vectors.best(q)

    /** Each page's best score for [q], by page id (for the parity test). */
    fun scores(q: FloatArray): Map<String, Double> = vectors.best(q).let { b -> vectors.ids.withIndex().associate { (i, id) -> id to b[i] } }

    companion object {
        /** Floors frozen in guide-challenge-1 (tuning sweep 12-08). */
        const val HIGH = 0.73
        const val LOW = 0.62

        /** EmbeddingGemma's retrieval prompt for a query (google/embeddinggemma-2 model card), as on the PC. */
        const val QUERY = "task: search result | query: "
    }
}
