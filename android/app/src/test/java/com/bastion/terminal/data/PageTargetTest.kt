package com.bastion.terminal.data

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** The pack's boxes (native PDF points, origin bottom left) placed on the page as shown (origin top left). */
class PageTargetTest {
    // A 100 x 200 point page with no crop offset; the box spans x 10..40, y 120..180 (bottom-left origin).
    private val page = PageGeometry(0f, 0f, 100f, 200f, 0)
    private val box = PageBox(1, 10f, 180f, 40f, 120f)

    private fun assertRect(expected: PageRect, actual: PageRect?) {
        requireNotNull(actual)
        val tol = 1e-3f
        assertEquals(expected.left, actual.left, tol)
        assertEquals(expected.top, actual.top, tol)
        assertEquals(expected.right, actual.right, tol)
        assertEquals(expected.bottom, actual.bottom, tol)
    }

    @Test fun bottomLeftPointsBecomeTopLeftPixels() {
        // y = 180 is 20 points below the top edge; y = 120 is 80. Twice the size in pixels.
        assertRect(PageRect(20f, 40f, 80f, 160f), box.toDisplay(page, 200f, 400f))
        // As fractions of the page (what the viewer stores).
        assertRect(PageRect(.1f, .1f, .4f, .4f), box.toDisplay(page, 1f, 1f))
    }

    @Test fun turnedPagesTurnTheBoxClockwise() {
        // /Rotate 90: shown 200 wide and 100 tall; (u, v) -> (h - v, u).
        assertRect(PageRect(240f, 20f, 360f, 80f), box.toDisplay(page.copy(rotation = 90), 400f, 200f))
        assertRect(PageRect(120f, 240f, 180f, 360f), box.toDisplay(page.copy(rotation = 180), 200f, 400f))
        assertRect(PageRect(40f, 120f, 160f, 180f), box.toDisplay(page.copy(rotation = 270), 400f, 200f))
        // Negative and over-full turns mean the same as their remainder.
        assertEquals(box.toDisplay(page.copy(rotation = 270), 400f, 200f), box.toDisplay(page.copy(rotation = -90), 400f, 200f))
        assertEquals(box.toDisplay(page.copy(rotation = 90), 400f, 200f), box.toDisplay(page.copy(rotation = 450), 400f, 200f))
        assertEquals(200f, page.copy(rotation = 90).displayWidth)
        assertEquals(100f, page.copy(rotation = 90).displayHeight)
    }

    @Test fun theCropBoxOriginIsTheShownCorner() {
        // Crop box [20 30 80 190]: the shown page is 60 x 160, its top-left corner is the point (20, 190).
        val cropped = PageGeometry(20f, 30f, 80f, 190f, 0)
        assertRect(PageRect(0f, 10f, 20f, 70f), PageBox(1, 20f, 180f, 40f, 120f).toDisplay(cropped, 60f, 160f))
        // The same crop turned a quarter: shown 160 wide and 60 tall.
        assertRect(PageRect(90f, 0f, 150f, 20f), PageBox(1, 20f, 180f, 40f, 120f).toDisplay(cropped.copy(rotation = 90), 160f, 60f))
    }

    @Test fun boxesAreCutToTheVisibleAreaOrDropped() {
        val cropped = PageGeometry(20f, 30f, 80f, 190f, 0)
        // Half outside the crop: only the visible part.
        assertRect(PageRect(0f, 10f, 20f, 70f), PageBox(1, 0f, 180f, 40f, 120f).toDisplay(cropped, 60f, 160f))
        // Wholly outside, inverted, not finite, or an impossible turn: no box at all.
        assertNull(PageBox(1, 0f, 180f, 10f, 120f).toDisplay(cropped, 60f, 160f))
        assertNull(box.copy(bottom = 190f).toDisplay(page, 100f, 200f))
        assertNull(box.copy(left = Float.NaN).toDisplay(page, 100f, 200f))
        assertNull(box.toDisplay(page.copy(rotation = 45), 100f, 200f))
        assertNull(box.toDisplay(PageGeometry(0f, 0f, 0f, 200f, 0), 100f, 200f))
    }

    @Test fun packArraysAreReadStrictly() {
        assertEquals(PageBox(3, 1f, 9f, 5f, 2f), PageBox.of(listOf(3, 1, 9, 5, 2)))
        assertEquals(PageBox(3, 1.5f, 9f, 5f, 2f), PageBox.of(listOf(3.0, 1.5, 9.0, 5.0, 2.0)))
        assertNull(PageBox.of(listOf(0, 1, 9, 5, 2)))        // pages are 1-based
        assertNull(PageBox.of(listOf(2.5, 1, 9, 5, 2)))      // not a page number
        assertNull(PageBox.of(listOf(3, 5, 9, 1, 2)))        // l >= r
        assertNull(PageBox.of(listOf(3, 1, 2, 5, 9)))        // b >= t
        assertNull(PageBox.of(listOf(3, 1, 9, 5)))           // too short
        assertNull(PageBox.of(listOf(3, 1, Double.POSITIVE_INFINITY, 5, 2)))
    }

    @Test fun onlyAVerifiedCopyGetsBoxesAndAPassageRunsOntoTheNextPage() {
        val target = PageTarget(
            File("x.pdf"), "0".repeat(64), page = 2,
            boxes = listOf(PageBox(2, 10f, 180f, 40f, 120f), PageBox(3, 10f, 190f, 90f, 150f)),
        )
        assertEquals(1, PageHighlights.on(2, target, page, verified = true).size)
        assertEquals(1, PageHighlights.on(3, target, page, verified = true).size)
        assertTrue(PageHighlights.on(1, target, page, verified = true).isEmpty())
        // A copy that differs (or is unchecked) gets nothing, and so does a page whose layout is unknown.
        assertTrue(PageHighlights.on(2, target, page, verified = false).isEmpty())
        assertTrue(PageHighlights.on(2, target, null, verified = true).isEmpty())
        assertEquals(3, PageHighlights.continuesOn(2, target))
        assertNull(PageHighlights.continuesOn(3, target))
        assertNull(PageHighlights.continuesOn(1, target))
    }
}
