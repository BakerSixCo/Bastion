package com.bastion.terminal.guide

import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.abs
import kotlin.math.ln

/**
 * The tag search's rows: every name of every page (title, topic names, publisher headings), its hidden tags and short
 * situations (build-sheet decision 21, written from the page's own text with a verbatim snippet checked by code), and
 * the hidden "not covered" entries, each embedded once on the PC by EmbeddingGemma 2 on LiteRT-LM 0.19.1, the app's
 * runtime (`tools/knowledge/source-pilot/guide_tags_build.py`, asset `knowledge/guides-tags-vectors.bin`). Tags and
 * situations are never shown. The phone embeds only the question ([GuideMeaning]).
 */
class GuideTagVectors(
    val dim: Int,
    /** Page ids in the PC's page order (ties in the ranking go to the earlier page, as on the PC). */
    val ids: List<String>,
    /** The page index of each row; -1 for a "not covered" entry. */
    val page: IntArray,
    /** Each row's kind: [NAME], [TAG], [SITUATION] or [NOT_COVERED]. */
    val kind: ByteArray,
    /** The text each row embeds. */
    val texts: List<String>,
    /** Row-major, [dim] IEEE half-precision values per row (unit length before rounding), as stored. */
    val halves: ShortArray,
) {
    val rows: Int get() = page.size

    /** Row [r]'s dot product with [q], summed in double and rounded to float (the PC's float32 cosine). */
    fun dot(r: Int, q: DoubleArray): Float {
        var s = 0.0
        val o = r * dim
        for (k in 0 until dim) s += q[k] * HALF[halves[o + k].toInt() and 0xffff]
        return s.toFloat()
    }

    /** Each page's texts of the [kinds] given, in file order. */
    fun textsByPage(vararg kinds: Byte): List<List<String>> {
        val out = List(ids.size) { ArrayList<String>() }
        for (r in 0 until rows) if (page[r] >= 0 && kind[r] in kinds) out[page[r]] += texts[r]
        return out
    }

    /** Null when these rows are for exactly [guides]' pages and names; otherwise why not (fail closed). */
    fun mismatch(guides: Guides): String? {
        if (ids.toSet() != guides.byId.keys) return "the vectors are for other pages"
        val names = textsByPage(NAME)
        for (p in guides.pages) {
            val want = (listOf(p.title) + p.topics + p.sections.flatMap { it.path }).toSet()
            if (names[ids.indexOf(p.id)].toSet() != want) return "the names of ${p.id} changed since the vectors were built"
        }
        return null
    }

    companion object {
        const val ASSET = "knowledge/guides-tags-vectors.bin"
        const val NAME: Byte = 0
        const val TAG: Byte = 1
        const val SITUATION: Byte = 2
        const val NOT_COVERED: Byte = 3

        /** Every half-precision bit pattern as its exact value. */
        private val HALF = DoubleArray(65536) { half(it).toDouble() }

        /** An IEEE 754 half-precision value (16 bits) as a float, exactly (numpy's float16 to float32). */
        fun half(h: Int): Float {
            val sign = if (h and 0x8000 != 0) Int.MIN_VALUE else 0
            val exp = (h ushr 10) and 0x1f
            val mant = h and 0x3ff
            return when (exp) {
                0 -> if (sign != 0) -Math.scalb(mant.toFloat(), -24) else Math.scalb(mant.toFloat(), -24)
                0x1f -> Float.fromBits(sign or 0x7f800000 or (mant shl 13))
                else -> Float.fromBits(sign or ((exp - 15 + 127) shl 23) or (mant shl 13))
            }
        }

        /**
         * Little-endian: "BGV2", int32 dim, int32 pages, int32 rows; per page an int16 byte length and its UTF-8 id; per
         * row an int32 page index (-1 for a "not covered" entry), an int8 kind (0 name, 1 tag, 2 situation, 3 not
         * covered), an int16 byte length and the UTF-8 text, then dim float16 values.
         */
        fun parse(bytes: ByteArray): GuideTagVectors {
            val b = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
            val magic = ByteArray(4).also { b.get(it) }
            require(String(magic, Charsets.US_ASCII) == "BGV2") { "not a guide vectors file" }
            val dim = b.int
            val pages = b.int
            val rows = b.int
            require(dim in 1..8192 && pages in 1..100_000 && rows in 1..1_000_000) { "bad header" }
            fun text(): String {
                val n = b.short.toInt()
                require(n >= 0) { "bad text length" }
                return ByteArray(n).also { b.get(it) }.toString(Charsets.UTF_8)
            }
            val ids = List(pages) { text() }
            require(ids.toSet().size == pages) { "duplicate page id" }
            val page = IntArray(rows)
            val kind = ByteArray(rows)
            val texts = ArrayList<String>(rows)
            val halves = ShortArray(rows * dim)
            for (r in 0 until rows) {
                page[r] = b.int
                kind[r] = b.get()
                require(kind[r] in NAME..NOT_COVERED) { "row $r has an unknown kind" }
                require(if (kind[r] == NOT_COVERED) page[r] == -1 else page[r] in 0 until pages) { "row $r points at no page" }
                texts += text()
                b.asShortBuffer().get(halves, r * dim, dim)
                b.position(b.position() + 2 * dim)
            }
            require(!b.hasRemaining()) { "trailing bytes" }
            return GuideTagVectors(dim, ids, page, kind, texts, halves)
        }
    }
}

