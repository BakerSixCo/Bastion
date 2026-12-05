package com.bastion.terminal.ai

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test
import java.io.File

class SearchLoggingGuardTest {
    private val src = sequenceOf(File("src/main/java"), File("app/src/main/java"))
        .first { it.isDirectory }.resolve("com/bastion/terminal")
    private val sink = Regex("""\b(?:Log\s*\.\s*(?:[vdiwe]|wtf|println)|print(?:ln)?)\s*\(""")

    @Test fun searchCallersOnlyLogWithThePrivacyBoundary() {
        val files = listOf("ai/AskSession.kt", "ai/Retriever.kt", "ai/LiteRtLmModel.kt", "kiwix/ZimLibrary.kt",
            "mesh/MeshAutoResponder.kt",
        )
        for (path in files) {
            assertFalse("Direct log sink in $path", sink.containsMatchIn(src.resolve(path).readText()))
        }
    }

    @Test fun releaseMeshLogContainsOnlyEventAndCounts() {
        val sinks = src.resolve("mesh/MeshDiagnostics.kt").readLines()
            .filter(sink::containsMatchIn).map(String::trim)
        assertEquals(
            listOf(
                """Log.i(TAG, "${'$'}{event.label} count=${'$'}count bytes=${'$'}bytes")""",
                """if (BuildConfig.DEBUG) Log.i(TAG, "${'$'}{event.label} ${'$'}{message()}")""",
            ),
            sinks,
        )
    }

    @Test fun releaseSinkOnlyFormatsCountAndTimingAndDetailRequiresDebug() {
        val sinks = src.resolve("ai/SearchDiagnostics.kt").readLines()
            .filter(sink::containsMatchIn).map(String::trim)
        assertEquals(
            listOf(
                """Log.i(event.tag, "${'$'}{event.label} results=${'$'}results elapsedMs=${'$'}elapsedMs")""",
                "if (BuildConfig.DEBUG) Log.i(event.tag, message())",
            ),
            sinks,
        )
    }
}
