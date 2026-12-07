package com.bastion.terminal.ui

import android.graphics.Bitmap
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.core.graphics.createBitmap
import com.bastion.terminal.data.CopyCheck
import com.bastion.terminal.data.HashCache
import com.bastion.terminal.data.OriginalPdf
import com.bastion.terminal.data.PageBitmapPool
import com.bastion.terminal.data.PageGeometry
import com.bastion.terminal.data.PageHashes
import com.bastion.terminal.data.PageHighlights
import com.bastion.terminal.data.PageImage
import com.bastion.terminal.data.PageTarget
import com.bastion.terminal.data.PdfFacts
import com.bastion.terminal.data.StoredHashCache
import com.bastion.terminal.data.ViewImage
import kotlin.math.abs
import kotlin.math.roundToInt
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.withContext

/** Exact wording of the design (library method, design 5) when the file is not the indexed one. */
internal const val COPY_DIFFERS = "This copy differs from the indexed one; highlight off"

/**
 * The page being shown and what is known about it. [verified] was worked out against the copy check [copy] (the
 * file has not changed since); a data class, so an unchanged page does not redraw.
 */
private data class Shown(
    val image: PageImage, val geometry: PageGeometry?, val printed: String?, val copy: CopyCheck?, val verified: Boolean,
)

/** A zoom/pan the user set, valid only for this page and viewport size. */
private data class Placed(val page: Int, val viewport: IntSize, val layout: PageLayout)

/**
 * An original PDF page (library method, design 5), drawn by Android's own renderer, with the passage's boxes
 * highlighted **only if** the file's SHA-256 matches the indexed one. The page opens at once; the copy check runs off
 * the main thread with progress and can be stopped, and only the highlight waits for it. Memory stays bounded: the
 * page and its two neighbours at screen size, plus two screen-sized bitmaps of the zoomed view.
 * [hashCache]: where digests are remembered (tests pass their own; the app keeps them across restarts).
 */
