package com.bastion.terminal.ui

import org.junit.Assert.assertEquals
import org.junit.Test

/** Zoom and pan of the original-page viewer. */
class PageLayoutTest {
    // A 1000 x 2000 px viewport and a US-letter page (612 x 792 points).
    private val vw = 1000f
    private val vh = 2000f
    private val pw = 612f
    private val ph = 792f

    @Test fun theWholePageFitsAndIsCentred() {
        val fit = PageLayout.fit(vw, vh, pw, ph)
        assertEquals(1000f / 612f, fit.scale, 1e-4f)
        assertEquals(0f, fit.left, 1e-3f)
        assertEquals((2000f - 792f * fit.scale) / 2f, fit.top, 1e-3f)
    }

    @Test fun pinchKeepsThePointUnderTheFingers() {
        val fit = PageLayout.fit(vw, vh, pw, ph)
        val cx = 300f
        val cy = 1000f
        val pagePoint = (cx - fit.left) / fit.scale to (cy - fit.top) / fit.scale
        val zoomed = fit.transformed(vw, vh, pw, ph, cx, cy, 3f, 0f, 0f)
        assertEquals(3f, zoomed.zoom, 1e-4f)
        assertEquals(cx, zoomed.left + pagePoint.first * zoomed.scale, 1e-2f)
        assertEquals(cy, zoomed.top + pagePoint.second * zoomed.scale, 1e-2f)
    }

    @Test fun zoomStaysWithinItsLimitsAndThePageCannotBeDraggedAway() {
        val fit = PageLayout.fit(vw, vh, pw, ph)
        assertEquals(1f, fit.transformed(vw, vh, pw, ph, 0f, 0f, .2f, 0f, 0f).zoom, 0f)
        assertEquals(PageLayout.MAX_ZOOM, fit.transformed(vw, vh, pw, ph, 0f, 0f, 100f, 0f, 0f).zoom, 0f)
        val zoomed = fit.transformed(vw, vh, pw, ph, 500f, 1000f, 4f, 0f, 0f)
        val far = zoomed.transformed(vw, vh, pw, ph, 500f, 1000f, 1f, 1e6f, 1e6f)
        assertEquals(0f, far.left, 1e-3f)
        assertEquals(0f, far.top, 1e-3f)
        val other = zoomed.transformed(vw, vh, pw, ph, 500f, 1000f, 1f, -1e6f, -1e6f)
        assertEquals(vw - pw * other.scale, other.left, 1e-2f)
        assertEquals(vh - ph * other.scale, other.top, 1e-2f)
        // At fit zoom a drag does nothing: the page stays centred.
        assertEquals(fit, fit.transformed(vw, vh, pw, ph, 0f, 0f, 1f, 300f, 300f))
    }

    @Test fun doubleTapZoomsInThenBackToTheWholePage() {
        val fit = PageLayout.fit(vw, vh, pw, ph)
        val zoomed = fit.toggled(vw, vh, pw, ph, 500f, 1000f)
        assertEquals(2.5f, zoomed.zoom, 1e-4f)
        assertEquals(fit, zoomed.toggled(vw, vh, pw, ph, 500f, 1000f))
    }
}
