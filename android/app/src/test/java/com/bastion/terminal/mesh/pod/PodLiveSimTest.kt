package com.bastion.terminal.mesh.pod

import com.bastion.terminal.mesh.pod.PodClient.Delivery
import com.bastion.terminal.mesh.pod.PodClient.Event
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Ignore
import org.junit.Test
import java.io.IOException
import java.net.ConnectException
import java.net.InetSocketAddress
import java.net.Socket
import java.net.SocketTimeoutException

/**
 * The pod client against the PC's two simulated Meshtastic radios (`tools/meshsim`, WSL; Sim A on 127.0.0.1:4403, Sim B
 * on :4404). Same client API stream as USB serial, over TCP. **Simulated radio**: proves the protocol, not USB, power
 * or RF. Skipped (not failed) when the simulator is not running, e.g. in CI.
 *
 * Test-only network code: src/test never reaches an APK, and NetworkGuardTest scans only APK source sets.
 */
class PodLiveSimTest {
    /** Client API over TCP to a local simulator. Test sources only. */
    private class TcpTransport(private val simPort: Int) : PodTransport {
        override val label = "Simulator :$simPort"
        private var socket: Socket? = null

        override fun open() {
            // Not `Socket().apply { connect(..., port) }`: inside apply, `port` is the socket's own (0), which Windows
            // rejects with "Cannot assign requested address" (12-01).
            val s = Socket()
            s.connect(InetSocketAddress("127.0.0.1", simPort), 2_000)
            socket = s
        }

        override fun read(buf: ByteArray, timeoutMs: Int): Int {
            val s = socket ?: throw IOException("closed")
            s.soTimeout = timeoutMs.coerceAtLeast(1)
            return try {
                val n = s.getInputStream().read(buf)
                if (n < 0) throw IOException("simulator closed the link") else n
            } catch (_: SocketTimeoutException) { 0 }
        }

        override fun write(bytes: ByteArray) { (socket ?: throw IOException("closed")).getOutputStream().apply { write(bytes); flush() } }

        override fun close() { socket?.close(); socket = null }
    }

    /**
     * Connects A and B, runs [body], always closes both. Skipped when nothing listens (simulator off). No separate
     * "is it up?" probe: meshtasticd serves one client at a time, and a probe's connection reset the real one (12-01).
     */
    private fun withSims(body: (PodClient, PodClient) -> Unit) {
        val a = PodClient(TcpTransport(4403))
        val b = PodClient(TcpTransport(4404))
        try {
            val up = try { a.connect() to b.connect() } catch (_: ConnectException) { null }
            assumeTrue("simulator not running (tools/meshsim)", up != null)
            assertTrue("Sim A finished its start", up!!.first)
            assertTrue("Sim B finished its start", up.second)
            body(a, b)
        } finally {
            a.close(); b.close()
        }
    }

    @Test
    fun aChannelMessageReachesTheOtherRadioWithTheSendersNodeNumber() = withSims { a, b ->
        val text = "BASTION pod test " + System.nanoTime().toString(36)
        val id = a.sendText(text)
        var state = Delivery.SENDING
        var heard: PodClient.Received? = null
        val deadline = System.currentTimeMillis() + 60_000
        // Both: B may hear it before A's radio reports its queue state (seen 12-01).
        while (System.currentTimeMillis() < deadline && (heard == null || state == Delivery.SENDING)) {
            for (e in a.poll(250)) if (e is Event.Delivery && e.outgoing.packetId == id) state = e.outgoing.state
            for (e in b.poll(250)) if (e is Event.Message && e.message.text == text) heard = e.message
        }
        assertNotNull("B received A's channel message", heard)
        assertEquals("B knows the sender by node number, not a display name", a.myNodeNum, heard!!.from)
        assertTrue("A's radio took the message ($state)", state != Delivery.SENDING && state != Delivery.FAILED)
        assertTrue("a channel message is never 'delivered'", state != Delivery.DELIVERED)
    }

    @Ignore(
        "Simulator limit (12-01): every direct message between Sim A and Sim B fails the firmware's encryption. " +
            "Meshtastic's own CLI gets the same NAK (NO_CHANNEL) from Sim B. The acknowledged path is covered by " +
            "PodClientTest and waits for the two Wio Tracker L1 Pro radios.",
    )
    @Test
    fun aDirectMessageIsAcknowledgedByTheAddressee() = withSims { a, b ->
        val text = "BASTION pod test " + System.nanoTime().toString(36)
        val id = a.sendText(text, to = b.myNodeNum!!)
        var state = Delivery.SENDING
        val deadline = System.currentTimeMillis() + 120_000
        while (System.currentTimeMillis() < deadline && state != Delivery.DELIVERED && state != Delivery.FAILED) {
            for (e in a.poll(250)) if (e is Event.Delivery && e.outgoing.packetId == id) state = e.outgoing.state
        }
        assertEquals("acknowledged by B (${a.outgoing[id]?.error})", Delivery.DELIVERED, state)
    }
}
