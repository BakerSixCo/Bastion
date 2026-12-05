package com.bastion.terminal.mesh.pod

import com.bastion.terminal.mesh.MeshBridge
import okio.ByteString.Companion.toByteString
import org.meshtastic.proto.Data
import org.meshtastic.proto.FromRadio
import org.meshtastic.proto.Heartbeat
import org.meshtastic.proto.MeshPacket
import org.meshtastic.proto.PortNum
import org.meshtastic.proto.Routing
import org.meshtastic.proto.ToRadio
import org.meshtastic.proto.User
import java.io.IOException
import kotlin.random.Random

/**
 * BASTION's client for the pod radio: Meshtastic's client API over a [PodTransport] (gap plan 3.2; owner 2026-11-30
 * "Approve all five": the USB pod with Meshtastic's client API is the standard mesh path). Messages are Meshtastic's
 * own protobufs (`org.meshtastic:protobufs`), never hand-built bytes.
 *
 * What it gives that the share bridge cannot: the sender's node number and public key, and delivery state.
 *
 * This is transport only. **What may be sent is decided by the caller under the radio rules** (CLAUDE.md: approved
 * card text, fixed notices, NAV lines, or text the user typed and tapped Send on; never AI-written text), and one whole
 * message within [MeshBridge.MAX_BYTES], never split. Message text and keys are never logged.
 *
 * Blocking and single-threaded by design (JVM-tested with a fake transport and live against the PC simulator);
 * the service runs it on one IO thread.
 */
