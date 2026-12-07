package com.bastion.terminal.data

import java.io.File
import java.security.MessageDigest

/**
 * A made-up 3-page PDF written byte by byte, so the page view is tested on exactly the page boxes and turns it must
 * handle: page 1 plain, page 2 with a crop box offset from the media box, page 3 turned a quarter (`/Rotate 90`).
 * Each page has one black rectangle and no text; [boxes] are the rectangles as the pack writes them (native PDF
 * points, origin bottom left). Printed page labels are i, ii and 7.
 */
internal object FixturePdf {
    private class Page(val media: String, val crop: String?, val rotate: Int, val content: String)

    private val pages = listOf(
        Page("[0 0 200 300]", null, 0, "0 0 0 rg\n40 200 60 50 re\nf"),
        Page("[0 0 200 300]", "[20 30 180 280]", 0, "0 0 0 rg\n60 100 40 40 re\nf"),
        Page("[0 0 200 300]", null, 90, "0 0 0 rg\n30 40 40 80 re\nf"),
    )

    /** One box per page, on the black rectangle: `[page, l, t, r, b]`. */
    val boxes = listOf(
        PageBox(1, 40f, 250f, 100f, 200f),
        PageBox(2, 60f, 140f, 100f, 100f),
        PageBox(3, 30f, 120f, 70f, 40f),
    )

    val printed = listOf("i", "ii", "7")

    fun bytes(): ByteArray {
        val objects = ArrayList<String>()
        val kids = pages.indices.joinToString(" ") { "${3 + 2 * it} 0 R" }
        objects += "<< /Type /Catalog /Pages 2 0 R /PageLabels << /Nums [0 << /S /r >> 2 << /S /D /St 7 >>] >> >>"
        objects += "<< /Type /Pages /Kids [$kids] /Count ${pages.size} >>"
        pages.forEachIndexed { i, p ->
            objects += "<< /Type /Page /Parent 2 0 R /MediaBox ${p.media}" + (p.crop?.let { " /CropBox $it" } ?: "") +
                " /Rotate ${p.rotate} /Resources << >> /Contents ${4 + 2 * i} 0 R >>"
            objects += "<< /Length ${p.content.length} >>\nstream\n${p.content}\nendstream"
        }
        val out = StringBuilder("%PDF-1.4\n")
        val offsets = objects.mapIndexed { i, body ->
            out.length.also { out.append("${i + 1} 0 obj\n$body\nendobj\n") }
        }
        val xref = out.length
        out.append("xref\n0 ${objects.size + 1}\n0000000000 65535 f \n")
        offsets.forEach { out.append("%010d 00000 n \n".format(it)) }
        out.append("trailer\n<< /Size ${objects.size + 1} /Root 1 0 R >>\nstartxref\n$xref\n%%EOF\n")
        return out.toString().toByteArray(Charsets.US_ASCII)
    }

    fun write(dir: File): File = File.createTempFile("page-view-fixture-", ".pdf", dir).apply { writeBytes(bytes()) }

    fun sha256(file: File): String =
        MessageDigest.getInstance("SHA-256").digest(file.readBytes()).joinToString("") { "%02x".format(it) }
}