/**
 * The owner's tags design (build-sheet decision 21), ported exactly from the PC's frozen setting
 * (`tools/knowledge/source-pilot/guide_tags.py`, `Search.gated(**FINAL)`). On the phone it only orders pages inside
 * [GuideRevised]: the names-only hybrid ([GuideHybrid]) decides whether anything is listed (guide-challenge-2 and -4).
 *
 * The question's words (Snowball terms, as guide_v2.py) are matched to each page's names and hidden tags; a word on
 * more than a fifth of the pages counts nothing, a rarer one counts more (IDF). A page is listed only where meaning
 * agrees: with a word match if the question's best cosine with the page's names, tags or situations is at least [LOW],
 * or with none if it is at least [HIGH]; and never when a hidden "not covered" entry is closer than [MARGIN] allows.
 * The listed pages are ordered by reciprocal rank fusion ([FUSE]) of the word ranking and the meaning ranking; at most
 * [GuideFilter.LIMIT]. Nothing here answers a question: it only orders page names, and tags are never shown.
 *
 * The meaning part ([scores]) is kept apart from the ranking ([rank]) so the JVM test can rank with the PC's own
 * cosines. Comparisons with the floors are in float, as numpy compares float32 cosines with Python floats; word
 * scores are summed as Python 3.12's sum() does (Neumaier), so equal scores tie on both sides.
 */
class GuideTags(guides: Guides, private val vectors: GuideTagVectors) {
    init {
        vectors.mismatch(guides)?.let { throw IllegalArgumentException(it) }
    }

    val ids: List<String> get() = vectors.ids
    private val n = vectors.ids.size

    /** Each page's terms (Snowball) from its names and tags, in [ids] order (guide_tags.py `tag_terms`). */
    val pageTerms: List<Set<String>> = vectors.textsByPage(GuideTagVectors.NAME, GuideTagVectors.TAG).map { texts ->
        GuideFilter.termsOf(texts.joinToString(" "), GuideFilter.Stemmer.SNOWBALL).toSet()
    }

    /** How many pages hold each term. */
    private val df: Map<String, Int> = HashMap<String, Int>().also { m -> for (s in pageTerms) for (t in s) m[t] = (m[t] ?: 0) + 1 }

    /** [all]: each page's best cosine (names, tags, situations) in [ids] order; [decoy]: the best "not covered" one. */
    class Scores(val all: FloatArray, val decoy: Float)

    /**
     * [terms]: the question's terms in code-point order; [unknown]: those no page's names or tags hold; [tag]: the word
     * score of each page sharing a term with the question, by id; [score]: every page's word score; [pages]: the listed
     * page indices, best first.
     */
    class Ranking(val terms: List<String>, val unknown: List<String>, val tag: Map<String, Double>, val score: DoubleArray, val pages: List<Int>)

    /** The meaning part for the question vector [q] (unit length, from [GuideMeaning.queryVector]). */
    fun scores(q: FloatArray): Scores {
        require(q.size == vectors.dim) { "query vector has ${q.size} values, not ${vectors.dim}" }
        val qd = DoubleArray(q.size) { q[it].toDouble() }
        val all = FloatArray(n) { -1f }
        var decoy = -1f
        for (r in 0 until vectors.rows) {
            val s = vectors.dot(r, qd)
            val p = vectors.page[r]
            if (p < 0) { if (s > decoy) decoy = s } else if (s > all[p]) all[p] = s
        }
        return Scores(all, decoy)
    }

