package com.bastion.terminal.ai

import android.content.Context
import com.bastion.terminal.BuildConfig
import com.bastion.terminal.data.PageBox
import com.bastion.terminal.data.PageTarget
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

/**
 * A source card (`docs/source-cards-design.md`): one whole section of a publication, word for word, with its source,
 * edition, audience and pages. BASTION writes none of its text; the only words added on the PC are the question
 * wordings in [asks], which only place the card in the candidate list and are never shown as content.
 *
 * Fields follow `source-cards-1`'s output. [publisher], [document], [subjects], [audienceStated] and the three
 * currency dates come from the source register, joined in by the builder.
 */
internal data class SourceCard(
    val id: String,
    /** The file, relative to BASTION's media folder: the pack's phone path (`docs/…`) for a PDF, or an HTML snapshot. */
    val doc: String,
    val sha256: String,
    val publisher: String,
    val document: String,
    val edition: String,
    /** The register's audience: `lay`, `trained`, `official` or `clinician`. */
    val audience: String,
    /** The publisher's own word for its readers ("soldiers"), when the register records one. */
    val audienceStated: String? = null,
    /** The register's subject areas for the document; what makes a card medical ([SourceCardRules.MEDICAL]). */
    val subjects: List<String>,
    val rights: Rights,
    /** When we confirmed the publisher still serves this edition. */
    val retrieved: LocalDate,
    /** The "last reviewed" date the publisher prints, if it prints one. */
    val lastReviewed: LocalDate?,
    /** [retrieved] plus at most 12 months; after it the card says it has not been checked as current. */
    val recheckBy: LocalDate,
    /** Publisher headings from broadest to nearest; the last one is the card's title. */
    val path: List<String>,
    val pages: List<Int> = emptyList(),
    /** Printed page labels, parallel to [pages]; null where absent. */
    val printed: List<String?> = emptyList(),
    val boxes: List<PageBox> = emptyList(),
    val words: Int = 0,
    /** Warnings, cautions, limits and footnotes stated above this section, verbatim, each with its own path. */
    val inherited: List<SourceRow> = emptyList(),
    val rows: List<SourceRow>,
    /** Currency label from the library method: only `current` and `only-source` make cards. */
    val label: String,
    val seeAlso: List<String> = emptyList(),
    val asks: List<String> = emptyList(),
    /** Read from the debug test folder: a fixture, never a real source. */
    val test: Boolean = false,
) {
    data class Rights(val basis: String, val attribution: String)

    val title: String get() = path.last()
    val isPdf: Boolean get() = doc.lowercase(Locale.ROOT).endsWith(".pdf")
    val isHtml: Boolean get() = doc.lowercase(Locale.ROOT).let { it.endsWith(".html") || it.endsWith(".htm") }

    /** The card as the existing router sees it: title and question wordings only, no content. */
    internal val routing: Card
        get() = Card(id, kind = "source", title = title, asks = asks, answer = emptyList(), warnings = emptyList(), quotes = emptyList())

    /** The original page with the section's boxes, for the page view (`page-view-1`). */
    internal fun pageTarget(file: File): PageTarget? {
        if (!isPdf || pages.isEmpty()) return null
        val labels = pages.zip(printed).mapNotNull { (p, l) -> l?.let { p to it } }.toMap()
        return PageTarget(file, sha256, pages.first(), boxes, labels)
    }
}

/**
 * One row of a unit, verbatim. Tables keep their [cells] (rows of exact strings); [path] is set on inherited rows,
 * which come from a parent heading.
 */
internal data class SourceRow(
    val text: String,
    val kind: String? = null,
    val cells: List<List<String>>? = null,
    val path: List<String> = emptyList(),
)

/** Unreleased: debug builds only, like the other unreleased paths ([AiAnswerPolicy]). No real source card ships yet. */
internal object SourceCardPolicy {
    val enabled: Boolean get() = BuildConfig.DEBUG
}

/** The phone's own re-check of a card, fail-closed: a card with any problem is refused and never listed. */
internal object SourceCardRules {
    /** Medical subject areas: the same set as `tools/library/overlap.py` (`SourceCardsTest` keeps them equal). */
    val MEDICAL = setOf(
        "first-aid", "trauma-care", "burns", "wound-care", "eye-injury", "cold-injury", "heat-illness",
        "altitude-illness", "envenomation", "drowning", "infection", "medicines", "obstetrics",
        "cbrn-medical", "triage", "caregiving",
    )

