package com.bastion.terminal.data

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.pdf.PdfRenderer
import android.os.ParcelFileDescriptor
import androidx.core.content.edit
import androidx.core.graphics.createBitmap
import com.tom_roush.pdfbox.android.PDFBoxResourceLoader
import com.tom_roush.pdfbox.io.MemoryUsageSetting
import com.tom_roush.pdfbox.pdmodel.PDDocument
import java.io.Closeable
import java.io.File
import kotlin.math.ceil
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.math.sqrt

/**
 * Digests remembered across opens and restarts, keyed by path, size and modified time (one entry per path), so a
 * 2,000-page PDF is hashed once. The memory layer sits in front of a small private preferences file, which the wipe
 * PIN erases like any other private data (not on `AppLock.KEEP_PREFS`).
 */
internal class StoredHashCache private constructor(context: Context) : HashCache {
    private val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    private val memory = MemoryHashCache()

    override fun get(key: FileFingerprint): String? = memory.get(key) ?: prefs.getString(key.path, null)
        ?.split(' ')
        ?.takeIf { it.size == 3 && it[0] == key.size.toString() && it[1] == key.modified.toString() && HEX.matches(it[2]) }
        ?.get(2)
        ?.also { memory.put(key, it) }

    override fun put(key: FileFingerprint, sha256: String) {
        memory.put(key, sha256)
        prefs.edit { putString(key.path, "${key.size} ${key.modified} $sha256") }
    }

    companion object {
        private const val PREFS = "page_hashes"
        private val HEX = Regex("[0-9a-f]{64}")

        @Volatile private var inst: StoredHashCache? = null

        fun get(context: Context): StoredHashCache = inst ?: synchronized(this) {
            inst ?: StoredHashCache(context.applicationContext).also { inst = it }
        }
    }
}

/** Spare page bitmaps of the sizes in use, so turning pages does not allocate a new one each time. */
internal class PageBitmapPool(private val maxSpare: Int = 2) {
    private val spare = ArrayDeque<Bitmap>()

    @Synchronized fun take(width: Int, height: Int): Bitmap {
        val index = spare.indexOfFirst { it.width == width && it.height == height }
        return if (index >= 0) spare.removeAt(index) else createBitmap(width, height)
    }

    /** Takes back a bitmap that is no longer shown. */
    @Synchronized fun give(bitmap: Bitmap) {
        if (spare.any { it === bitmap }) return
        spare.addLast(bitmap)
        while (spare.size > maxSpare) spare.removeFirst()
    }

    @Synchronized fun clear() = spare.clear()
}

/** One whole page as rendered: [widthPts] by [heightPts] is the page as shown (after its turn), in points. */
internal class PageImage(val page: Int, val widthPts: Float, val heightPts: Float, val bitmap: Bitmap)

/**
 * What a viewport-sized [bitmap] shows of [page] drawn at [scale] pixels per point with its top-left corner at
 * ([left], [top]): sharp text when zoomed in, without a bitmap the size of the zoomed page.
 */
internal class ViewImage(val page: Int, val scale: Float, val left: Float, val top: Float, val bitmap: Bitmap)

/**
 * Page facts Android's renderer does not give: each page's crop box and `/Rotate` (to place the pack's native-point
 * boxes) and the printed page labels. Read with PdfBox (already in the APK), which keeps at most 8 MB in memory and
 * the rest in a temp file. Empty when the PDF cannot be read this way: no highlight, no printed label.
 */
internal class PdfFacts private constructor(private val doc: PDDocument?) : Closeable {
    private val geometry = HashMap<Int, PageGeometry?>()
    private var labels: Array<String?>? = null
    private var labelsRead = false

    /** The 1-based [page]'s crop box and turn, or null when unknown. */
    @Synchronized fun geometry(page: Int): PageGeometry? = geometry.getOrPut(page) {
        runCatching {
            val p = doc!!.getPage(page - 1)
            val crop = p.cropBox // clipped to the media box, as pdfium does
            PageGeometry(crop.lowerLeftX, crop.lowerLeftY, crop.upperRightX, crop.upperRightY, p.rotation)
        }.getOrNull()
    }