class PodClient(
    private val transport: PodTransport,
    private val nextId: () -> Int = { Random.nextInt(1, Int.MAX_VALUE) },
) {
    /** A node the pod knows. [publicKey] is what `mesh-auth-1` will trust instead of display names. */
    data class Node(val num: Int, val id: String, val longName: String, val shortName: String, val publicKey: ByteArray?) {
        override fun equals(other: Any?) = other is Node && other.num == num && other.id == id && other.longName == longName &&
            other.shortName == shortName && (other.publicKey?.contentEquals(publicKey) ?: (publicKey == null))
        override fun hashCode() = num
    }

    data class Received(val from: Int, val to: Int, val channel: Int, val text: String, val packetId: Int, val rxTime: Int?,
                        val snr: Float, val rssi: Int?) {
        val direct: Boolean get() = to != BROADCAST
    }

    /**
     * Honest delivery states. [RELAYED] means another radio repeated it ("heard by the mesh"), which is all a channel
     * message can ever show; only [DELIVERED] means the addressee's own radio acknowledged a direct message.
     */
    enum class Delivery(val label: String) {
        SENDING("handed to the radio"),
        QUEUED("waiting to send"),
        RELAYED("heard by the mesh"),
        DELIVERED("delivered"),
        FAILED("not sent"),
    }

    data class Outgoing(val packetId: Int, val to: Int, val channel: Int, val state: Delivery, val error: String? = null)

    sealed interface Event {
        data class Message(val message: Received) : Event
        data class Delivery(val outgoing: Outgoing) : Event
        data class NodeSeen(val node: Node) : Event
        /** The radio restarted: call [resync]. */
        data object Rebooted : Event
    }

    private val reader = FrameReader(transport)
    private val nodeMap = LinkedHashMap<Int, Node>()
    private val sent = LinkedHashMap<Int, Outgoing>()

    var myNodeNum: Int? = null
        private set
    var connected: Boolean = false
        private set
    val nodes: Map<Int, Node> get() = nodeMap
    val outgoing: Map<Int, Outgoing> get() = sent

    /**
     * Opens the link and runs Meshtastic's start (see [resync]). Returns false if the radio does not finish within
     * [timeoutMs].
     */
    @Throws(IOException::class)
    fun connect(timeoutMs: Long = 15_000): Boolean {
        transport.open()
        return resync(timeoutMs)
    }

    /**
     * Meshtastic's start on an open link: `want_config_id`, then the radio's state (its node number, the nodes it
     * knows, channels, config) until `config_complete_id`. Also the answer to [Event.Rebooted]. Packets that arrive
     * meanwhile are kept as events for the next [poll].
     */
    @Throws(IOException::class)
    fun resync(timeoutMs: Long = 15_000): Boolean {
        reader.reset()
        connected = false
        val configId = nextId()
        send(ToRadio.Builder().want_config_id(configId).build())
        val deadline = System.nanoTime() + timeoutMs * 1_000_000
        while (System.nanoTime() < deadline) {
            val payload = reader.next(500) ?: continue
            val msg = decode(payload) ?: continue
            if (msg.config_complete_id == configId) { connected = myNodeNum != null; return connected }
            pending += handle(msg)
        }
        return false
    }

    private val pending = ArrayList<Event>()

    /** Waits up to [timeoutMs] for the radio and returns what happened (empty when quiet). */
    @Throws(IOException::class)
    fun poll(timeoutMs: Int): List<Event> {
        if (pending.isNotEmpty()) return pending.toList().also { pending.clear() }
        val payload = reader.next(timeoutMs) ?: return emptyList()
        return decode(payload)?.let(::handle).orEmpty()
    }

    /**
     * Sends one text message. [to] is a node number, or [BROADCAST] for the channel. Returns the packet id whose
     * [Outgoing] state then moves through [Delivery]. Refuses text over [MeshBridge.MAX_BYTES] (never split or cut).
     */
    @Throws(IOException::class)
    fun sendText(text: String, to: Int = BROADCAST, channel: Int = 0): Int {
        check(connected) { "pod not connected" }
        val bytes = text.toByteArray(Charsets.UTF_8)
        require(bytes.isNotEmpty()) { "empty message" }
        require(bytes.size <= MeshBridge.MAX_BYTES) { "message is ${bytes.size} bytes; the limit is ${MeshBridge.MAX_BYTES}" }
        val id = nextId()
        val packet = MeshPacket.Builder()
            .to(to)
            .channel(channel)
            .id(id)
            .want_ack(true)
            .decoded(Data.Builder().portnum(PortNum.TEXT_MESSAGE_APP).payload(bytes.toByteString()).build())
            .build()
        sent[id] = Outgoing(id, to, channel, Delivery.SENDING)
        send(ToRadio.Builder().packet(packet).build())
        return id
    }

    /** Keeps the serial link alive (Meshtastic drops a silent client); send every few minutes. */
    @Throws(IOException::class)
    fun heartbeat() = send(ToRadio.Builder().heartbeat(Heartbeat.Builder().nonce(nextId()).build()).build())

    fun close() {
        connected = false
        runCatching { transport.close() }
    }

    private fun send(msg: ToRadio) = reader.send(ToRadio.ADAPTER.encode(msg))

    /** A payload that is not a valid FromRadio is dropped (counted by nothing, logged nowhere). */
    private fun decode(payload: ByteArray): FromRadio? = runCatching { FromRadio.ADAPTER.decode(payload) }.getOrNull()

    private fun handle(msg: FromRadio): List<Event> {
        msg.my_info?.let { myNodeNum = it.my_node_num }
        msg.node_info?.let { info -> info.user?.let { return listOf(Event.NodeSeen(remember(info.num, it))) } }
        if (msg.rebooted == true) { connected = false; return listOf(Event.Rebooted) }
        msg.queueStatus?.let { q ->
            val o = sent[q.mesh_packet_id] ?: return emptyList()
            if (o.state != Delivery.SENDING) return emptyList()
            return listOf(update(o, if (q.res == 0) Delivery.QUEUED else Delivery.FAILED, if (q.res == 0) null else "the radio's queue is full"))
        }
        val packet = msg.packet ?: return emptyList()
        val data = packet.decoded ?: return emptyList() // encrypted for someone else: nothing to read
        return when (data.portnum) {
            PortNum.TEXT_MESSAGE_APP -> listOf(Event.Message(Received(packet.from, packet.to, packet.channel,
                data.payload.utf8(), packet.id, packet.rx_time, packet.rx_snr, packet.rx_rssi)))
            PortNum.ROUTING_APP -> routing(packet, data)
            PortNum.NODEINFO_APP -> runCatching { User.ADAPTER.decode(data.payload) }.getOrNull()
                ?.let { listOf(Event.NodeSeen(remember(packet.from, it))) }.orEmpty()
            else -> emptyList()
        }
    }

    /** An acknowledgement (or failure) for one of our packets. */
    private fun routing(packet: MeshPacket, data: Data): List<Event> {
        val o = sent[data.request_id] ?: return emptyList()
        val routing = runCatching { Routing.ADAPTER.decode(data.payload) }.getOrNull() ?: return emptyList()
        val error = routing.error_reason
        if (error != null && error != Routing.Error.NONE) return listOf(update(o, Delivery.FAILED, error.name.lowercase().replace('_', ' ')))
        // From the addressee itself: delivered. From our own radio or a relay: only heard by the mesh.
        val state = if (o.to != BROADCAST && packet.from == o.to) Delivery.DELIVERED else Delivery.RELAYED
        if (o.state == Delivery.DELIVERED || o.state == state) return emptyList()
        return listOf(update(o, state, null))
    }

    private fun update(o: Outgoing, state: Delivery, error: String?): Event {
        val n = o.copy(state = state, error = error)
        sent[o.packetId] = n
        return Event.Delivery(n)
    }

    private fun remember(num: Int, user: User): Node {
        val node = Node(num, user.id, user.long_name, user.short_name, user.public_key.takeIf { it.size > 0 }?.toByteArray())
        nodeMap[num] = node
        return node
    }

    companion object {
        /** Meshtastic's broadcast address (0xFFFFFFFF). */
        const val BROADCAST: Int = -1
    }
}