    val AUDIENCES = setOf("lay", "trained", "official", "clinician")
    val LABELS = setOf("current", "only-source")
    private val HEX = Regex("[0-9a-f]{64}")

    /** Medical when any subject is medical, or when the subjects are unknown (cannot be shown not to be). */
    fun isMedical(card: SourceCard): Boolean = card.subjects.isEmpty() || card.subjects.any { it in MEDICAL }

    fun problems(card: SourceCard): List<String> = buildList {
        if (card.id.isBlank()) add("no id")
        if (!safeRelative(card.doc)) add("doc is not a plain path inside BASTION's folder")
        if (!card.isPdf && !card.isHtml) add("doc is neither a PDF nor an HTML snapshot")
        if (!HEX.matches(card.sha256)) add("sha256 is not 64 lowercase hex digits")
        if (card.publisher.isBlank() || card.document.isBlank() || card.edition.isBlank()) add("publisher, document or edition missing")
        if (card.audience !in AUDIENCES) add("unknown audience '${card.audience}'")
        if (card.audience == "clinician") add("clinician audience")
        if (isMedical(card) && card.audience != "lay") add("medical, but not a lay-audience source")
        if (card.rights.basis.isBlank()) add("no redistribution rights recorded")
        if (card.label !in LABELS) add("label '${card.label}' is not current")
        if (card.path.isEmpty() || card.path.any { it.isBlank() }) add("no heading path")
        if (card.rows.isEmpty() || card.rows.any { it.text.isBlank() }) add("no rows, or an empty row")
        if (card.inherited.any { it.text.isBlank() || it.path.isEmpty() }) add("inherited row without text or path")
        if (card.recheckBy.isBefore(card.retrieved) || card.recheckBy.isAfter(card.retrieved.plusMonths(12))) {
            add("recheckBy is not within 12 months after retrieved")
        }
        if (card.lastReviewed?.isAfter(card.retrieved) == true) add("lastReviewed is after retrieved")
        if (card.isPdf) {
            if (card.pages.isEmpty() || card.pages.any { it < 1 } || card.pages != card.pages.distinct().sorted()) add("pages missing or not sorted")
            if (card.printed.size != card.pages.size) add("printed is not parallel to pages")
            if (card.boxes.any { it.page !in card.pages }) add("a box is on a page the card does not list")
        }
    }

    /** A relative path with no parent steps, drive letters or backslashes. */
    fun safeRelative(doc: String): Boolean =
        doc.isNotBlank() && !doc.startsWith("/") && '\\' !in doc && ':' !in doc &&
            doc.split('/').none { it.isEmpty() || it == "." || it == ".." }
}

/** Reads cards: one card object per file, or a bundle `{"cards": [...]}`. Throws on anything malformed. */
internal object SourceCardParser {
    fun parseFile(json: String, test: Boolean): List<SourceCard> {
        val o = JSONObject(json)
        val bundle = o.optJSONArray("cards") ?: return listOf(parse(o, test))
        return (0 until bundle.length()).map { parse(bundle.getJSONObject(it), test) }
    }

    fun parse(o: JSONObject, test: Boolean): SourceCard {
        val rights = o.getJSONObject("rights")
        return SourceCard(
            id = o.getString("id"),
            doc = o.getString("doc"),
            sha256 = o.getString("sha256"),
            publisher = o.getString("publisher"),
            document = o.getString("document"),
            edition = o.getString("edition"),
            audience = o.getString("audience"),
            audienceStated = o.optNullableString("audienceStated"),
            subjects = o.optJSONArray("subjects").strings(),
            rights = SourceCard.Rights(rights.optString("basis"), rights.optString("attribution")),
            retrieved = LocalDate.parse(o.getString("retrieved")),
            lastReviewed = o.optNullableString("lastReviewed")?.let(LocalDate::parse),
            recheckBy = LocalDate.parse(o.getString("recheckBy")),
            path = o.getJSONArray("path").strings(),
            pages = o.optJSONArray("pages")?.let { a -> (0 until a.length()).map { a.getInt(it) } }.orEmpty(),
            printed = o.optJSONArray("printed")?.let { a -> (0 until a.length()).map { if (a.isNull(it)) null else a.getString(it) } }.orEmpty(),
            boxes = o.optJSONArray("boxes")?.let { a ->
                (0 until a.length()).map { i ->
                    val b = a.getJSONArray(i)
                    PageBox.of((0 until b.length()).map { b.getDouble(it) }) ?: error("box $i is malformed")
                }
            }.orEmpty(),
            words = o.optInt("words", 0),
            inherited = o.optJSONArray("inherited").rows(),
            rows = o.getJSONArray("rows").rows(),
            label = o.getString("label"),
            seeAlso = o.optJSONArray("see_also").strings(),
            asks = o.optJSONArray("asks").strings(),
            test = test,
        )
    }

