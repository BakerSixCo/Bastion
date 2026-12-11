package com.bastion.terminal.data

import android.graphics.Bitmap
import android.graphics.Color
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

/**
 * The original-page view on Android's real renderer (page-view-1): a 3-page fixture PDF (plain, cropped, turned),
 * the copy check matching and not matching, and the highlight state. Fixtures are made up; nothing here touches the
 * user's library.
 */
@RunWith(AndroidJUnit4::class)
class OriginalPdfTest {
    private val context = InstrumentationRegistry.getInstrumentation().targetContext
    private val file = FixturePdf.write(context.cacheDir)

    @After fun cleanUp() {
        file.delete()
    }

    private fun Bitmap.dark(x: Float, y: Float): Boolean {
        val c = getPixel(x.toInt().coerceIn(0, width - 1), y.toInt().coerceIn(0, height - 1))
        return Color.red(c) < 64 && Color.green(c) < 64 && Color.blue(c) < 64
    }

    private fun Bitmap.white(x: Float, y: Float): Boolean {
        val c = getPixel(x.toInt().coerceIn(0, width - 1), y.toInt().coerceIn(0, height - 1))
        return Color.red(c) > 230 && Color.green(c) > 230 && Color.blue(c) > 230
    }

    /** Each page's box, placed by the conversion, lands exactly on the rectangle the renderer drew. */
    @Test fun boxesLandOnWhatAndroidsRendererDraws() {
        val facts = PdfFacts.load(context, file)
        OriginalPdf.open(file).use { pdf ->
            assertEquals(3, pdf.pageCount)
            for (box in FixturePdf.boxes) {
                val image = pdf.render(box.page, 600, 600, PageBitmapPool())
                val bitmap = image.bitmap
                val geometry = requireNotNull(facts.geometry(box.page)) { "page ${box.page} geometry" }
                // The page as shown: page 2 is its 160 x 250 crop, page 3 is turned (300 wide, 200 tall).
                assertEquals("page ${box.page} width", geometry.displayWidth, image.widthPts, 1f)
                assertEquals("page ${box.page} height", geometry.displayHeight, image.heightPts, 1f)
                val r = box.toDisplay(geometry, bitmap.width.toFloat(), bitmap.height.toFloat())!!
                val m = 3f
                assertTrue("page ${box.page}: centre is on the rectangle", bitmap.dark((r.left + r.right) / 2, (r.top + r.bottom) / 2))
                for ((x, y) in listOf(r.left + m to r.top + m, r.right - m to r.top + m, r.left + m to r.bottom - m, r.right - m to r.bottom - m)) {
                    assertTrue("page ${box.page}: inside corner ($x, $y)", bitmap.dark(x, y))
                }
                val mid = (r.top + r.bottom) / 2
                val centre = (r.left + r.right) / 2
                for ((x, y) in listOf(r.left - m to mid, r.right + m to mid, centre to r.top - m, centre to r.bottom + m)) {
                    assertTrue("page ${box.page}: just outside ($x, $y) is white", bitmap.white(x, y))
                }
            }
        }
        assertEquals(FixturePdf.printed, (1..3).map { facts.printedLabel(it) })
        facts.close()
    }

    /** A sharp zoomed view is the same page: the rectangle is where the conversion says at 4x too. */
    @Test fun zoomedViewIsRenderedInPlace() {
        val facts = PdfFacts.load(context, file)
        OriginalPdf.open(file).use { pdf ->
            val box = FixturePdf.boxes[2]
            val geometry = facts.geometry(3)!!
            val scale = 4f
            val left = -100f
            val top = -50f
            val view = Bitmap.createBitmap(500, 700, Bitmap.Config.ARGB_8888)
            pdf.renderView(3, scale, left, top, view)
            val r = box.toDisplay(geometry, geometry.displayWidth * scale, geometry.displayHeight * scale)!!
            assertTrue(view.dark(left + (r.left + r.right) / 2, top + (r.top + r.bottom) / 2))
            assertTrue(view.white(left + r.right + 6, top + (r.top + r.bottom) / 2))
        }
        facts.close()
    }

    /** Highlights only when the SHA-256 matches; a passage on page 2 that runs onto page 3 lights both. */
    @Test fun highlightOnlyForTheIndexedCopy() = runBlocking {
        val facts = PdfFacts.load(context, file)
        val target = PageTarget(file, FixturePdf.sha256(file), page = 2, boxes = FixturePdf.boxes.drop(1))
        val check = PageHashes.check(file, target.sha256, MemoryHashCache())
        assertTrue(check is CopyCheck.Matches)
        val verified = PageHashes.stillMatches(file, check)
        assertEquals(1, PageHighlights.on(2, target, facts.geometry(2), verified).size)
        assertEquals(1, PageHighlights.on(3, target, facts.geometry(3), verified).size)
        assertTrue(PageHighlights.on(1, target, facts.geometry(1), verified).isEmpty())
        assertEquals(3, PageHighlights.continuesOn(2, target))

        val other = target.copy(sha256 = "0".repeat(64))
        val differs = PageHashes.check(file, other.sha256, MemoryHashCache())
        assertEquals(CopyCheck.Differs, differs)
        val off = PageHashes.stillMatches(file, differs)
        assertTrue(PageHighlights.on(2, other, facts.geometry(2), off).isEmpty())
        assertTrue(PageHighlights.on(3, other, facts.geometry(3), off).isEmpty())
        facts.close()
    }

    /** "Show original page" finds the preserved original of an imported PDF and the digest it was indexed from. */
    @Test fun libraryFindsTheOriginalOfAnImportedPdf() = runBlocking {
        val assets = InstrumentationRegistry.getInstrumentation().context.assets
        val store = LibraryStore.isolated(context, "page-view")
        val bytes = assets.open("qa/field-pdf.pdf").use { it.readBytes() }
        val pdf = store.importBytes(bytes, "field-pdf.pdf", "test") as ImportResult.Ok
        val original = requireNotNull(store.originalPage(pdf.doc.id)) { "no original for an imported PDF" }
        assertEquals("enc", original.path.extension)
        assertFalse(original.path.readBytes().contentEquals(bytes))
        val copy = store.withOriginalPage(pdf.doc.id) { opened ->
            val target = requireNotNull(opened)
            assertEquals(1, target.page)
            assertTrue(target.boxes.isEmpty())
            assertEquals("open", target.path.parentFile?.name)
            assertTrue(PageHashes.check(target.path, target.sha256, MemoryHashCache()) is CopyCheck.Matches)
            target.path
        }
        assertFalse(copy.exists())
        val note = store.importBytes("# Fake note\nNot a PDF.".toByteArray(), "note.md", "test") as ImportResult.Ok
        assertNull(store.originalPage(note.doc.id))
        assertNull(store.originalPage(-5))
    }
}
