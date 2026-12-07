package com.bastion.terminal.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.bastion.terminal.ai.SourceCard
import com.bastion.terminal.ai.SourceRow
import com.bastion.terminal.ai.SourceText
import com.bastion.terminal.ai.SourceView
import com.bastion.terminal.data.CopyCheck
import com.bastion.terminal.data.HashCache
import com.bastion.terminal.data.PageHashes
import com.bastion.terminal.data.StoredHashCache
import com.bastion.terminal.kiwix.HtmlText
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.time.LocalDate

/**
 * Ask's list of source cards for a question (`docs/source-cards-design.md`, "On the phone: the user chooses"). It
 * never opens a card itself: each entry says whose text it is, for whom, which edition and how current, and the user
 * opens the one that fits. With no candidate it says so; the library search results follow it in Ask.
 */
@Composable
internal fun SourceChoices(view: SourceView, onOpen: (String) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (view.refused.isNotEmpty()) {
            Text(
                "${view.refused.size} test source card(s) refused: " + view.refused.joinToString("; "),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.error,
            )
        }
        if (view.noMatch) {
            Text(SourceText.NO_MATCH, style = MaterialTheme.typography.titleSmall)
            return@Column
        }
        Text(
            "Sources that may cover this. Open the one that fits your situation:",
            style = MaterialTheme.typography.labelLarge,
        )
        view.entries.forEach { card -> SourceEntry(card, view.today) { onOpen(card.id) } }
    }
}

@Composable
private fun SourceEntry(card: SourceCard, today: LocalDate, onClick: () -> Unit) {
    Card(Modifier.fillMaxWidth().heightIn(min = 48.dp).clickable(onClickLabel = "Open this source", onClick = onClick)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            if (card.test) TestBanner()
            Text(card.title, style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.primary)
            Text(card.publisher, style = MaterialTheme.typography.bodySmall)
            SourceFacts(card)
            SourceText.stale(card, today)?.let { StaleBanner(it) }
        }
    }
}

/** Audience, edition and the two dates: the same lines on the list entry and on the opened card. */
@Composable
private fun SourceFacts(card: SourceCard) {
    val small = MaterialTheme.typography.bodySmall
    val dim = MaterialTheme.colorScheme.onSurfaceVariant
    Text(SourceText.audience(card), style = small)
    Text(SourceText.edition(card), style = small, color = dim)
    Text(SourceText.checked(card), style = small, color = dim)
    SourceText.reviewed(card)?.let { Text(it, style = small, color = dim) }
}

@Composable
private fun StaleBanner(text: String) {
    Surface(color = MaterialTheme.colorScheme.errorContainer, shape = MaterialTheme.shapes.small) {
        Text(
            text,
            Modifier.fillMaxWidth().padding(8.dp),
            style = MaterialTheme.typography.labelLarge,
            color = MaterialTheme.colorScheme.onErrorContainer,
        )
    }
}

@Composable
private fun TestBanner() {
    Text(SourceText.TEST_BANNER, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.error)
}

private sealed interface Located {
    data object Looking : Located
    data class Found(val file: File) : Located
    data object Missing : Located
}

/**
 * An opened source card: the banner naming whose words they are, the inherited context in its own block under its
 * own heading path, then every row exactly as the publisher wrote it, lists and tables whole. "Open the page" shows
 * the original: the PDF page with the section highlighted on a verified copy, or the saved web page's text.
 * [locate] finds the card's file on the phone (off the main thread).
 */
