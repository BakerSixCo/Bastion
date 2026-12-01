package com.bastion.terminal.mesh.pod

import java.io.ByteArrayOutputStream
import java.io.IOException

/**
 * Test double for the pod link (CLAUDE.md: hardware behind small interfaces with test doubles). Hands out the queued
 * [chunks] one per read, exactly as split, then reports "unplugged" if [unplugAtEnd], else times out with 0.
 * Records everything written.
 */
class FakeTransport(chunks: List<ByteArray>, private val unplugAtEnd: Boolean = false) : PodTransport {
    override val label = "Fake"
    private val queue = ArrayDeque(chunks)
    private var pending: ByteArray? = null
    var opened = false
        private set
    val written = ByteArrayOutputStream()

    override fun open() { opened = true }

    override fun read(buf: ByteArray, timeoutMs: Int): Int {
        check(opened) { "read before open" }
        val chunk = pending ?: queue.removeFirstOrNull() ?: if (unplugAtEnd) throw IOException("unplugged") else return 0
        val n = minOf(chunk.size, buf.size)
        chunk.copyInto(buf, 0, 0, n)
        pending = if (n < chunk.size) chunk.copyOfRange(n, chunk.size) else null
        return n
    }

    override fun write(bytes: ByteArray) { check(opened); written.write(bytes) }

    override fun close() { opened = false }
}
