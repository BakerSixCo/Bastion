package com.bastion.terminal.mesh

import com.bastion.terminal.link.TakContact
import com.bastion.terminal.nav.Nav
import org.junit.Assert.*
import org.junit.Test

class MeshAuthTest {
    private val id = "!cc00000b"

    @Test fun aDirectLocateOfferUsesTheApprovedNodeEvenWhenPublicRepliesAreOff() {
        val locate = checkNotNull(MeshAutoResponder.commandIn("@SIMB"))
        val result = MeshAuth.offer(locate, direct = true, publicChannel = true, rawId = id.uppercase(), shortcutId = "8$id",
            publicAllowed = { error("A DM must not consult the broadcast setting") },
            approvedName = { error("An action must not use legacy name approval") },
            approvedNode = { it == id })
        assertEquals(MeshAuth.Offer.Allowed(id), result)
    }

    @Test fun channelAndMissingOrUnapprovedIdsCannotAuthorizeActions() {
        val locate = MeshAutoResponder.Command.Locate("base")
        val pin = checkNotNull(MeshAutoResponder.commandIn("+Fixture 44.14470,-114.91700"))
        for (action in listOf(locate, pin)) {
            assertEquals(MeshAuth.Offer.ChannelAction, MeshAuth.offer(action, false, false, id, "8$id", { true }, { true }, { true }))
            assertEquals(MeshAuth.Offer.MissingNode, MeshAuth.offer(action, true, true, null, null, { true }, { true }, { true }))
            assertEquals(MeshAuth.Offer.NeedsApproval(id, true), MeshAuth.offer(action, true, true, id, "8$id", { true }, { true }, { false }))
        }
        val question = MeshAutoResponder.Command.Ask("fixture")
        assertEquals(MeshAuth.Offer.Allowed(null), MeshAuth.offer(question, true, true, null, null, { false }, { true }, { false }))
        assertEquals(MeshAuth.Offer.PublicBroadcast, MeshAuth.offer(question, false, true, id, null, { false }, { true }, { true }))
        assertFalse(MeshAuth.directMessage(groupConversation = true, channel = "", senderNamed = true))
        assertFalse(MeshAuth.directMessage(groupConversation = false, channel = "Team", senderNamed = true))
        assertFalse(MeshAuth.directMessage(groupConversation = false, channel = "", senderNamed = false))
        assertNull(MeshAutoResponder.navigationTarget("where is base", emptyList()))
        assertEquals("base", MeshAutoResponder.navigationTarget("where is base", emptyList(), direct = true))
    }

    @Test fun onlyTheMatchingPkiShortcutCanAuthorizeActions() {
        val locate = MeshAutoResponder.Command.Locate("base")
        val pin = checkNotNull(MeshAutoResponder.commandIn("+Fixture 44.14470,-114.91700"))
        for (action in listOf(locate, pin)) {
            for (shortcut in listOf("0$id", null, "8!cc00000a")) {
                val result = MeshAuth.offer(action, true, false, id, shortcut,
                    publicAllowed = { error("A DM must not consult the broadcast setting") },
                    approvedName = { error("An action must not use legacy name approval") },
                    approvedNode = { error("Check PKI before consulting approvals") })
                assertEquals(MeshAuth.Offer.UnauthenticatedAction, result)
            }
            assertEquals(
                MeshAuth.Offer.Allowed(id),
                MeshAuth.offer(action, true, false, id, "8$id", { false }, { false }, { it == id }),
            )
        }
        val question = MeshAutoResponder.Command.Ask("fixture")
        assertEquals(
            MeshAuth.Offer.Allowed(null),
            MeshAuth.offer(question, true, false, id, "0$id", { false }, { true }, { true }),
        )
    }

    @Test fun simulatorNamesMatchExactPartsAndDistancesCanUseTheAsker() {
        val a = TakContact("a", "SIMA - BASTION Sim A", "a-f-G-U-C", 44.15, -114.92, null, null, null, 10)
        val b = TakContact("b", "SIMB - BASTION Sim B", "a-f-G-U-C", 44.144, -114.917, null, null, null, 10)
        val contacts = listOf(a, b)
        for (name in listOf("simb", "BASTION Sim B", b.callsign)) {
            assertEquals(b, MeshAuth.exactContact(name, contacts) { it.callsign })
        }
        assertNull(MeshAuth.exactContact("Sim B", contacts) { it.callsign })
        assertNull(MeshAuth.exactContact("Example", listOf("Example", "EXAMPLE")) { it })
        val asker = checkNotNull(MeshAuth.exactContact("BASTION Sim B", contacts) { it.callsign })
        assertTrue(Nav.answer(a.callsign, contacts, Nav.Fix(asker.lat, asker.lon), "you", 10).contains("from you"))
    }

    @Test fun allPartsOfAnAnswerShareOneRollingWindowReservation() {
        val cap = AutomaticTransmitBudget()
        repeat(6) {
            val answer = AutomaticTransmitBudget.Answer()
            assertTrue(cap.reserve(answer, 100L + it))
            assertTrue(cap.reserve(answer, 100L + it))
        }
        assertFalse(cap.reserve(AutomaticTransmitBudget.Answer(), 600_099L))
        assertTrue(cap.reserve(AutomaticTransmitBudget.Answer(), 600_100L))
        assertFalse(cap.reserve(AutomaticTransmitBudget.Answer(), 600_100L))
        assertTrue(cap.reserve(AutomaticTransmitBudget.Answer(), 600_101L))
    }
}