@Composable
internal fun OriginalPdfScreen(target: PageTarget, title: String?, onClose: () -> Unit, hashCache: HashCache? = null) {
    BackHandler(onBack = onClose)
    val context = LocalContext.current
    val hashes = remember(hashCache) { hashCache ?: StoredHashCache.get(context) }

    var stopped by remember(target) { mutableStateOf(false) }
    var progress by remember(target) { mutableFloatStateOf(0f) }
    var check by remember(target) { mutableStateOf<CopyCheck?>(null) }
    if (!stopped && check == null) {
        LaunchedEffect(target) {
            check = withContext(Dispatchers.IO) {
                PageHashes.check(target.path, target.sha256, hashes) { progress = it }
            }
        }
    }

    var viewport by remember { mutableStateOf(IntSize.Zero) }
    var page by remember(target) { mutableIntStateOf(target.page.coerceAtLeast(1)) }
    var pageCount by remember(target) { mutableIntStateOf(0) }
    var failed by remember(target) { mutableStateOf(false) }
    var shown by remember(target) { mutableStateOf<Shown?>(null) }
    var zoomed by remember(target) { mutableStateOf<ViewImage?>(null) }
    var placed by remember(target) { mutableStateOf<Placed?>(null) }

    fun layoutOf(image: PageImage, size: IntSize): PageLayout =
        placed?.takeIf { it.page == image.page && it.viewport == size }?.layout
            ?: PageLayout.fit(size.width.toFloat(), size.height.toFloat(), image.widthPts, image.heightPts)

    // All renderer work runs here, one step at a time (PdfRenderer has one open page and is not thread-safe).
    LaunchedEffect(target) {
        withContext(Dispatchers.IO) {
            val pdf = try {
                OriginalPdf.open(target.path)
            } catch (e: CancellationException) {
                throw e
            } catch (_: Exception) {
                failed = true
                return@withContext
            }
            var facts: PdfFacts? = null
            val pool = PageBitmapPool()
            val pages = HashMap<Int, PageImage>()
            var pagesFor = IntSize.Zero
            val viewBitmaps = arrayOfNulls<Bitmap>(2)
            var nextView = 0
            try {
                pageCount = pdf.pageCount
                if (pdf.pageCount < 1) {
                    failed = true
                    return@withContext
                }
                page = page.coerceIn(1, pdf.pageCount)
                snapshotFlow { Triple(page, viewport, check) to placed }.collectLatest { (key, _) ->
                    val (n, size, copy) = key
                    if (size.width <= 0 || size.height <= 0) return@collectLatest
                    if (size != pagesFor) {
                        pages.values.forEach { pool.give(it.bitmap) }
                        pages.clear()
                        pagesFor = size
                    }
                    fun pageAt(at: Int) = pages.getOrPut(at) { pdf.render(at, size.width, size.height, pool) }
                    val image = pageAt(n)
                    val verified = PageHashes.stillMatches(target.path, copy)
                    fun show(known: PdfFacts?) {
                        shown = Shown(image, known?.geometry(n), target.printed[n] ?: known?.printedLabel(n), copy, verified)
                    }
                    show(facts)
                    for (old in pages.keys.filter { abs(it - n) > 1 }) pages.remove(old)?.let { pool.give(it.bitmap) }
                    if (facts == null) {
                        // Crop boxes, turns and printed labels: read after the first page is up, so it opens at once.
                        currentCoroutineContext().ensureActive()
                        show(PdfFacts.load(context, target.path).also { facts = it })
                    }
                    val layout = layoutOf(image, size)
                    if (layout.zoom > 1.05f) {
                        delay(120) // let a pinch or drag settle before drawing the sharp view
                        val into = viewBitmaps[nextView]?.takeIf { it.width == size.width && it.height == size.height }
                            ?: createBitmap(size.width, size.height)
                        viewBitmaps[nextView] = into
                        zoomed = pdf.renderView(n, layout.scale, layout.left, layout.top, into)
                        nextView = 1 - nextView
                    } else {
                        zoomed = null
                    }
                    for (near in listOf(n + 1, n - 1)) {
                        currentCoroutineContext().ensureActive()
                        if (near in 1..pdf.pageCount) pageAt(near)
                    }
                }
            } finally {
                pdf.close()
                facts?.close()
                pool.clear()
            }
        }
    }

    Column(Modifier.fillMaxSize().safeDrawingPadding()) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onClose, modifier = Modifier.heightIn(min = 48.dp)) { Text("← Back") }
            Column(Modifier.weight(1f)) {
                Text("Original page", style = MaterialTheme.typography.titleMedium)
                title?.let {
                    Text(it, style = MaterialTheme.typography.bodySmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
            }
        }
        val s = shown
        val highlights = s?.let { PageHighlights.on(it.image.page, target, it.geometry, it.verified) }.orEmpty()
        Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp)) {
            CopyStatus(target, check, stopped, progress, s, onStop = { stopped = true }, onPassage = { page = it })
        }
        Box(
            Modifier.weight(1f).fillMaxWidth().clipToBounds()
                .background(MaterialTheme.colorScheme.surfaceVariant)
                .onSizeChanged { viewport = it },
        ) {
            val base = s?.image
            val baseBitmap = remember(base?.bitmap) { base?.bitmap?.asImageBitmap() }
            val view = zoomed?.takeIf { base != null && it.page == base.page }
            val viewBitmap = remember(view?.bitmap, view) { view?.bitmap?.asImageBitmap() }
            val description = when {
                s == null -> "Original page loading"
                else -> "Page ${s.image.page} of $pageCount, " +
                    if (highlights.isEmpty()) "no highlight" else "${highlights.size} highlighted area(s)"
            }
            Canvas(
                Modifier.fillMaxSize()
                    .testTag("original-page")
                    .semantics { contentDescription = description }
                    .pointerInput(target) {
                        detectTransformGestures { centroid, pan, zoomChange, _ ->
                            val image = shown?.image ?: return@detectTransformGestures
                            val size = viewport
                            placed = Placed(image.page, size, layoutOf(image, size).transformed(
                                size.width.toFloat(), size.height.toFloat(), image.widthPts, image.heightPts,
                                centroid.x, centroid.y, zoomChange, pan.x, pan.y,
                            ))
                        }
                    }
                    .pointerInput(target) {
                        detectTapGestures(onDoubleTap = { at ->
                            val image = shown?.image ?: return@detectTapGestures
                            val size = viewport
                            placed = Placed(image.page, size, layoutOf(image, size).toggled(
                                size.width.toFloat(), size.height.toFloat(), image.widthPts, image.heightPts, at.x, at.y,
                            ))
                        })
                    },
            ) {
                if (base == null || baseBitmap == null) return@Canvas
                val layout = layoutOf(base, IntSize(size.width.roundToInt(), size.height.roundToInt()))
                val w = base.widthPts * layout.scale
                val h = base.heightPts * layout.scale
                drawImage(
                    baseBitmap, srcOffset = IntOffset.Zero, srcSize = IntSize(baseBitmap.width, baseBitmap.height),
                    dstOffset = IntOffset(layout.left.roundToInt(), layout.top.roundToInt()),
                    dstSize = IntSize(w.roundToInt(), h.roundToInt()), filterQuality = FilterQuality.Medium,
                )
                if (view != null && viewBitmap != null) {
                    // Drawn where the page is now, even if it moved since this view was rendered.
                    val k = layout.scale / view.scale
                    drawImage(
                        viewBitmap, srcOffset = IntOffset.Zero, srcSize = IntSize(viewBitmap.width, viewBitmap.height),
                        dstOffset = IntOffset((layout.left - view.left * k).roundToInt(), (layout.top - view.top * k).roundToInt()),
                        dstSize = IntSize((viewBitmap.width * k).roundToInt(), (viewBitmap.height * k).roundToInt()),
                        filterQuality = FilterQuality.Medium,
                    )
                }
                val stroke = Stroke(width = 2.dp.toPx())
                for (r in highlights) {
                    val topLeft = Offset(layout.left + r.left * w, layout.top + r.top * h)
                    val box = Size((r.right - r.left) * w, (r.bottom - r.top) * h)
                    drawRect(PassageFill, topLeft, box)
                    drawRect(PassageEdge, topLeft, box, style = stroke)
                }
            }
            when {
                failed -> Text(
                    "This PDF could not be opened on this phone (damaged, or locked with a password).",
                    Modifier.align(Alignment.Center).padding(24.dp), color = MaterialTheme.colorScheme.error,
                )
                s == null -> Text("Opening the page…", Modifier.align(Alignment.Center))
            }
        }
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            TextButton(
                onClick = { page -= 1 }, enabled = !failed && page > 1, modifier = Modifier.heightIn(min = 48.dp),
            ) { Text("Previous") }
            Text(
                s?.let { pageLabel(it.image.page, pageCount, it.printed) } ?: "",
                Modifier.weight(1f), style = MaterialTheme.typography.bodySmall,
            )
            TextButton(
                onClick = { page += 1 }, enabled = !failed && page < pageCount, modifier = Modifier.heightIn(min = 48.dp),
            ) { Text("Next") }
        }
    }
}

