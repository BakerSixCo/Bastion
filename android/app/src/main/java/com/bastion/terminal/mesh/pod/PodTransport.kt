package com.bastion.terminal.mesh.pod

import java.io.Closeable
import java.io.IOException

/**
 * The byte link to the pod radio (gap plan 3.5; owner 2026-11-30 "Approve all five": a second radio on USB driven
 * through Meshtastic's client API). The real one is USB serial; JVM tests use a fake. No network: a TCP transport to the
 * PC simulator exists only in test sources, never in an APK (`NetworkGuardTest`).
 *
 * Shaped like usb-serial-for-android's `UsbSerialPort` (blocking read with a timeout, blocking write), so the USB one
 * is a thin wrapper.
 */
interface PodTransport : Closeable {
    /** Shown to the user: "USB" for the real pod. */
    val label: String

    /** Opens the link. Throws [IOException] with a plain reason when it cannot. */
    @Throws(IOException::class)
    fun open()

    /**
     * Blocks up to [timeoutMs] for bytes, copies them into [buf] and returns how many; 0 when none came in time.
     * Throws [IOException] when the link is gone (unplugged).
     */
    @Throws(IOException::class)
    fun read(buf: ByteArray, timeoutMs: Int): Int

    @Throws(IOException::class)
    fun write(bytes: ByteArray)
}

/** Reads whole payloads from a [PodTransport]: the transport's reads, split anyhow, through one [FrameDecoder]. */
class FrameReader(private val transport: PodTransport, private val decoder: FrameDecoder = FrameDecoder()) {
    private val buf = ByteArray(1024)
    private val ready = ArrayDeque<ByteArray>()

    /** The next payload, or null when none completed within [timeoutMs] (checked per read, not as a total). */
    @Throws(IOException::class)
    fun next(timeoutMs: Int): ByteArray? {
        ready.removeFirstOrNull()?.let { return it }
        val n = transport.read(buf, timeoutMs)
        if (n > 0) ready.addAll(decoder.feed(buf, 0, n))
        return ready.removeFirstOrNull()
    }

    /** Sends one payload as one frame. */
    @Throws(IOException::class)
    fun send(payload: ByteArray) = transport.write(FrameCodec.encode(payload))

    val droppedBytes: Long get() = decoder.droppedBytes

    /** Forgets half-read and unread frames (a new start on the link). */
    fun reset() {
        ready.clear()
        decoder.reset()
    }
}
