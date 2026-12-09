package com.bastion.terminal.ai

import com.bastion.terminal.hw.DeviceCheck
import com.bastion.terminal.hw.DeviceFacts
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * Release builds never import, load or call the on-phone chat model, and the radio never uses one in any build
 * (owner 2026-12-07, "Take it out"; `docs/kb-research/ai-role-trinity-2026-12-07/consensus.md`). Source-level guard in
 * the style of [AiAnswerGateTest]: the debug JVM test cannot run the release value of BuildConfig.DEBUG, so it checks
 * that the only door to a model is [LocalAi], that each of its doors checks [AiAnswerPolicy.chatModelAllowed] first,
 * and that every caller checks it before asking.
 */
class ChatModelGateTest {
    private val src = sequenceOf(File("src/main/java"), File("app/src/main/java")).first { it.isDirectory }

    private fun read(path: String) = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith(path) }.readText()

    private fun mainFiles() = src.walkTopDown().filter { it.isFile && it.extension == "kt" }

    private fun rel(f: File) = f.invariantSeparatorsPath.substringAfter("terminal/")

    /** The file's code without comment lines or trailing `//` comments (comments may name a call without making it). */
    private fun code(text: String) = text.lines()
        .filterNot { it.trimStart().let { l -> l.startsWith("*") || l.startsWith("/*") || l.startsWith("//") } }
        .joinToString("\n") { it.substringBefore(" // ") }

    @Test
    fun policyIsTheDebugFlagAndNothingElse() {
        val policy = read("ai/AiAnswerPolicy.kt")
        assertTrue(
            "chatModelAllowed must be exactly BuildConfig.DEBUG",
            Regex("""val chatModelAllowed: Boolean get\(\) = BuildConfig\.DEBUG\s""").containsMatchIn(policy),
        )
    }

    @Test
    fun onlyLocalAiCreatesTheRuntime() {
        val creators = mainFiles().filter { "LiteRtLmModel(" in it.readText() && !it.name.startsWith("LiteRtLmModel") }
            .map(::rel).toList()
        assertEquals(listOf("ai/LocalAi.kt"), creators)
    }

    /**
     * The Guides meaning hybrid's embedding model (EmbeddingGemma 2) is not a chat model: it is created in one file,
     * which never makes a chat engine, a conversation or the chat-model runtime.
     */
    @Test
    fun onlyGuideMeaningCreatesAnEmbeddingEngineAndNoChatModel() {
        val creators = mainFiles().filter { "EmbeddingEngine(" in code(it.readText()) }.map(::rel).toList()
        assertEquals(listOf("guide/GuideMeaning.kt"), creators)
        val text = code(read("guide/GuideMeaning.kt"))
        for (chat in listOf("""\bEngine\(""", """\bEngineConfig\(""", "Conversation", "LiteRtLmModel", "LocalAi", "Session")) {
            assertFalse("GuideMeaning must not use $chat", Regex(chat).containsMatchIn(text))
        }
    }

    @Test
    fun everyDoorInLocalAiChecksThePolicyFirst() {
        val lines = read("ai/LocalAi.kt").lines()
        val doors = listOf(
            "fun currentModelFile(", "suspend fun importModel(", "fun checkKit(", "suspend fun importFromKit(",
            "suspend fun obtain(",
        )
        for (door in doors) {
            val at = lines.indexOfFirst { door in it }
            assertTrue("LocalAi must have $door", at >= 0)
            assertTrue(
                "$door must start with the chatModelAllowed check",
                lines[at + 1].trim().startsWith("if (!AiAnswerPolicy.chatModelAllowed) return"),
            )
        }
    }

    @Test
    fun everyModelCallerChecksThePolicyBeforeAsking() {
        val callers = mainFiles().filter { ".obtain()" in code(it.readText()) }.map(::rel).toSet()
        assertEquals(setOf("ai/AskSession.kt", "hw/DeviceMeasurements.kt"), callers)
        for (path in callers) {
            val text = code(read(path))
            val gate = text.indexOf("if (!AiAnswerPolicy.chatModelAllowed)")
            assertTrue("$path must check chatModelAllowed", gate >= 0)
            assertTrue("$path must check chatModelAllowed before obtain()", text.indexOf(".obtain()") > gate)
        }
        val start = read("ui/BastionApp.kt")
        assertTrue(
            "BastionApp may look in the models folder only when the policy allows it",
            "if (com.bastion.terminal.ai.AiAnswerPolicy.chatModelAllowed) LaunchedEffect(Unit) { com.bastion.terminal.ai.LocalAi.get(ctx).checkKit() }" in start,
        )
        val settings = read("ui/SettingsScreen.kt")
        assertTrue(
            "Settings offers model import only when the policy allows it",
            "if (AiAnswerPolicy.chatModelAllowed) LocalAiCard() else NoChatModelCard()" in settings,
        )
    }

    @Test
    fun theRadioNeverUsesAModelInAnyBuild() {
        val model = Regex("""\bLocalAi\b|\bLocalModel\b|\.obtain\(|CardRouter\.(route|pick)\(|generateJson\(|generate\(""")
        val radio = mainFiles().filter { rel(it).startsWith("mesh/") }.filter { model.containsMatchIn(code(it.readText())) }
            .map(::rel).toList()
        assertEquals("radio matching is code only (owner 2026-12-07)", emptyList<String>(), radio)
    }

    @Test
    fun withoutAChatModelTheDeviceCheckAsksForNoModelStorage() {
        val facts = DeviceFacts(
            maker = "Test", model = "Phone", androidVersion = "15", sdk = 35, abis = listOf("arm64-v8a"),
            totalRamBytes = 8_000_000_000, advertisedRamBytes = null, phoneFreeBytes = 100_000_000,
            sdFreeBytes = emptyList(), knownNoSdSlot = false, gps = true, ble = true, openCl = false,
            deviceOwner = false, meshtasticInstalled = false, kiwixInstalled = false, atakInstalled = false,
            emulator = false, importedModelBytes = null,
        )
        val release = DeviceCheck.evaluate(facts, chatModel = false)
        assertTrue(release.meetsRequirements)
        assertFalse(release.requirements.any { it.name == "Phone storage" })
        assertEquals(listOf(AiAnswerPolicy.NO_CHAT_MODEL), release.notes)
        assertFalse("the debug check still asks for model storage", DeviceCheck.evaluate(facts, chatModel = true).meetsRequirements)
    }
}
