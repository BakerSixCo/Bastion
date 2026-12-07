package com.bastion.terminal.data

import java.io.File

/**
 * A page of an original PDF to open (library method, design 5), and the passage's boxes to highlight on it.
 *
 * [page] is the 1-based page of the file. [boxes] come from the library pack (`docs/library-pack-format.md`): native
 * PDF points, origin bottom left, as Docling writes them. They are drawn only when the file's SHA-256 equals [sha256]
 * (the digest the passage was indexed from); otherwise the page opens without them. [printed] holds the printed page
 * labels the pack knows, by file page.
 */
internal data class PageTarget(
    val path: File,
    val sha256: String,
    val page: Int,
    val boxes: List<PageBox> = emptyList(),
    val printed: Map<Int, String> = emptyMap(),
)

/** One passage box from the pack: `[page, l, t, r, b]`, native PDF points, origin bottom left (`l < r`, `b < t`). */
internal data class PageBox(val page: Int, val left: Float, val top: Float, val right: Float, val bottom: Float) {
    companion object {
        /** Reads the pack's `[page, l, t, r, b]` array; null for anything malformed (no highlight beats a wrong one). */
        fun of(values: List<Number>): PageBox? {
            if (values.size != 5) return null
            val page = values[0].toDouble()
            if (page != Math.floor(page) || page < 1 || page > Int.MAX_VALUE) return null
            val (l, t, r, b) = values.drop(1).map { it.toFloat() }
            if (listOf(l, t, r, b).any { !it.isFinite() } || l >= r || b >= t) return null
            return PageBox(page.toInt(), l, t, r, b)
        }
    }
}

/**
 * A page's visible area and turn, as the PDF itself states them: the crop box (clipped to the media box) in native
 * points, and `/Rotate` (degrees clockwise). Android's renderer (pdfium) draws exactly this area, turned this way.
 */
internal data class PageGeometry(
    val cropLeft: Float, val cropBottom: Float, val cropRight: Float, val cropTop: Float, val rotation: Int,
) {
    val width: Float get() = cropRight - cropLeft
    val height: Float get() = cropTop - cropBottom

    /** Quarter turns clockwise (0 to 3); null when `/Rotate` is not a multiple of 90, which the PDF format forbids. */
    val quarterTurns: Int? get() = if (rotation % 90 != 0) null else ((rotation / 90) % 4 + 4) % 4

    /** The page as shown: its width and height swap on a quarter or three-quarter turn. */
    val displayWidth: Float get() = if (quarterTurns == 1 || quarterTurns == 3) height else width
    val displayHeight: Float get() = if (quarterTurns == 1 || quarterTurns == 3) width else height
}

/** A rectangle on the page as shown, origin top left, in whatever units it was asked for. */
internal data class PageRect(val left: Float, val top: Float, val right: Float, val bottom: Float)

/**
 * This box on the page as shown, scaled to an output of [outWidth] by [outHeight] (pixels of a rendered bitmap, or
 * 1 by 1 for fractions of the page). Steps, the same as pdfium's display matrix: move the origin to the crop box's
 * top-left corner (flipping y), turn clockwise by the page's `/Rotate`, scale. The part outside the crop box is cut
 * off; null when nothing of the box is visible or the inputs are unusable.
 */
internal fun PageBox.toDisplay(geometry: PageGeometry, outWidth: Float, outHeight: Float): PageRect? {
    val w = geometry.width
    val h = geometry.height
    val turns = geometry.quarterTurns ?: return null
    if (!(w > 0f && h > 0f && outWidth > 0f && outHeight > 0f)) return null
    if (listOf(left, top, right, bottom).any { !it.isFinite() } || left >= right || bottom >= top) return null
    // Top-left coordinates inside the crop box, before the turn: u to the right, v down.
    val u1 = (left - geometry.cropLeft).coerceIn(0f, w)
    val u2 = (right - geometry.cropLeft).coerceIn(0f, w)
    val v1 = (geometry.cropTop - top).coerceIn(0f, h)
    val v2 = (geometry.cropTop - bottom).coerceIn(0f, h)
    if (u1 >= u2 || v1 >= v2) return null
    // A clockwise quarter turn sends (u, v) to (h - v, u); the shown page is then h wide and w tall.
    val turned = when (turns) {
        0 -> PageRect(u1, v1, u2, v2)
        1 -> PageRect(h - v2, u1, h - v1, u2)
        2 -> PageRect(w - u2, h - v2, w - u1, h - v1)
        else -> PageRect(v1, w - u2, v2, w - u1)
    }
    val sx = outWidth / geometry.displayWidth
    val sy = outHeight / geometry.displayHeight
    return PageRect(turned.left * sx, turned.top * sy, turned.right * sx, turned.bottom * sy)
}

/** Which boxes to draw on a page, and only when the copy is the indexed one. */
internal object PageHighlights {
    /**
     * The passage's boxes on file page [page], as fractions of the page as shown (0 to 1). Empty unless [verified]
     * (the file's SHA-256 matched) and the page's [geometry] is known: an unverified file cannot use the coordinates.
     */
    fun on(page: Int, target: PageTarget, geometry: PageGeometry?, verified: Boolean): List<PageRect> {
        if (!verified || geometry == null) return emptyList()
        return target.boxes.filter { it.page == page }.mapNotNull { it.toDisplay(geometry, 1f, 1f) }
    }

    /** The next page the passage runs onto from [page] (a box on the following page), or null. */
    fun continuesOn(page: Int, target: PageTarget): Int? =
        (page + 1).takeIf { next -> target.boxes.any { it.page == page } && target.boxes.any { it.page == next } }
}
