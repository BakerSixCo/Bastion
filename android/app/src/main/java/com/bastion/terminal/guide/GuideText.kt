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

    /** The hint while the meaning search is on ([GuideRevised]): pages are also ordered by hidden tags and meaning. */
    const val HINT_MEANING = "Finds pages by topic, heading and meaning. It does not answer questions."
    const val EMERGENCIES = "Emergencies"
    const val ALL_TOPICS = "All topics"
    const val RESULTS = "Pages with these words"
    /** The results heading when some typed words are in no guide: the pages hold only the others (guide-challenge-1). */
    const val RESULTS_PARTIAL = "Pages with only your other words"

    /**
     * The results heading of the meaning search ([GuideRevised]): every listed page is close in meaning, and some also
     * match the user's words (in their names, headings or hidden tags, which are never shown).
     */
    const val RESULTS_MEANING = "Pages matching your words or close in meaning"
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

    /** A page the meaning search listed for the user's own words (never the hidden tag text). */
    fun wordsMatched(page: GuidePage, words: List<String>): String = "${page.publisher} · matches your words: ${words.joinToString(", ")}"

    /** A page listed by meaning alone (no typed word matched). */
    fun meaningFound(page: GuidePage): String = "${page.publisher} · close in meaning to your words"

    /** Which search the screen is using, when it is not the full one; null when meaning search is on. */
    fun searchMode(state: GuideMeaning.State, refused: String?): String? = when {
        refused != null -> "Word search only: meaning search is off ($refused)."
        state is GuideMeaning.State.Missing -> "Word search only: the meaning model is not on this phone."
        state is GuideMeaning.State.Preparing -> "Preparing meaning search…"
        state is GuideMeaning.State.Failed -> "Word search only: the meaning model could not start (${state.reason})."
        else -> null
    }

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
