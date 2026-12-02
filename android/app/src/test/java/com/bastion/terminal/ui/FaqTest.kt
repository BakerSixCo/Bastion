package com.bastion.terminal.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** The FAQ parses, the copy in docs/ matches the app's, and the numbers it states match the code. */
class FaqTest {
    private val main = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
    private val text = main.resolve("assets/help/faq.md").readText()
    private val faq = Faq.parse(text)
    private fun code(path: String) = main.resolve("java/com/bastion/terminal/$path").readText()

    @Test
    fun everyQuestionHasAnAnswer() {
        assertTrue("sections: ${faq.map { it.title }}", faq.size >= 5)
        val items = faq.flatMap { it.items }
        assertTrue("${items.size} questions", items.size >= 25)
        for (i in items) {
            assertTrue("a question ends with ?: ${i.question}", i.question.endsWith("?"))
            assertTrue("answered: ${i.question}", i.answer.joinToString(" ").length > 40)
        }
        assertEquals("questions are unique", items.size, items.map { it.question }.toSet().size)
    }

    @Test
    fun theDocsCopyIsTheSameFile() {
        val docs = sequenceOf(File("../../docs/FAQ.md"), File("../docs/FAQ.md"), File("docs/FAQ.md")).first { it.isFile }
        assertEquals("copy assets/help/faq.md to docs/FAQ.md", text.replace("\r\n", "\n"), docs.readText().replace("\r\n", "\n"))
    }

    @Test
    fun searchFindsByAnyWords() {
        assertTrue(Faq.filter(faq, "qr code").flatMap { it.items }.any { "QR" in it.question })
        assertTrue(Faq.filter(faq, "zzzz").isEmpty())
        assertEquals(faq, Faq.filter(faq, "  "))
    }

    /** The FAQ states these; if the code changes, the FAQ must change with it. */
    @Test
    fun theNumbersItStatesAreTheCodes() {
        assertTrue("two-second pause", "waits two seconds" in text && "VOICE_PAUSE_MS = 2_000L" in code("ui/AskScreen.kt"))
        assertTrue("200 MB kit limit", "up to 200 MB" in text && "BULK_MAX_BYTES = 200L * 1024 * 1024" in code("data/LibraryStore.kt"))
        assertTrue("20 MB picked limit", "up to 20 MB" in text && "MAX_IMPORT_BYTES: Long = 20_000_000L" in code("data/TextUtil.kt"))
        assertTrue("loopback only", "127.0.0.1" in text && "byteArrayOf(127, 0, 0, 1)" in code("link/TakClient.kt"))
        assertTrue("wipe keeps the model", "keeps the PINs, the AI model" in text && "KEEP_FILE_DIRS = setOf(\"models\")" in code("security/AppLock.kt"))
        assertTrue("true bearings", "true bearings" in text && "true" in code("nav/SkyReport.kt"))
        assertTrue("'?' and '@' commands", "\"?\" asks" in text && "t.startsWith(\"@\")" in code("mesh/MeshAutoResponder.kt"))
    }
}
