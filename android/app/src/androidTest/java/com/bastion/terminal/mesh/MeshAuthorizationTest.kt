package com.bastion.terminal.mesh

import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Test

class MeshAuthorizationTest {
    @Test fun channelActionsAreRejectedBeforeApprovalOrReplyHandling() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        for (command in listOf("@base", "+Fixture 44.14470,-114.91700")) {
            assertNotNull(MeshAutoResponder.commandIn(command))
            val dm = MeshMessage(0, 1, "Fixture node", "", command)
            MeshAutoResponder.offer(context, dm, reply = null, direct = true)
            assertEquals("Locate and pin require a sender node ID.", MeshAutoResponder.status.value)
            MeshAutoResponder.offer(context, dm.copy(channel = "LongFast"), reply = null)
            assertEquals("Locate and pin commands require a direct message.", MeshAutoResponder.status.value)
        }
    }
}
