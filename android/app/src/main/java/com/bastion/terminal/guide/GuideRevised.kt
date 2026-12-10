package com.bastion.terminal.guide

/**
 * The Guides search with the meaning model on the phone: guide-challenge-4's primary "revised"
 * (`tools/knowledge/source-pilot/guide_tags.py`, `revised_candidate()` = `Search(keep=False).half().revised("tags")`;
 * `docs/chatgpt-tasks/guide-challenge-4-report.md`), ported exactly.
 *
 * The names-only hybrid ([GuideHybrid]) decides whether anything is listed and which words are named as in no guide:
 * when it lists nothing, nothing is listed. Otherwise the pages are the tag search's ranking ([GuideTags], the owner's
 * tags design), then the hybrid's own pages not already in it; first [GuideFilter.LIMIT]. Both parts use the same
 * question vector. Nothing here answers a question: it only orders page names, and tags are never shown.
 */
class GuideRevised(val hybrid: GuideHybrid, val tags: GuideTags) {
    init {
        require(hybrid.ids == tags.ids) { "the two vector files are for different pages" }
    }

    /** The pages for [question], given its question vector [q] (from [GuideMeaning.queryVector]). */
    fun filter(question: String, q: FloatArray): GuideFilter.Result {
        val s = tags.scores(q)
        return rank(question, hybrid.best(q), s.all, s.decoy)
    }

    /**
     * The pages for [question], given the hybrid's best score per page ([best]) and the tag search's meaning part
     * ([all], [decoy]); kept apart from [filter] so the JVM test can rank with the PC's own scores.
     */
    fun rank(question: String, best: DoubleArray, all: FloatArray, decoy: Float): GuideFilter.Result {
        val listing = hybrid.rank(question, best)
        if (listing.hits.isEmpty()) return listing.copy(meaning = true)
        val ordering = tags.result(question, tags.rank(question, all, decoy))
        val pages = order(listing.hits.map { it.id }, ordering.hits.map { it.id })
        val byTags = ordering.hits.associateBy { it.id }
        val byHybrid = listing.hits.associateBy { it.id }
        val hits = pages.map { byTags[it] ?: byHybrid.getValue(it) }
        return GuideFilter.Result(listing.terms, hits, listing.unknown, listing.unknownWords, meaning = true)
    }

    companion object {
        /** `revised("tags")`: nothing unless the hybrid lists; then the tag ranking, then the hybrid's other pages. */
        fun order(listed: List<String>, ranked: List<String>): List<String> =
            if (listed.isEmpty()) emptyList() else (ranked + listed.filter { it !in ranked }).take(GuideFilter.LIMIT)
    }
}
