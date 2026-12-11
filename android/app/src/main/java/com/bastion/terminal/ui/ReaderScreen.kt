package com.bastion.terminal.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.awaitCancellation
import com.bastion.terminal.data.DocMeta
import com.bastion.terminal.data.LibraryStore
import com.bastion.terminal.data.PageTarget
import com.bastion.terminal.data.TextUtil
import com.bastion.terminal.kiwix.ZimArticle
import com.bastion.terminal.kiwix.ZimLibrary

private const val MAX_DISPLAY_CHARS = 400_000

@Composable
fun ReaderScreen(docId: Long, query: String, onClose: () -> Unit) {
    val ctx = LocalContext.current
    val store = remember { LibraryStore.get(ctx) }
    var meta by remember(docId) { mutableStateOf<DocMeta?>(null) }
    var text by remember(docId) { mutableStateOf<String?>(null) }
    SecureScreen(enabled = meta?.isNote != false)
    var original by remember(docId) { mutableStateOf<PageTarget?>(null) }
    var showOriginal by rememberSaveable(docId) { mutableStateOf(false) }
    var opened by remember(docId, showOriginal) { mutableStateOf<PageTarget?>(null) }
    var originalError by remember(docId) { mutableStateOf(false) }
    LaunchedEffect(docId) {
        meta = store.docMeta(docId)
        original = store.originalPage(docId)
        text = store.docText(docId)
    }
    LaunchedEffect(docId, showOriginal) {
        if (showOriginal) {
            try {
                store.withOriginalPage(docId) { target ->
                    opened = target
                    if (target != null) awaitCancellation()
                    originalError = true
                    showOriginal = false
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: Exception) {
                originalError = true
                showOriginal = false
            }
        }
    }
    val target = opened
    if (showOriginal && target != null) {
        OriginalPdfScreen(target, meta?.title, onClose = { showOriginal = false })
    } else {
        ReaderLayout(
            meta?.title, meta?.provenance, text, query, onClose,
            onOriginal = original?.let { { originalError = false; showOriginal = true } },
            originalStatus = when {
                showOriginal -> "Opening the original PDF…"
                originalError -> "The original PDF could not be opened."
                else -> null
            },
        )
    }
}

/** An article from one of the offline reference ZIMs in BASTION's reference folders. */
@Composable
fun ZimReaderScreen(zimFile: String, path: String, query: String, onClose: () -> Unit) {
    val ctx = LocalContext.current
    val zim = remember { ZimLibrary.get(ctx) }
    var article by remember { mutableStateOf<ZimArticle?>(null) }
    var missing by remember { mutableStateOf(false) }
    LaunchedEffect(zimFile, path) {
        article = zim.article(zimFile, path)
        missing = article == null
    }
    val provenance = zim.infoFor(zimFile)?.let {
        "Offline reference “${it.title}”" + (it.date?.let { d -> " ($d)" } ?: "") +
            " · ${it.fileName} · article $path"
    }
    ReaderLayout(
        title = article?.title,
        provenance = provenance,
        text = if (missing) "This article could not be read from the ZIM (file closed or moved)." else article?.text,
        query = query,
        onClose = onClose,
    )
}

@Composable
private fun ReaderLayout(
    title: String?, provenance: String?, text: String?, query: String, onClose: () -> Unit,
    onOriginal: (() -> Unit)? = null,
    originalStatus: String? = null,
) {
    Column(
        Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onClose) { Text("← Back") }
            Spacer(Modifier.width(8.dp))
            Text(
                title ?: "…",
                style = MaterialTheme.typography.titleMedium,
                maxLines = 1,
            )
        }
        provenance?.let {
            Text(
                it,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        // The PDF's own page (library method, design 5); the text below was extracted from it.
        onOriginal?.let { TextButton(onClick = it, modifier = Modifier.heightIn(min = 48.dp)) { Text("Show original page") } }
        originalStatus?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        Spacer(Modifier.height(8.dp))

        val body = text
        if (body == null) {
            Text("Loading…")
        } else {
            val truncated = body.length > MAX_DISPLAY_CHARS
            // Markdown-style "## Heading" lines render as bold titles, markers removed.
            val (display, headingRanges) = remember(body) {
                TextUtil.stripHeadings(if (truncated) body.take(MAX_DISPLAY_CHARS) else body)
            }
            val ranges = remember(display, query) { TextUtil.highlightRanges(display, query) }
            val highlight = HighlightColor   // follows the day/night scheme
            val annotated = remember(display, ranges, highlight) {
                buildAnnotatedString {
                    append(display)
                    for (h in headingRanges) {
                        addStyle(SpanStyle(fontWeight = FontWeight.Bold, fontSize = 18.sp), h.first, h.last + 1)
                    }
                    for (r in ranges) {
                        addStyle(
                            SpanStyle(color = highlight, fontWeight = FontWeight.Bold),
                            r.first,
                            r.last + 1,
                        )
                    }
                }
            }
            Column(Modifier.verticalScroll(rememberScrollState())) {
                if (truncated) {
                    Text(
                        "Large document: showing the first 400,000 characters.",
                        color = MaterialTheme.colorScheme.error,
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
                Text(annotated, style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}
