package com.bastion.terminal.mesh.pod

/**
 * Meshtastic's client-API stream framing, the same on USB serial and TCP (gap plan 3.2;
 * https://meshtastic.org/docs/development/device/client-api/): `0x94 0xC3`, the payload length as 2 bytes big-endian,
 * then one protobuf (`ToRadio` phone -> radio, `FromRadio` radio -> phone).
 *
 * Pure Kotlin, no Android, so it is tested on the JVM (`FrameCodecTest`). The payload is opaque here: decoding the
 * protobuf is the client's job.
 */
object FrameCodec {
    const val START1: Int = 0x94
    const val START2: Int = 0xC3
    const val HEADER: Int = 4

    /** Meshtastic's `MAX_TO_FROM_RADIO_SIZE`: a longer length means a corrupt stream. */
    const val MAX_PAYLOAD: Int = 512

    /** One frame for [payload]; refuses anything the radio would treat as corruption. */
    fun encode(payload: ByteArray): ByteArray {
        require(payload.size <= MAX_PAYLOAD) { "payload ${payload.size} > $MAX_PAYLOAD bytes" }
        val out = ByteArray(HEADER + payload.size)
        out[0] = START1.toByte()
        out[1] = START2.toByte()
        out[2] = (payload.size ushr 8).toByte()
        out[3] = payload.size.toByte()
        payload.copyInto(out, HEADER)
        return out
    }
}

/**
 * Turns the radio's byte stream into payloads, however the bytes are split across reads.
 *
 * Bytes outside a frame are the radio's own debug console text: they are dropped, never parsed, never kept and never
 * logged (only counted in [droppedBytes]). A length over [FrameCodec.MAX_PAYLOAD] is corruption: the header is dropped
 * and the search for `0x94` starts again with the next byte, like Meshtastic's own clients.
 */
class FrameDecoder {
    private enum class State { START1, START2, LEN_HI, LEN_LO, PAYLOAD }

    private var state = State.START1
    private var lenHi = 0
    private var payload = ByteArray(0)
    private var filled = 0

    /** Bytes thrown away as debug text or corrupt headers. A count only: their content is never kept. */
    var droppedBytes: Long = 0
        private set

    /** Corrupt headers seen (length over the limit). */
    var corruptHeaders: Int = 0
        private set

    /** Feeds [len] bytes from [bytes] at [off]; returns every payload completed by them, in order. */
    fun feed(bytes: ByteArray, off: Int = 0, len: Int = bytes.size - off): List<ByteArray> {
        require(off >= 0 && len >= 0 && off + len <= bytes.size) { "bad range" }
        var out: MutableList<ByteArray>? = null
        for (i in off until off + len) {
            val b = bytes[i].toInt() and 0xFF
            when (state) {
                State.START1 -> if (b == FrameCodec.START1) state = State.START2 else droppedBytes++
                State.START2 -> when (b) {
                    FrameCodec.START2 -> state = State.LEN_HI
                    // 0x94 0x94 0xC3: the first 0x94 was debug text, the second starts the frame.
                    FrameCodec.START1 -> droppedBytes++
                    else -> { droppedBytes += 2; state = State.START1 }
                }
                State.LEN_HI -> { lenHi = b; state = State.LEN_LO }
                State.LEN_LO -> {
                    val n = (lenHi shl 8) or b
                    if (n > FrameCodec.MAX_PAYLOAD) {
                        corruptHeaders++
                        droppedBytes += FrameCodec.HEADER
                        state = State.START1
                    } else if (n == 0) {
                        (out ?: mutableListOf<ByteArray>().also { out = it }).add(ByteArray(0))
                        state = State.START1
                    } else {
                        payload = ByteArray(n)
                        filled = 0
                        state = State.PAYLOAD
                    }
                }
                State.PAYLOAD -> {
                    payload[filled++] = b.toByte()
                    if (filled == payload.size) {
                        (out ?: mutableListOf<ByteArray>().also { out = it }).add(payload)
                        payload = ByteArray(0)
                        state = State.START1
                    }
                }
            }
        }
        return out ?: emptyList()
    }

    /** Forgets a half-read frame (after the link drops and reconnects). */
    fun reset() {
        state = State.START1
        payload = ByteArray(0)
        filled = 0
    }
}