@Composable
internal fun SourceCardScreen(
    card: SourceCard,
    today: LocalDate,
    seeAlso: List<SourceCard>,
    onOpen: (String) -> Unit,
    onClose: () -> Unit,
    locate: (String) -> File?,
    modifier: Modifier = Modifier,
    hashCache: HashCache? = null,
) {
    var original by rememberSaveable(card.id) { mutableStateOf(false) }
    val located by produceState<Located>(Located.Looking, card.doc) {
        value = withContext(Dispatchers.IO) { locate(card.doc) }?.let { Located.Found(it) } ?: Located.Missing
    }
    val file = (located as? Located.Found)?.file
    if (original && file != null) {
        val target = card.pageTarget(file)
        if (target != null) {
            OriginalPdfScreen(target, card.document, onClose = { original = false }, hashCache = hashCache)
            return
        }
        if (card.isHtml) {
            SavedPageScreen(file, card, onClose = { original = false }, hashCache = hashCache)
            return
        }
    }
    BackHandler(onBack = onClose)

    val small = MaterialTheme.typography.bodySmall
    val groups = remember(card) { inheritedGroups(card.inherited) }
    // Back stays in view however long the section is.
    Column(modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        TextButton(onClick = onClose, modifier = Modifier.heightIn(min = 48.dp)) { Text("← Back to the list") }
        LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            if (card.test) item { TestBanner() }
            SourceText.stale(card, today)?.let { line -> item { StaleBanner(line) } }
            item {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    if (card.path.size > 1) Text(
                        SourceText.path(card.path.dropLast(1)),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text(card.title, style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
                }
            }
            item {
                Surface(color = MaterialTheme.colorScheme.secondaryContainer, shape = MaterialTheme.shapes.small) {
                    Text(
                        SourceText.banner(card),
                        Modifier.fillMaxWidth().padding(10.dp),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSecondaryContainer,
                    )
                }
            }
            item {
                Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    SourceFacts(card)
                    if (card.rights.attribution.isNotBlank()) Text("Credit: ${card.rights.attribution}", style = small)
                }
            }
            item {
                when (located) {
                    Located.Looking -> Text("Looking for the source file…", style = small)
                    Located.Missing -> Text(
                        "The source file is not on this phone (${card.doc}), so the page cannot be shown.",
                        style = small,
                        color = MaterialTheme.colorScheme.error,
                    )
                    is Located.Found -> OutlinedButton(onClick = { original = true }) { Text("Open the page") }
                }
            }
            items(groups) { (path, rows) -> InheritedBlock(path, rows) }
            items(card.rows) { row -> SourceRowView(row) }
            if (seeAlso.isNotEmpty()) {
                item { Text("See also", style = MaterialTheme.typography.labelLarge) }
                items(seeAlso, key = { it.id }) { other ->
                    TextButton(onClick = { onOpen(other.id) }, modifier = Modifier.heightIn(min = 48.dp)) { Text(other.title) }
                }
            }
        }
    }
}

/** Consecutive inherited rows under the same heading path, kept in order. */
private fun inheritedGroups(rows: List<SourceRow>): List<Pair<List<String>, List<SourceRow>>> {
    val out = mutableListOf<Pair<List<String>, MutableList<SourceRow>>>()
    for (r in rows) {
        if (out.lastOrNull()?.first == r.path) out.last().second += r else out += r.path to mutableListOf(r)
    }
    return out
}

/** Context stated above the section (warnings, limits, footnotes), set apart and labelled with where it comes from. */
@Composable
private fun InheritedBlock(path: List<String>, rows: List<SourceRow>) {
    Surface(
        color = MaterialTheme.colorScheme.surfaceVariant,
        shape = MaterialTheme.shapes.small,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
    ) {
        Column(Modifier.fillMaxWidth().padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(
                SourceText.path(path),
                style = MaterialTheme.typography.labelMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.semantics { heading() },
            )
            rows.forEach { SourceRowView(it) }
        }
    }
}