private val PassageFill = Color(0x59FFB300)
private val PassageEdge = Color(0xFFE65100)

/** "Page 12 of 340 · printed page 2-4" (the printed label only when it is known and differs). */
internal fun pageLabel(page: Int, count: Int, printed: String?): String =
    "Page $page of $count" + (printed?.takeIf { it.isNotBlank() && it != page.toString() }?.let { " · printed page $it" } ?: "")

/** What the copy check says about the highlight. Plain statements; nothing claims a highlight that is not drawn. */
@Composable
private fun CopyStatus(
    target: PageTarget, check: CopyCheck?, stopped: Boolean, progress: Float, shown: Shown?,
    onStop: () -> Unit, onPassage: (Int) -> Unit,
) {
    val error = MaterialTheme.colorScheme.error
    val small = MaterialTheme.typography.bodySmall
    when {
        check == null && !stopped -> {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    "Checking this copy against the indexed one… ${(progress * 100).roundToInt()}%",
                    Modifier.weight(1f), style = small,
                )
                TextButton(onClick = onStop, modifier = Modifier.heightIn(min = 48.dp)) { Text("Stop check") }
            }
            LinearProgressIndicator(progress = { progress }, modifier = Modifier.fillMaxWidth())
        }
        check == null -> Text("Copy not checked; highlight off", style = small)
        check is CopyCheck.Differs -> Text(COPY_DIFFERS, style = small, color = error)
        check is CopyCheck.Unreadable -> Text("This copy could not be checked; highlight off", style = small, color = error)
        shown == null || shown.copy != check -> Unit // the page is catching up with the check
        !shown.verified -> Text("This copy changed after it was checked; highlight off", style = small, color = error)
        else -> {
            val page = shown.image.page
            val here = target.boxes.any { it.page == page }
            val passagePage = target.boxes.minOfOrNull { it.page }
            when {
                here && shown.geometry == null ->
                    Text("Highlight off: this PDF's page layout could not be read", style = small, color = error)
                here -> PageHighlights.continuesOn(page, target)?.let {
                    Text("The passage continues on page $it.", style = small)
                }
                passagePage != null -> TextButton(onClick = { onPassage(passagePage) }, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text("Go to the passage (page $passagePage)")
                }
            }
        }
    }
}
