package com.bastion.terminal.mesh

import com.bastion.terminal.ai.Card
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class MeshReplyTest {
    @Test
    fun typedPayloadMustBeNonblankAndFitInUtf8() {
        assertTrue(MeshReply.canSend("x".repeat(200)))
        assertTrue(MeshReply.canSend("é".repeat(100)))
        assertFalse(MeshReply.canSend("é".repeat(100) + "x"))
        assertFalse(MeshReply.canSend(" ".repeat(20)))
    }

    @Test
    fun approvedRadioTextMustFitWholeWithPrefixAndTitle() {
        val card = Card("fixture", "reference", "é".repeat(93), emptyList(), listOf("X"),
            emptyList(), emptyList(), listOf("X"))
        assertEquals("BASTION: ${card.title} 1. X", MeshReply.cardText(card))
        assertNull(MeshReply.cardText(card.copy(title = card.title + "a")))
        assertNull(MeshReply.cardText(card.copy(radio = listOf("unapproved"))))
        assertNull(MeshReply.cardText(card.copy(radio = emptyList())))
    }

    @Test
    fun replyTargetRequiresTheExactMessageAndConversation() {
        val message = MeshMessage(1, 42, "Node", "Private", "Incoming")
        val target = MeshInboxService.ReplyTarget("live-key", message.time, message.sender, message.channel, message.text)
        assertTrue(target.matches(message))
        assertFalse(target.matches(message.copy(channel = "LongFast")))
        assertFalse(target.matches(message.copy(sender = "Other")))
        assertFalse(target.matches(message.copy(time = 43)))
        assertFalse(target.matches(message.copy(text = "Different")))
    }

    @Test
    fun manualComposerHasNoModelOrIncomingTextPrefill() {
        val source = sequenceOf(File("src/main/java"), File("app/src/main/java")).first { it.isDirectory }
        val dialog = File(source, "com/bastion/terminal/ui/MeshReplyDialog.kt").readText()
        val aiImports = dialog.lineSequence().filter { it.startsWith("import com.bastion.terminal.ai.") }.toList()
        assertEquals(listOf("import com.bastion.terminal.ai.CardStore"), aiImports)
        assertTrue(dialog.contains("var typed by remember { mutableStateOf(\"\") }"))
        assertTrue(dialog.contains("val text = picked ?: typed"))
        assertTrue(dialog.contains("picked = radio"))
        assertFalse(dialog.contains("message.text"))
        assertFalse(dialog.contains("MeshComposeDialog"))
    }
}