@Composable
private fun SourceRowView(row: SourceRow) {
    val cells = row.cells?.takeIf { SourceText.cellsMatch(it, row.text) }
    if (cells == null) {
        Text(row.text, style = MaterialTheme.typography.bodyMedium)
        return
    }
    // A whole table, never cut: wider than the screen scrolls sideways.
    Column(Modifier.horizontalScroll(rememberScrollState())) {
        cells.forEach { line ->
            Row {
                line.forEach { cell ->
                    Surface(border = BorderStroke(0.5.dp, MaterialTheme.colorScheme.outlineVariant)) {
                        Text(cell, Modifier.width(140.dp).padding(6.dp), style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}

/** What a saved web page holds, read off the main thread. */
private sealed interface SavedPage {
    data object Reading : SavedPage
    data class Text(val blocks: List<String>) : SavedPage
    data object TooLarge : SavedPage
    data object Unreadable : SavedPage
}

/** Saved pages larger than this are not read into memory. */
private const val MAX_SAVED_PAGE_BYTES = 8L * 1024 * 1024

/**
 * The saved copy of a publisher's web page: its text with its headings, all of it (not only the card's section),
 * opened at the card's heading. The copy is checked against the digest the card was built from.
 */
@Composable
internal fun SavedPageScreen(file: File, card: SourceCard, onClose: () -> Unit, hashCache: HashCache? = null) {
    BackHandler(onBack = onClose)
    val context = LocalContext.current
    val hashes = remember(hashCache) { hashCache ?: StoredHashCache.get(context) }
    val page by produceState<SavedPage>(SavedPage.Reading, file) {
        value = withContext(Dispatchers.IO) {
            when {
                !file.isFile -> SavedPage.Unreadable
                file.length() > MAX_SAVED_PAGE_BYTES -> SavedPage.TooLarge
                else -> runCatching {
                    val text = HtmlText.extract(file.readText(Charsets.UTF_8), whole = true)
                    SavedPage.Text(text.split("\n\n").map { it.trim() }.filter { it.isNotEmpty() })
                }.getOrDefault(SavedPage.Unreadable)
            }
        }
    }
    val check by produceState<CopyCheck?>(null, file) {
        value = withContext(Dispatchers.IO) { PageHashes.check(file, card.sha256, hashes) }
    }
    val list = rememberLazyListState()
    LaunchedEffect(page) {
        val blocks = (page as? SavedPage.Text)?.blocks ?: return@LaunchedEffect
        val at = blocks.indexOfFirst { it.startsWith("#") && same(it.trimStart('#'), card.title) }
        if (at >= 0) list.scrollToItem(at)
    }
    val small = MaterialTheme.typography.bodySmall
    // Back and the copy check stay in view however far the page is scrolled.
    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row {
            TextButton(onClick = onClose, modifier = Modifier.heightIn(min = 48.dp)) { Text("← Back") }
            Column(Modifier.padding(top = 4.dp)) {
                Text("Saved page", style = MaterialTheme.typography.titleMedium)
                Text(card.document, style = small)
            }
        }
        when (check) {
            null -> Text("Checking this copy against the indexed one…", style = small)
            is CopyCheck.Matches -> Text("This copy is the one the card was made from.", style = small)
            CopyCheck.Differs -> Text("This copy differs from the indexed one.", style = small, color = MaterialTheme.colorScheme.error)
            CopyCheck.Unreadable -> Text("This copy could not be checked.", style = small, color = MaterialTheme.colorScheme.error)
        }
        when (val p = page) {
            SavedPage.Reading -> Text("Reading the saved page…", style = small)
            SavedPage.TooLarge -> Text("This saved page is too large to show here.", style = small, color = MaterialTheme.colorScheme.error)
            SavedPage.Unreadable -> Text("This saved page could not be read.", style = small, color = MaterialTheme.colorScheme.error)
            is SavedPage.Text -> LazyColumn(Modifier.weight(1f), state = list, verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(p.blocks) { block ->
                    if (block.startsWith("#")) {
                        Text(
                            block.trimStart('#').trim(),
                            style = if (block.startsWith("###")) MaterialTheme.typography.titleSmall else MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.semantics { heading() },
                        )
                    } else {
                        Text(block, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
        }
    }
}

/** Headings compared as words, case and spacing aside. */
private fun same(a: String, b: String): Boolean {
    return SourceText.words(a.lowercase()) == SourceText.words(b.lowercase())
}
