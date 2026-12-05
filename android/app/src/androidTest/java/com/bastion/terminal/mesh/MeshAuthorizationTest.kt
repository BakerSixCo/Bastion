package com.bastion.terminal.mesh

import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Test

class MeshAuthorizationTest {
    @Test fun channelActionsAreRejectedBeforeApprovalOrReplyHandling() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        for (command in listOf("@base", "+Fixture 0,0")) {
            val message = MeshMessage(0, 1, "Fixture node", "LongFast", command)
            MeshAutoResponder.offer(context, message, reply = null)
            assertEquals("Locate and pin commands require a direct message.", MeshAutoResponder.status.value)
        }
    }
}
