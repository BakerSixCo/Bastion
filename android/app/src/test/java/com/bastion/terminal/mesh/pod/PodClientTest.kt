package com.bastion.terminal.mesh.pod

import com.bastion.terminal.mesh.pod.PodClient.Delivery
import com.bastion.terminal.mesh.pod.PodClient.Event
import okio.ByteString.Companion.toByteString
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import org.meshtastic.proto.Data
import org.meshtastic.proto.FromRadio
import org.meshtastic.proto.MeshPacket
import org.meshtastic.proto.MyNodeInfo
import org.meshtastic.proto.NodeInfo
import org.meshtastic.proto.PortNum
import org.meshtastic.proto.QueueStatus
import org.meshtastic.proto.Routing
import org.meshtastic.proto.ToRadio
import org.meshtastic.proto.User

/** The pod client against recorded-style radio streams (gap plan 3.5). Simulated radio: no RF, no USB. */
class PodClientTest {
    private val me = 0x0A0A0A0A
    private val friend = 0x0B0B0B0B
    private val configId = 4242
    private val packetId = 777

    private fun frame(msg: FromRadio) = FrameCodec.encode(FromRadio.ADAPTER.encode(msg))
    private fun from(b: FromRadio.Builder.() -> Unit) = frame(FromRadio.Builder().apply(b).build())

    private val handshake: List<ByteArray> = listOf(
        "boot log line\r\n".toByteArray(),
        from { my_info(MyNodeInfo.Builder().my_node_num(me).build()) },
        from {
            node_info(NodeInfo.Builder().num(friend).user(User.Builder().id("!0b0b0b0b").long_name("Sim B").short_name("SB")
                .public_key(ByteArray(32) { it.toByte() }.toByteString()).build()).build())
        },
        from { config_complete_id(configId) },
    )

    private fun packet(fromNode: Int, to: Int, data: Data, id: Int = 1) =
        from { packet(MeshPacket.Builder().from(fromNode).to(to).id(id).decoded(data).build()) }

    private fun ack(fromNode: Int, error: Routing.Error = Routing.Error.NONE) = packet(fromNode, me,
        Data.Builder().portnum(PortNum.ROUTING_APP).request_id(packetId)
            .payload(Routing.ADAPTER.encode(Routing.Builder().error_reason(error).build()).toByteString()).build())

    private fun client(vararg after: ByteArray): Pair<PodClient, FakeTransport> {
        val t = FakeTransport(handshake + after.toList())
        val ids = ArrayDeque(listOf(configId, packetId, 999))
        return PodClient(t) { ids.removeFirst() } to t
    }

    private fun written(t: FakeTransport): List<ToRadio> {
        val d = FrameDecoder()
        return d.feed(t.written.toByteArray()).map { ToRadio.ADAPTER.decode(it) }
    }

    private fun PodClient.drain(): List<Event> = buildList { repeat(10) { addAll(poll(1)) } }

    @Test
    fun handshakeLearnsOurNodeAndTheirKey() {
        val (c, t) = client()
        assertTrue(c.connect())
        assertEquals(me, c.myNodeNum)
        assertEquals(configId, written(t).single().want_config_id)
        val b = c.nodes.getValue(friend)
        assertEquals("Sim B", b.longName)
        assertArrayEquals(ByteArray(32) { it.toByte() }, b.publicKey)
        assertTrue("the node seen during the start is reported", c.poll(1).any { it is Event.NodeSeen })
    }

    @Test
    fun noConfigCompleteMeansNotConnected() {
        val t = FakeTransport(handshake.dropLast(1))
        assertFalse(PodClient(t) { configId }.connect(timeoutMs = 50))
    }

    @Test
    fun aDirectMessageIsDeliveredOnlyWhenTheAddresseeAcks() {
        val (c, t) = client(
            from { queueStatus(QueueStatus.Builder().res(0).mesh_packet_id(packetId).build()) },
            ack(me),        // our own radio heard a relay: not delivered yet
            ack(friend),    // the addressee's radio acknowledged
        )
        assertTrue(c.connect())
        assertEquals(packetId, c.sendText("Meet at the trailhead", to = friend))
        val p = written(t).last().packet!!
        assertEquals(friend, p.to)
        assertTrue(p.want_ack)
        assertEquals(PortNum.TEXT_MESSAGE_APP, p.decoded!!.portnum)
        assertEquals("Meet at the trailhead", p.decoded!!.payload.utf8())
        val states = c.drain().filterIsInstance<Event.Delivery>().map { it.outgoing.state }
        assertEquals(listOf(Delivery.QUEUED, Delivery.RELAYED, Delivery.DELIVERED), states)
    }

    @Test
    fun aChannelMessageIsNeverCalledDelivered() {
        val (c, _) = client(ack(me), ack(friend))
        assertTrue(c.connect())
        c.sendText("All units check in")
        val states = c.drain().filterIsInstance<Event.Delivery>().map { it.outgoing.state }
        assertEquals("heard by the mesh is all a channel message can show", listOf(Delivery.RELAYED), states)
        assertEquals("heard by the mesh", Delivery.RELAYED.label)
    }

    @Test
    fun aRoutingErrorIsAFailureWithItsReason() {
        val (c, _) = client(ack(me, Routing.Error.MAX_RETRANSMIT))
        assertTrue(c.connect())
        c.sendText("x", to = friend)
        val o = c.drain().filterIsInstance<Event.Delivery>().single().outgoing
        assertEquals(Delivery.FAILED, o.state)
        assertEquals("max retransmit", o.error)
    }

    @Test
    fun receivedTextCarriesTheSenderNodeNotADisplayName() {
        val (c, _) = client(packet(friend, PodClient.BROADCAST,
            Data.Builder().portnum(PortNum.TEXT_MESSAGE_APP).payload("?water".toByteArray().toByteString()).build(), id = 55))
        assertTrue(c.connect())
        val m = c.drain().filterIsInstance<Event.Message>().single().message
        assertEquals(friend, m.from)
        assertEquals("?water", m.text)
        assertFalse(m.direct)
    }

    @Test
    fun oneWholeMessageWithinTheLimitNeverSplit() {
        val (c, _) = client()
        assertTrue(c.connect())
        c.sendText("a".repeat(200))
        assertThrows(IllegalArgumentException::class.java) { c.sendText("a".repeat(201)) }
        // 67 three-byte characters are 201 bytes: the limit is bytes, not characters.
        assertThrows(IllegalArgumentException::class.java) { c.sendText("€".repeat(67)) }
        assertThrows(IllegalArgumentException::class.java) { c.sendText("") }
    }

    @Test
    fun aRebootAsksForANewStartAndGarbageIsIgnored() {
        val (c, _) = client(FrameCodec.encode(byteArrayOf(0x7F, 0x7F, 0x7F)), from { rebooted(true) })
        assertTrue(c.connect())
        val events = c.drain()
        assertEquals(listOf(Event.Rebooted), events.filter { it !is Event.NodeSeen })
        assertFalse(c.connected)
        assertThrows(IllegalStateException::class.java) { c.sendText("x") }
    }
}