    /** The ranking for [question], given the meaning part ([all], [decoy]). */
    fun rank(question: String, all: FloatArray, decoy: Float): Ranking {
        require(all.size == n) { "${all.size} scores for $n pages" }
        val terms = GuideFilter.termsOf(question, GuideFilter.Stemmer.SNOWBALL).sortedWith(CODE_POINTS)
        val w = terms.associateWith { t ->
            val d = df[t] ?: 0
            if (d > 0 && d <= COMMON * n) ln((n + 1) / (d + 0.5)) else 0.0
        }
        val score = DoubleArray(n)
        val tag = LinkedHashMap<String, Double>()
        for (i in 0 until n) {
            val hit = terms.filter { it in pageTerms[i] }
            score[i] = pySum(hit.map { w.getValue(it) })
            if (hit.isNotEmpty()) tag[ids[i]] = score[i]
        }
        val low = LOW.toFloat()
        val high = HIGH.toFloat()
        val floor = (decoy.toDouble() + MARGIN).toFloat()
        val keep = (0 until n).filter { i -> ((score[i] > MIN_SCORE && all[i] >= low) || all[i] >= high) && all[i] >= floor }
        val byTag = keep.sortedWith(highestFirst({ score[it] }, { all[it].toDouble() }))
        val byMeaning = keep.sortedWith(highestFirst({ all[it].toDouble() }))
        val rTag = IntArray(n).also { m -> byTag.forEachIndexed { r, i -> m[i] = r } }
        val rMeaning = IntArray(n).also { m -> byMeaning.forEachIndexed { r, i -> m[i] = r } }
        val fused = DoubleArray(n) { i -> 1.0 / (FUSE + rTag[i]) + 1.0 / (FUSE + rMeaning[i]) }
        val order = keep.sortedWith(highestFirst({ fused[it] }))
        return Ranking(terms, terms.filter { (df[it] ?: 0) == 0 }, tag, score, order.take(GuideFilter.LIMIT))
    }

    /**
     * The pages of [r] (the ranking for [question]) as the screen shows them. A page listed with a word match names the
     * user's own matched words (never tag text) and opens at its first heading holding one; a page listed by meaning
     * alone names none.
     */
    fun result(question: String, r: Ranking): GuideFilter.Result {
        val typed = GuideFilter.said(question, GuideFilter.Stemmer.SNOWBALL)
        val inOrder = GuideFilter.termsOf(question, GuideFilter.Stemmer.SNOWBALL)
        val hits = r.pages.map { i ->
            if (r.score[i] > MIN_SCORE) {
                val words = inOrder.filter { it in pageTerms[i] }.map { typed[it] ?: it }
                GuideFilter.Hit(ids[i], words.map { GuideFilter.stem(it) }.distinct(), words)
            } else {
                GuideFilter.Hit(ids[i], emptyList(), emptyList())
            }
        }
        val unknown = inOrder.filter { it in r.unknown }
        return GuideFilter.Result(inOrder, hits, unknown, unknown.map { typed[it] ?: it }, meaning = true)
    }

    /** The pages for [question], given its question vector [q] (from [GuideMeaning.queryVector]). */
    fun filter(question: String, q: FloatArray): GuideFilter.Result {
        val s = scores(q)
        return result(question, rank(question, s.all, s.decoy))
    }

    companion object {
        /** guide_tags.FINAL, tuned on the Gemini dev set 12-09 and frozen (build-sheet decision 21). */
        const val LOW = 0.63
        const val HIGH = 0.72
        const val COMMON = 0.2
        const val MIN_SCORE = 0.0
        const val MARGIN = -0.02
        const val FUSE = 5

        /**
         * Page indices by [keys], each highest first, then the earlier page; plain (IEEE) comparisons, as Python compares
         * floats (-0.0 equals 0.0; there is no NaN here).
         */
        private fun highestFirst(vararg keys: (Int) -> Double) = Comparator<Int> { a, b ->
            for (key in keys) {
                val x = key(a)
                val y = key(b)
                if (x > y) return@Comparator -1
                if (x < y) return@Comparator 1
            }
            a.compareTo(b)
        }

        /** Python's string order: by code point. */
        private val CODE_POINTS = Comparator<String> { a, b ->
            var i = 0
            var j = 0
            while (i < a.length && j < b.length) {
                val x = a.codePointAt(i)
                val y = b.codePointAt(j)
                if (x != y) return@Comparator x.compareTo(y)
                i += Character.charCount(x)
                j += Character.charCount(y)
            }
            (a.length - i).compareTo(b.length - j)
        }

        /** Python 3.12's sum() of floats: Neumaier's compensated summation, in the order given. */
        fun pySum(xs: List<Double>): Double {
            var f = 0.0
            var c = 0.0
            for (x in xs) {
                val t = f + x
                c += if (abs(f) >= abs(x)) (f - t) + x else (x - t) + f
                f = t
            }
            if (c != 0.0 && c.isFinite()) f += c
            return f
        }
    }
}
