package com.bastion.terminal.guide

import org.tartarus.snowball.ext.englishStemmer
import java.math.BigInteger

/**
 * The Guides screen's topic filter (owner 12-07 "Proceed", after the make-it-work trinity and guide-test-1): the
 * phone's port of `tools/knowledge/source-pilot/guide_test.py` variant "common" with `matcher.py`'s tokens, stem,
 * terms_of and words_of. "common" (12-08, `docs/chatgpt-tasks/guide-tuned-1-report.md`) is Elasticsearch's
 * common-terms rule over "any word". A word on at least a fifth of the pages ("first", "aid", "how") is common.
 * A page is listed only if it holds a rare query word, and a word no page holds counts as rare: "signs of malaria"
 * lists nothing. A query of common words only needs all of them. On the tuning set it keeps lay recall and the
 * covered subject's page, and lists nothing for 13 of 27 uncovered topics instead of 8. A page is found only by the words of its title, its topic names and the publisher's headings,
 * never by its text; nothing here answers a question, and no model is used. [GuideFilterTest] checks every case of the
 * PC filter's golden output (`guides-filter-golden.json`).
 *
 * No regular expressions: tokens are runs of Unicode letters and numbers, found by code point, so Android's ICU and
 * the JVM cannot disagree (CLAUDE.md, `RegexLiteralPortabilityTest`).
 */
class GuideFilter(docs: List<Doc>, private val limit: Int = LIMIT, private val stemmer: Stemmer = Stemmer.LIGHT) {
    /**
     * LIGHT: matcher.py's light stemmer, the phone's plain filter. SNOWBALL: the Snowball English stemmer, the word part
     * of the meaning hybrid (guide_v2.py, frozen in guide-challenge-1; `docs/chatgpt-tasks/guide-challenge-1-report.md`:
     * on its own it did not beat LIGHT on the sealed set, so the plain filter keeps LIGHT).
     */
    enum class Stemmer { LIGHT, SNOWBALL }

    /** A page as the filter sees it: its id and the stemmed words of its title, topic names and headings. */
    class Doc(val id: String, val words: Set<String>)

    /** A listed page: the query's terms (stems) it holds, and the user's own words for them. */
    data class Hit(val id: String, val terms: List<String>, val words: List<String>)

    /**
     * [terms] are the query's content terms; [unknown] the ones no page holds, [unknownWords] as the user typed them.
     * [meaning]: listed by the meaning search ([GuideRevised]), where pages are ordered by meaning and words may match
     * hidden tags, not only names.
     */
    data class Result(
        val terms: List<String>,
        val hits: List<Hit>,
        val unknown: List<String>,
        val unknownWords: List<String>,
        val meaning: Boolean = false,
    )

    private val docs = docs.toList()

    /** How many pages hold each word. */
    private val df: Map<String, Int> = HashMap<String, Int>().also { m -> for (d in this.docs) for (w in d.words) m[w] = (m[w] ?: 0) + 1 }

    /**
     * IDF = ln(1 + (n − df + 0.5) / (df + 0.5)), as guide_test.py, which is ln((2n + 2) / (2·df + 1)). So a page's
     * summed IDF is the log of the fraction (2n + 2)^k / Π(2·df + 1) over its k matched terms, and pages are compared
     * as those fractions, exactly: equal sums are ties broken by page order, never by a last-digit rounding difference
     * between Python's and Android's logarithms (two golden cases differed that way with doubles).
     */
    private val base = BigInteger.valueOf(2L * this.docs.size + 2)

    /**
     * Pages holding one of the query's rare terms (all its terms, when every term is common), by summed IDF (highest
     * first), then page order; at most [limit].
     */
    fun filter(query: String): Result {
        val terms = termsOf(query, stemmer)
        val typed = said(query, stemmer)
        val unknown = terms.filter { it !in df }
        // Common: held by at least a fifth of the pages, tested in integers as guide_test.py does (5·df ≥ n).
        val rare = terms.filter { 5L * (df[it] ?: 0) < docs.size }.toSet()
        val scored = docs.mapIndexedNotNull { order, d ->
            val hit = terms.filter { it in d.words }
            val listed = hit.isNotEmpty() && (if (rare.isNotEmpty()) hit.any { it in rare } else hit.size == terms.size)
            if (!listed) null else Scored(
                order, d.id, hit,
                num = base.pow(hit.size),
                den = hit.fold(BigInteger.ONE) { p, t -> p * BigInteger.valueOf(2L * df.getValue(t) + 1) },
            )
        }.sortedWith { a, b -> (b.num * a.den).compareTo(a.num * b.den).takeIf { it != 0 } ?: (a.order - b.order) }
        val hits = scored.take(limit).map { s -> Hit(s.id, s.hit, s.hit.map { typed[it] ?: it }) }
        return Result(terms, hits, unknown, unknown.map { typed[it] ?: it })
    }

    /** A listed page's summed IDF as exp(sum) = [num] / [den]. */
    private class Scored(val order: Int, val id: String, val hit: List<String>, val num: BigInteger, val den: BigInteger)

