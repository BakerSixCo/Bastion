package com.bastion.terminal.data

import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * A kit file that kills the app while it is read must not be read again at every start (12-01: the 109 MB U.S. Chart
 * No. 1 drove BASTION to ~3 GB; Android's low-memory killer stopped it four times in a row on the emulator).
 * Standard "poison pill" guard: mark the file in progress, saved synchronously, before reading it.
 */
class KitImportGuardTest {
    private val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        .resolve("java/com/bastion/terminal/data/LibraryStore.kt").readText()
        .replace("\r\n", "\n") // a Windows checkout has CRLF line endings; the checks below match "\n"

    @Test
    fun eachKitFileIsMarkedBeforeItIsRead() {
        val docs = src.indexOf("starting(key)")
        assertTrue("docs folder: marked before indexBytes", docs > 0 && docs < src.indexOf("indexBytes(f.readBytes()"))
        val bundle = src.indexOf("starting(pdf.memoKey)")
        assertTrue("document bundles: marked before reading", bundle > 0 && bundle < src.indexOf("zims.fileBytes(pdf.archive.file, pdf.path, BULK_MAX_BYTES)\n"))
        assertTrue("the mark is written with commit(), not apply()", "putString(key, IN_PROGRESS).commit()" in src)
    }

    @Test
    fun aFileLeftInProgressIsReportedAndNotRetried() {
        assertTrue(Regex("""filterValues \{ it == IN_PROGRESS \}""").containsMatchIn(src))
        assertTrue("turned into a plain reason the Library shows", "memo.putString(key, KILLED_IMPORT)" in src)
        assertTrue("a file with any recorded result is skipped", "if (bulkPrefs.contains(key)) continue" in src)
    }

    @Test
    fun pdfBoxSpillsToATempFileInsteadOfMemory() {
        assertTrue("MemoryUsageSetting.setupMixed(PDF_MAIN_MEMORY_BYTES)" in src)
    }
}
