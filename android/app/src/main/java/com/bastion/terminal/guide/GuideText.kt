package com.bastion.terminal.guide

import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

/**
 * Every fixed line the Guides screen shows, from the approved prototype
 * (`tools/knowledge/source-pilot/guide_prototype.html`). None of it is guidance: the guidance is the publisher's text.
 */
object GuideText {
    const val HEADER = "Official first-aid and survival pages, word for word. Works offline."
    const val PLACEHOLDER = "Type a topic: snake, burn, bleeding…"
    const val HINT = "Finds topic names and page headings. It does not answer questions."
    const val EMERGENCIES = "Emergencies"
    const val ALL_TOPICS = "All topics"
    const val RESULTS = "Pages with these words"
    /** The results heading when some typed words are in no guide: the pages hold only the others (guide-challenge-1). */
    const val RESULTS_PARTIAL = "Pages with only your other words"
    const val NO_MATCH = "No matching guide. Individual questions are not covered."
    const val SHOW_ALL = "Show all topics"
    const val SEARCH_LIBRARY = "Search the library"
    const val LIBRARY_NOTE = "Your documents and references, and the water, angle, ballistics and sky tools."
    const val BADGE = "Official text, word for word"
    const val LOAD_FAILED = "Guides could not be loaded"
    const val LIBRARY_TITLE = "Search library"
    const val LIBRARY_LINE = "Reference passages, not checked guidance."
    /** Home and the EMERGENCY screen, while no step-by-step guide is approved (none ships yet). */
    const val HOME_LINE = "Opens the official first-aid pages, word for word."
    const val EMERGENCY_TILES = "Official first-aid pages, word for word"
    const val NO_FLOWS = "No step-by-step guides yet."
    const val ALL_GUIDES = "All first-aid and survival topics"

    private val DATE = DateTimeFormatter.ofPattern("d MMMM yyyy", Locale.ENGLISH)

    fun date(d: LocalDate): String = d.format(DATE)

    fun pageCount(n: Int): String = if (n == 1) "1 page" else "$n pages"

    fun wordsFound(page: GuidePage, words: List<String>): String = "${page.publisher} · words found: ${words.joinToString(", ")}"

    fun unknown(words: List<String>): String = "Words not in any guide: ${words.joinToString(", ")}"

    /** A page's date in a topic's list: the publisher's review date, else its edition; ISO dates written out. */
    fun listDate(page: GuidePage): String? {
        val raw = page.lastReviewed?.date ?: page.edition
        if (raw.isBlank()) return null
        return runCatching { date(LocalDate.parse(raw)) }.getOrDefault(raw)
    }

    fun listLine(page: GuidePage): String = page.publisher + (listDate(page)?.let { " · $it" } ?: "")

    /** The publisher's own review line, quoted as it is printed on the page. */
    fun reviewed(page: GuidePage): String? = page.lastReviewed?.text?.let { "On the page: “$it”" }

    fun checked(page: GuidePage): String = "Checked current ${date(page.retrieved)}"

    /** After [GuidePage.recheckBy] (the day itself is still within it), like source cards' banner. */
    fun stale(page: GuidePage, today: LocalDate): String? =
        if (today.isAfter(page.recheckBy)) "Not checked as current since ${date(page.retrieved)}" else null

    fun source(page: GuidePage): String = "Source: ${page.url}"

    fun footer(page: GuidePage): String =
        "Reproduced word for word from ${page.publisher} (${page.url}). BASTION is not affiliated with or endorsed by " +
            "${page.publisher} or the U.S. Government. The original is free at the source."

    fun refused(n: Int): String = if (n == 1) "1 guide entry could not be read and is not shown." else
        "$n guide entries could not be read and are not shown."

    /**
     * A table is drawn as a grid only when its cells (and caption) say exactly what its text says, the column bars
     * aside, and every row has the same number of cells. Otherwise its text is shown as it is.
     */
    fun cellsMatch(row: GuideRow): Boolean {
        val cells = row.cells ?: return false
        if (cells.isEmpty() || cells.first().isEmpty() || cells.any { it.size != cells.first().size }) return false
        val fromCells = listOfNotNull(row.caption) + cells.flatten()
        return words(fromCells.joinToString("\n")) == words(row.text)
    }

    private fun words(s: String): List<String> =
        s.split(' ', '\t', '\n', '\r', ' ').filter { it.isNotEmpty() && it != "|" }
}