    companion object {
        const val LIMIT = 5

        /**
         * Function words (matcher.py FUNCTION_WORDS): articles, pronouns, auxiliaries, prepositions, conjunctions,
         * question words and contraction pieces. A query's terms never include them.
         */
        val FUNCTION_WORDS: Set<String> = """
            a an the and or but nor of to in on at for with by from as into onto about after before over under than then so if
            is are was were be been being am do does did done doing have has had having it its this that these those there here
            i me my mine myself we us our you your yours he him his she her they them their what when where who whom whose why
            which how can could should would will shall may might must not no also just very etc please tell
            don doesn didn isn aren wasn weren won wouldn shouldn couldn haven hasn hadn cannot ca ll ve re
        """.trim().split(' ', '\n', '\t', '\r').filter { it.isNotEmpty() }.toSet()

        /** Case folded, typographic apostrophes as ', a possessive 's dropped; then runs of letters and numbers. */
        fun tokens(text: String): List<String> {
            val folded = dropPossessive(fold(text))
            val out = ArrayList<String>()
            val word = StringBuilder()
            var i = 0
            while (i < folded.length) {
                val cp = folded.codePointAt(i)
                if (isLetterOrNumber(cp)) word.appendCodePoint(cp) else if (word.isNotEmpty()) { out += word.toString(); word.setLength(0) }
                i += Character.charCount(cp)
            }
            if (word.isNotEmpty()) out += word.toString()
            return out
        }

        /** Distinct content terms of a text, in order (matcher.terms_of). */
        fun termsOf(text: String, stemmer: Stemmer = Stemmer.LIGHT): List<String> {
            val out = ArrayList<String>()
            for (w in tokens(text)) {
                if (length(w) < 2 || w in FUNCTION_WORDS) continue
                val t = stem(w, stemmer)
                if (t !in out) out += t
            }
            return out
        }

        /** The user's word for each term of [query] (the last one typed, as the prototype shows it). */
        fun said(query: String, stemmer: Stemmer = Stemmer.LIGHT): Map<String, String> {
            val out = HashMap<String, String>()
            for (w in tokens(query)) if (length(w) >= 2 && w !in FUNCTION_WORDS) out[stem(w, stemmer)] = w
            return out
        }

        /** Every word of a text as a term, function words too (matcher.words_of). */
        fun wordsOf(text: String, stemmer: Stemmer = Stemmer.LIGHT): List<String> = tokens(text).map { stem(it, stemmer) }

        fun stem(word: String, stemmer: Stemmer): String = if (stemmer == Stemmer.LIGHT) stem(word) else snowball(word)

        /**
         * The Snowball English (Porter2) stemmer: the official Snowball 3.0.1 Java code, vendored unchanged
         * (`org/tartarus/snowball/README.md`), as the PC's guide_v2.py (Python snowballstemmer 3.0.1, the same Snowball
         * source). One stemmer object, used under its lock: it keeps state between calls.
         */
        fun snowball(word: String): String = synchronized(SNOWBALL) {
            SNOWBALL.setCurrent(word)
            SNOWBALL.stem()
            SNOWBALL.getCurrent()
        }

        private val SNOWBALL = englishStemmer()

        /** Light stemming, alike for query and page: plural, -ing, -ed, a final e, a doubled consonant (matcher.stem). */
        fun stem(word: String): String {
            val n = word.length
            fun cut(k: Int) = if (n - k >= 3) word.dropLast(k) else word
            var suffix = true
            var out = when {
                word.endsWith("ies") && n > 4 -> if (n - 3 >= 3) cut(3) + "y" else word
                word.endsWith("sses") -> cut(2)
                word.endsWith("xes") || word.endsWith("ches") || word.endsWith("shes") -> cut(2)
                word.endsWith("ing") && n > 5 -> cut(3)
                word.endsWith("ed") && n > 4 && !word.endsWith("eed") -> cut(2)
                word.endsWith("s") && !word.endsWith("ss") && !word.endsWith("us") && !word.endsWith("is") && n > 3 -> cut(1)
                else -> { suffix = false; word }
            }
            if (suffix && out != word && doubled(out)) out = out.dropLast(1)
            if (out.endsWith("e") && out.length >= 4) out = out.dropLast(1)
            return out
        }

        /** Python's casefold for this purpose: lower case, with ß as ss. */
        private fun fold(text: String): String =
            text.replace('’', '\'').replace('‘', '\'').lowercase().replace("ß", "ss")

        /** matcher.py's `'s\b`: an 's not followed by a word character (letter, number or underscore) is dropped. */
        private fun dropPossessive(s: String): String {
            val out = StringBuilder(s.length)
            var i = 0
            while (i < s.length) {
                if (s[i] == '\'' && i + 1 < s.length && s[i + 1] == 's' &&
                    (i + 2 == s.length || !isWordChar(s.codePointAt(i + 2)))
                ) { i += 2; continue }
                out.append(s[i]); i++
            }
            return out.toString()
        }

        /** Porter's doubled consonant, not l, s or z: b c d f g h j k m n p q r t v w x y. */
        private fun doubled(s: String): Boolean {
            if (s.length < 2) return false
            val c = s[s.length - 1]
            return c == s[s.length - 2] && c in "bcdfghjkmnpqrtvwxy"
        }

        private fun isWordChar(cp: Int) = cp == '_'.code || isLetterOrNumber(cp)

        /** Python's `[^\W_]`: Unicode letters and numbers (decimal digits, letter numbers, other numbers). */
        private fun isLetterOrNumber(cp: Int): Boolean = Character.isLetter(cp) || when (Character.getType(cp)) {
            Character.DECIMAL_DIGIT_NUMBER.toInt(), Character.LETTER_NUMBER.toInt(), Character.OTHER_NUMBER.toInt() -> true
            else -> false
        }

        /** Length in code points, as Python counts it. */
        private fun length(w: String) = w.codePointCount(0, w.length)
    }
}