    private fun JSONObject.optNullableString(key: String): String? = if (!has(key) || isNull(key)) null else getString(key)

    private fun JSONArray?.strings(): List<String> = if (this == null) emptyList() else (0 until length()).map { getString(it) }

    private fun JSONArray?.rows(): List<SourceRow> = if (this == null) emptyList() else (0 until length()).map { i ->
        val r = getJSONObject(i)
        SourceRow(
            text = r.getString("text"),
            kind = r.optNullableString("kind"),
            cells = r.optJSONArray("cells")?.let { t -> (0 until t.length()).map { t.getJSONArray(it).strings() } },
            path = r.optJSONArray("path").strings(),
        )
    }
}

/**
 * The cards the phone may list. Debug builds only ([SourceCardPolicy]): the `.json` files in
 * `<externalMediaDirs[0]>/source-cards-test`, read fresh on each search and marked [SourceCard.test]. Release builds
 * read nothing. Every card is re-checked ([SourceCardRules]); refused ones are reported, never listed.
 */
internal object SourceCardStore {
    const val TEST_DIR = "source-cards-test"

    data class Loaded(val cards: List<SourceCard>, val refused: List<String>)

    fun load(context: Context): Loaded {
        if (!SourceCardPolicy.enabled) return Loaded(emptyList(), emptyList())
        val dir = context.externalMediaDirs.firstOrNull { it != null }?.let { File(it, TEST_DIR) }
            ?: return Loaded(emptyList(), emptyList())
        val files = dir.listFiles { f -> f.isFile && f.name.endsWith(".json") }?.sortedBy { it.name }
            ?: return Loaded(emptyList(), emptyList())
        val refused = mutableListOf<String>()
        val parsed = files.flatMap { f ->
            runCatching { SourceCardParser.parseFile(f.readText(), test = true).map { f.name to it } }
                .getOrElse { refused += "${f.name}: not a readable source card (${it.message})"; emptyList() }
        }
        val r = accept(parsed)
        return Loaded(r.cards, refused + r.refused)
    }

    /** Pure: keeps the cards that pass every rule (first of each id) and reports the rest. */
    fun accept(items: List<Pair<String, SourceCard>>): Loaded {
        val ok = mutableListOf<SourceCard>()
        val bad = mutableListOf<String>()
        val ids = HashSet<String>()
        for ((src, card) in items) {
            val p = SourceCardRules.problems(card).toMutableList()
            if (!ids.add(card.id)) p += "duplicate id"
            if (p.isEmpty()) ok += card else bad += "$src: ${card.id}: ${p.joinToString("; ")}"
        }
        return Loaded(ok, bad)
    }

    /** The card's file in BASTION's media folders (phone storage first, then SD card), or null. */
    fun locate(context: Context, doc: String): File? {
        if (!SourceCardRules.safeRelative(doc)) return null
        return context.externalMediaDirs.filterNotNull().map { File(it, doc) }.firstOrNull { it.isFile }
    }
}

/**
 * The candidate list for a question: the existing shortlist ([CardRouter.candidates]) and subject check
 * ([CardRouter.subjectMatches]) applied to each card's title and question wordings. Code only, no model, so it works
 * on every phone and with no network. At most [MAX_LIST] cards; lay-audience sources first.
 */
internal object SourceShortlist {
    const val MAX_LIST = 5

    fun find(question: String, cards: List<SourceCard>): List<SourceCard> {
        // Re-checked here too: a refused card is never listed, however it got in.
        val listable = cards.filter { SourceCardRules.problems(it).isEmpty() }.distinctBy { it.id }
        if (question.isBlank() || listable.isEmpty()) return emptyList()
        val byId = listable.associateBy { it.id }
        return CardRouter.candidates(question, listable.map { it.routing })
            .filter { CardRouter.subjectMatches(question, it, useListedQuestions = true) }
            .mapNotNull { byId[it.id] }
            .take(MAX_LIST)
            .sortedBy { if (it.audience == "lay") 0 else 1 }
    }
}

