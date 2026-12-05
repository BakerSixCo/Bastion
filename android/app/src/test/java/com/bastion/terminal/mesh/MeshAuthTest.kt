package com.bastion.terminal.mesh

import org.junit.Assert.*
import org.junit.Test

class MeshAuthTest {
    @Test fun onlyNamedNonGroupPrivateConversationsCanRunActions() {
        val locate = MeshAutoResponder.Command.Locate("base")
        val pin = MeshAutoResponder.Command.AddPin("Fixture", 0.0, 0.0)
        val ask = MeshAutoResponder.Command.Ask("fixture")
        assertFalse(MeshAuth.directMessage(groupConversation = true, channel = "", senderNamed = true))
        assertFalse(MeshAuth.directMessage(groupConversation = false, channel = "Team", senderNamed = true))
        assertFalse(MeshAuth.directMessage(groupConversation = false, channel = "", senderNamed = false))
        val direct = MeshAuth.directMessage(groupConversation = false, channel = "", senderNamed = true)
        assertTrue(MeshAuth.allows(locate, direct))
        assertTrue(MeshAuth.allows(pin, direct))
        assertFalse(MeshAuth.allows(locate, false))
        assertFalse(MeshAuth.allows(pin, false))
        assertTrue(MeshAuth.allows(ask, false))
        assertNull(MeshAutoResponder.navigationTarget("where is base", emptyList(), direct = false))
        assertEquals("base", MeshAutoResponder.navigationTarget("where is base", emptyList(), direct = true))
    }

    @Test fun namesAreExactAndAmbiguousContactsHaveNoMatch() {
        assertTrue(MeshAuth.sameName("Example", " eXAMPLE "))
        assertFalse(MeshAuth.sameName("Example", "Example Two"))
        assertFalse(MeshAuth.sameName("", ""))
        assertEquals("Example", MeshAuth.exactContact("example", listOf("Example Two", "Example")) { it })
        assertNull(MeshAuth.exactContact("example", listOf("Example", "EXAMPLE")) { it })
    }

    @Test fun everyPacketSharesTheRollingWindow() {
        val cap = AutomaticTransmitBudget()
        repeat(6) { assertTrue(cap.reserve(100L + it)) }
        assertFalse(cap.reserve(599_999L))
        assertFalse(cap.reserve(600_099L))
        assertTrue(cap.reserve(600_100L))
        assertFalse(cap.reserve(600_100L))
        assertTrue(cap.reserve(600_101L))
    }
}
