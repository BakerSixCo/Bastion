package com.bastion.terminal.ui

import kotlin.math.max
import kotlin.math.min

/**
 * Where a page sits in the viewer: drawn at [scale] pixels per point ([zoom] times the fit-to-screen scale) with its
 * top-left corner at ([left], [top]) in viewport pixels. Pure arithmetic, so it is tested on the JVM.
 */
internal data class PageLayout(val zoom: Float, val scale: Float, val left: Float, val top: Float) {
    companion object {
        const val MAX_ZOOM = 8f

        /** The whole page centred in the viewport. */
        fun fit(viewW: Float, viewH: Float, pageW: Float, pageH: Float): PageLayout {
            val s = fitScale(viewW, viewH, pageW, pageH)
            return PageLayout(1f, s, (viewW - pageW * s) / 2f, (viewH - pageH * s) / 2f)
        }

        fun fitScale(viewW: Float, viewH: Float, pageW: Float, pageH: Float): Float =
            if (pageW <= 0f || pageH <= 0f) 1f else max(1e-3f, min(viewW / pageW, viewH / pageH))
    }

    /**
     * After a pinch around [cx], [cy] by [zoomChange] and a drag by [panX], [panY]: the point under the fingers stays
     * under them, zoom stays between 1 and [MAX_ZOOM], and the page cannot be dragged away from the screen.
     */
    fun transformed(
        viewW: Float, viewH: Float, pageW: Float, pageH: Float,
        cx: Float, cy: Float, zoomChange: Float, panX: Float, panY: Float,
    ): PageLayout {
        val fit = fitScale(viewW, viewH, pageW, pageH)
        val newZoom = (zoom * zoomChange).coerceIn(1f, MAX_ZOOM)
        val k = newZoom / zoom
        return PageLayout(newZoom, fit * newZoom, cx - (cx - left) * k + panX, cy - (cy - top) * k + panY)
            .clamped(viewW, viewH, pageW, pageH)
    }

    /** Zoomed to [target] around a tapped point (double tap), or back to the whole page when already zoomed. */
    fun toggled(viewW: Float, viewH: Float, pageW: Float, pageH: Float, cx: Float, cy: Float, target: Float = 2.5f) =
        if (zoom > 1.01f) fit(viewW, viewH, pageW, pageH)
        else transformed(viewW, viewH, pageW, pageH, cx, cy, target / zoom, 0f, 0f)

    /** A page narrower than the screen stays centred; a wider one cannot leave a gap at either edge. */
    fun clamped(viewW: Float, viewH: Float, pageW: Float, pageH: Float): PageLayout {
        val w = pageW * scale
        val h = pageH * scale
        val x = if (w <= viewW) (viewW - w) / 2f else left.coerceIn(viewW - w, 0f)
        val y = if (h <= viewH) (viewH - h) / 2f else top.coerceIn(viewH - h, 0f)
        return copy(left = x, top = y)
    }
}