/**
 * What Ask shows for one question: the candidate list, and the card the user opened from it. A search never opens a
 * card, even when only one is listed ([opened] starts null); only [open], from the user's tap, does.
 */
internal data class SourceView(
    val question: String,
    val today: LocalDate,
    val entries: List<SourceCard>,
    val refused: List<String> = emptyList(),
    val opened: SourceCard? = null,
    /** Every listable card, so a card's "see also" can be opened. */
    private val known: Map<String, SourceCard> = emptyMap(),
) {
    val noMatch: Boolean get() = entries.isEmpty()

    /** The cards this opened card points to that are on the phone. */
    val seeAlso: List<SourceCard> get() = opened?.seeAlso.orEmpty().mapNotNull { known[it] }.filter { it.id != opened?.id }

    /** Opens a listed card, or one the open card points to; anything else is ignored. */
    fun open(id: String): SourceView {
        val card = entries.firstOrNull { it.id == id } ?: seeAlso.firstOrNull { it.id == id } ?: return this
        return copy(opened = card)
    }

    fun close(): SourceView = copy(opened = null)

    companion object {
        fun search(question: String, cards: List<SourceCard>, today: LocalDate, refused: List<String> = emptyList()): SourceView {
            val listable = cards.filter { SourceCardRules.problems(it).isEmpty() }
            return SourceView(question, today, SourceShortlist.find(question, listable), refused, null, listable.associateBy { it.id })
        }
    }
}

/** Every line the list and the card show about a source, exactly. */
internal object SourceText {
    const val NO_MATCH = "No matching source found"
    const val UNCHANGED = "The publisher's text, unchanged."
    const val TEST_BANNER = "TEST SOURCE CARD — NOT A REAL SOURCE"

    private val DATE = DateTimeFormatter.ofPattern("d MMMM yyyy", Locale.ENGLISH)

    fun date(d: LocalDate): String = d.format(DATE)

    fun audience(card: SourceCard): String = when (card.audience) {
        "lay" -> "For the public"
        "trained" -> "Written for " + (card.audienceStated ?: "trained responders")
        "official" -> "Written for " + (card.audienceStated ?: "officials")
        else -> "Written for " + (card.audienceStated ?: card.audience)
    }

    fun edition(card: SourceCard): String = "Edition ${card.edition}"

    fun checked(card: SourceCard): String = "Checked current ${date(card.retrieved)}"

    /** Only when the publisher prints a review date. */
    fun reviewed(card: SourceCard): String? = card.lastReviewed?.let { "Publisher last reviewed ${date(it)}" }

    /** After [SourceCard.recheckBy] (the day itself is still within it). */
    fun stale(card: SourceCard, today: LocalDate): String? =
        if (today.isAfter(card.recheckBy)) "Not checked as current since ${date(card.retrieved)}" else null

    /** "page 7", or "pages 12–13": printed labels when the pack has them, otherwise the file's own page numbers. */
    fun pages(card: SourceCard): String? {
        if (!card.isPdf || card.pages.isEmpty()) return null
        val first = card.printed.firstOrNull()
        val last = card.printed.lastOrNull()
        if (card.pages.size == 1) return "page ${first ?: card.pages.first()}"
        return if (first != null && last != null) "pages $first–$last" else "pages ${card.pages.first()}–${card.pages.last()}"
    }

    fun banner(card: SourceCard): String =
        "From ${card.publisher}, ${card.document}, ${card.edition}" + (pages(card)?.let { ", $it" } ?: "") + ". $UNCHANGED"

    /**
     * A table is drawn as a grid only when its cells say exactly what its text says (same words, same order; spacing
     * aside) and every row has the same number of cells. Otherwise the row's text is shown as it is.
     */
    fun cellsMatch(cells: List<List<String>>, text: String): Boolean {
        if (cells.isEmpty() || cells.first().isEmpty() || cells.any { it.size != cells.first().size }) return false
        return words(cells.joinToString("\n") { it.joinToString("\t") }) == words(text)
    }

    /** Words split on spaces, tabs, line breaks and no-break spaces. */
    fun words(s: String): List<String> = s.split(' ', '\t', '\n', '\r', Char(0xA0)).filter { it.isNotEmpty() }

    /** The heading path as one label: "Chapter 2 › 2-1 Warnings". */
    fun path(path: List<String>): String = path.joinToString(" › ")
}
