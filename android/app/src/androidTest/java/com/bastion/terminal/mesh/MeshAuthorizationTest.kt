package com.bastion.terminal.mesh

import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Test

class MeshAuthorizationTest {
    @Test fun channelActionsAreRejectedBeforeApprovalOrReplyHandling() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        for (command in listOf("@base", "+Fixture 44.14470,-114.91700")) {
            assertNotNull(MeshAutoResponder.commandIn(command))
            val dm = MeshMessage(0, 1, "Fixture node", "", command, direct = true)
            MeshAutoResponder.offer(context, dm, reply = null)
            assertEquals("Locate and pin require a sender node ID.", MeshAutoResponder.status.value)
            MeshAutoResponder.offer(context, dm.copy(channel = "LongFast", direct = false), reply = null)
            assertEquals("Locate and pin commands require a direct message.", MeshAutoResponder.status.value)
        }
    }

    @Test fun matchingPkiLocatePassesAuthorizationForAnApprovedFixtureNode() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val radios = ApprovedRadios.get(context)
        radios.awaitQueued()   // approvals load and save on a background queue (wipe-3)
        val name = "BASTION instrument fixture " + java.util.UUID.randomUUID()
        val nodeId = "!ca11ab1e"
        val location = MeshMessage(0, 1, name, "", "@base", direct = true)
        assertFalse(radios.isApproved(name))
        check(nodeId !in radios.actionNodes.value) { "Fixture ID is already approved" }
        radios.approve(name, nodeId)
        try {
            MeshAutoResponder.offer(context, location, reply = null, rawNodeId = nodeId, shortcutId = "0$nodeId")
            assertEquals("Locate and pin require a PKI-encrypted direct message.", MeshAutoResponder.status.value)

            MeshAutoResponder.offer(context, location, reply = null, rawNodeId = nodeId, shortcutId = "8$nodeId")
            assertEquals(
                "Message from $name, but Meshtastic offered no reply action — not answered.",
                MeshAutoResponder.status.value,
            )
        } finally {
            radios.remove(name)
            radios.awaitQueued()
        }
        assertFalse(radios.isActionApproved(name, nodeId))
    }
}
