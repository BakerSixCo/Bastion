package com.bastion.terminal.speech

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.nio.file.Files

/** Push-to-talk (gap plan 4b, owner 12-01): transcript parsing, model lookup, and where the microphone may be used. */
class SpeechTest {
    @Test
    fun voskResultsBecomeQuestionText() {
        assertEquals("how do i treat a burn", SpeechText.from("""{"text" : "how do i  treat a burn"}"""))
        assertEquals("partial words show while listening", "how do", SpeechText.from("""{"partial" : "how do"}"""))
        assertNull("noise heard as a lone word is not a question", SpeechText.from("""{"text" : "the"}"""))
        assertNull(SpeechText.from("""{"text" : ""}"""))
        assertNull(SpeechText.from("not json"))
        assertNull(SpeechText.from(null))
    }

    @Test
    fun theModelIsFoundOnlyWhereTheKitPutsIt() {
        val root = Files.createTempDirectory("media").toFile()
        try {
            assertNull(SpeechModels.find(listOf(root)))
            val half = File(root, "speech/vosk-half").apply { mkdirs() }
            File(half, "conf").mkdirs(); File(half, "conf/model.conf").writeText("x")
            assertNull("a folder without the acoustic model is not a model", SpeechModels.find(listOf(root)))
            val m = File(root, "speech/vosk-model-small-en-us-0.15")
            File(m, "am").mkdirs(); File(m, "conf").mkdirs()
            File(m, "am/final.mdl").writeText("x"); File(m, "conf/model.conf").writeText("x")
            assertEquals(m, SpeechModels.find(listOf(File(root, "missing"), root)))
        } finally {
            root.deleteRecursively()
        }
    }

    @Test
    fun theMicrophoneIsUsedOnlyInGuidesAndLibrarySearchNeverForTheRadio() {
        val src = sequenceOf(File("src/main/java"), File("app/src/main/java")).first { it.isDirectory }
        val users = src.walkTopDown().filter { it.isFile && it.extension == "kt" && "PushToTalk" in it.readText() }
            .map { it.invariantSeparatorsPath.substringAfter("com/bastion/terminal/") }.toSet()
        assertEquals(
            "push-to-talk lives in speech/ and is used by Guides and library search (Ask) only",
            setOf("speech/PushToTalk.kt", "ui/AskScreen.kt", "ui/GuidesScreen.kt"),
            users,
        )
        val mesh = src.walkTopDown().filter { it.isFile && it.extension == "kt" && "/mesh/" in it.invariantSeparatorsPath }
        assertFalse("no transcript reaches mesh code", mesh.any { "SpeechText" in it.readText() || "PushToTalk" in it.readText() })
        val ptt = src.resolve("com/bastion/terminal/speech/PushToTalk.kt").readText()
        assertTrue("one phrase per tap, with a time limit", "svc.startListening(listener, MAX_MS)" in ptt)
        assertFalse("no audio file is written", "FileOutputStream" in ptt || "MediaRecorder" in ptt)
        val ask = src.resolve("com/bastion/terminal/ui/AskScreen.kt").readText()
        assertTrue("a spoken question waits 2 s, shown, before searching", "delay(VOICE_PAUSE_MS)" in ask && "VOICE_PAUSE_MS = 2_000L" in ask)
        // Guides (owner 12-07): a spoken topic only fills the filter, shown in the box; it opens and reads nothing.
        val guides = src.resolve("com/bastion/terminal/ui/GuidesScreen.kt").readText()
        val heard = guides.substringAfter("as? PushToTalk.State.Heard").substringBefore("ptt.consumed()")
        assertTrue("the transcript fills the filter", "onQuery(h.text)" in heard)
        assertFalse("and does nothing else", listOf("push(", "onResult", "onTopic", "onLibrary", "search(").any { it in heard })
    }
}