    /** The label printed on the 1-based [page] ("iv", "2-13"), from the PDF's own page labels; null when it has none. */
    @Synchronized fun printedLabel(page: Int): String? {
        if (!labelsRead) {
            labelsRead = true
            labels = runCatching { doc?.documentCatalog?.pageLabels?.labelsByPageIndices }.getOrNull()
        }
        return labels?.getOrNull(page - 1)?.takeIf { it.isNotBlank() }
    }

    @Synchronized override fun close() {
        runCatching { doc?.close() }
    }

    companion object {
        fun load(context: Context, file: File): PdfFacts = PdfFacts(runCatching {
            PDFBoxResourceLoader.init(context.applicationContext)
            PDDocument.load(file, MemoryUsageSetting.setupMixed(8L * 1024 * 1024).setTempDir(context.cacheDir))
        }.getOrNull())
    }
}

/**
 * An original PDF drawn by Android's own renderer (`android.graphics.pdf.PdfRenderer`, pdfium; no new dependency).
 * PdfRenderer allows one open page at a time and is not thread-safe: every call is synchronized, and the viewer drives
 * it from one coroutine.
 */
internal class OriginalPdf private constructor(private val renderer: PdfRenderer) : Closeable {
    val pageCount: Int = renderer.pageCount
    private var closed = false
    private val white = Paint().apply { color = Color.WHITE }

    /**
     * The whole 1-based [page] at the scale that fits it in [fitWidth] by [fitHeight] pixels (screen density; lowered
     * if needed to stay within [MAX_PIXELS]), on white, into a bitmap from [pool].
     */
    @Synchronized fun render(page: Int, fitWidth: Int, fitHeight: Int, pool: PageBitmapPool): PageImage {
        check(!closed)
        return renderer.openPage(page - 1).use { p ->
            val scale = min(fitWidth.toFloat() / max(1, p.width), fitHeight.toFloat() / max(1, p.height))
            val w0 = p.width * scale
            val h0 = p.height * scale
            val shrink = min(1f, sqrt(MAX_PIXELS / max(1f, w0 * h0)))
            val w = (w0 * shrink).roundToInt().coerceIn(1, MAX_SIDE)
            val h = (h0 * shrink).roundToInt().coerceIn(1, MAX_SIDE)
            val bitmap = pool.take(w, h)
            bitmap.eraseColor(Color.WHITE)
            p.render(bitmap, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
            PageImage(page, p.width.toFloat(), p.height.toFloat(), bitmap)
        }
    }

    /**
     * Renders into [into] what a viewport of its size shows of the 1-based [page] drawn at [scale] pixels per point
     * with its top-left corner at ([left], [top]); the area outside the page stays transparent.
     */
    @Synchronized fun renderView(page: Int, scale: Float, left: Float, top: Float, into: Bitmap): ViewImage {
        check(!closed)
        renderer.openPage(page - 1).use { p ->
            into.eraseColor(Color.TRANSPARENT)
            val clip = Rect(
                max(0, floor(left).toInt()), max(0, floor(top).toInt()),
                min(into.width, ceil(left + p.width * scale).toInt()), min(into.height, ceil(top + p.height * scale).toInt()),
            )
            if (!clip.isEmpty) {
                Canvas(into).drawRect(clip, white)
                // The transform maps the page as shown, in points with the origin top left, to bitmap pixels.
                val transform = Matrix().apply {
                    setScale(scale, scale)
                    postTranslate(left, top)
                }
                p.render(into, clip, transform, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
            }
        }
        return ViewImage(page, scale, left, top, into)
    }

    @Synchronized override fun close() {
        if (closed) return
        closed = true
        renderer.close() // also closes the file descriptor it took
    }

    companion object {
        /** Largest page bitmap side, and pixel count (about 32 MB at 4 bytes a pixel). */
        const val MAX_SIDE = 4096
        const val MAX_PIXELS = 8_000_000f

        /** Opens [file] read-only. Throws if Android's renderer cannot read it (damaged, or password-protected). */
        fun open(file: File): OriginalPdf {
            val descriptor = ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)
            val renderer = try {
                PdfRenderer(descriptor)
            } catch (e: Exception) {
                descriptor.close()
                throw e
            }
            return OriginalPdf(renderer)
        }
    }
}
