package com.bastion.terminal.mesh.pod

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException
import kotlin.random.Random

/** Meshtastic stream framing (gap plan 3.5): byte fixtures, every split point, debug text, corruption. */
class FrameCodecTest {
    private fun bytes(vararg v: Int) = ByteArray(v.size) { v[it].toByte() }
    private fun payload(n: Int, seed: Int = n) = Random(seed).nextBytes(n)

    @Test
    fun encodesTheDocumentedHeader() {
        assertArrayEquals(bytes(0x94, 0xC3, 0x00, 0x03, 1, 2, 3), FrameCodec.encode(bytes(1, 2, 3)))
        val big = FrameCodec.encode(payload(512))
        assertEquals("length 512 is 0x02 0x00", 0x02, big[2].toInt())
        assertEquals(0x00, big[3].toInt())
        assertThrows(IllegalArgumentException::class.java) { FrameCodec.encode(payload(513)) }
    }

    @Test
    fun roundTripsWhateverTheSplit() {
        val p = listOf(payload(1), payload(0), payload(200), payload(512), payload(37))
        val stream = p.fold(ByteArray(0)) { acc, x -> acc + FrameCodec.encode(x) }
        // Every single split point, then 200 random splittings into many reads.
        for (cut in 0..stream.size) {
            val d = FrameDecoder()
            val got = d.feed(stream, 0, cut) + d.feed(stream, cut, stream.size - cut)
            assertEquals("cut at $cut", p.map { it.toList() }, got.map { it.toList() })
        }
        val rnd = Random(7)
        repeat(200) {
            val d = FrameDecoder()
            val got = mutableListOf<ByteArray>()
            var i = 0
            while (i < stream.size) {
                val n = minOf(stream.size - i, 1 + rnd.nextInt(40))
                got += d.feed(stream, i, n)
                i += n
            }
            assertEquals(p.map { it.toList() }, got.map { it.toList() })
            assertEquals(0L, d.droppedBytes)
        }
    }

    @Test
    fun debugTextBetweenFramesIsDroppedNotParsed() {
        val text = "INFO | ??:??:?? 3 [Router] Lora RX ok\r\n".toByteArray()
        val p = payload(50)
        val d = FrameDecoder()
        val got = d.feed(text + FrameCodec.encode(p) + text + FrameCodec.encode(p))
        assertEquals(2, got.size)
        assertArrayEquals(p, got[1])
        assertEquals("only the text was dropped", 2L * text.size, d.droppedBytes)
    }

    @Test
    fun aStrayStartByteBeforeTheRealOneIsSkipped() {
        val p = payload(5)
        val d = FrameDecoder()
        assertArrayEquals(p, d.feed(bytes(0x94) + FrameCodec.encode(p)).single())
        assertEquals(1L, d.droppedBytes)
        val e = FrameDecoder()
        assertArrayEquals("0x94 then text then a frame", p, e.feed(bytes(0x94, 0x41) + FrameCodec.encode(p)).single())
        assertEquals(2L, e.droppedBytes)
    }

    @Test
    fun anOversizeLengthIsCorruptionAndTheNextFrameStillArrives() {
        val p = payload(9)
        val d = FrameDecoder()
        val got = d.feed(bytes(0x94, 0xC3, 0x02, 0x01) + FrameCodec.encode(p))
        assertArrayEquals(p, got.single())
        assertEquals(1, d.corruptHeaders)
        assertEquals(4L, d.droppedBytes)
    }

    @Test
    fun resetForgetsAHalfFrame() {
        val p = payload(30)
        val d = FrameDecoder()
        assertTrue(d.feed(FrameCodec.encode(p).copyOf(10)).isEmpty())
        d.reset()
        assertArrayEquals(p, d.feed(FrameCodec.encode(p)).single())
    }

    @Test
    fun theReaderGetsWholePayloadsFromATransportThatSplitsReads() {
        val a = payload(100); val b = payload(3)
        val stream = "boot\n".toByteArray() + FrameCodec.encode(a) + FrameCodec.encode(b)
        val chunks = stream.toList().chunked(7).map { it.toByteArray() }
        val t = FakeTransport(chunks, unplugAtEnd = true).apply { open() }
        val r = FrameReader(t)
        val got = mutableListOf<ByteArray>()
        val unplugged = runCatching { while (true) r.next(100)?.let(got::add) }.exceptionOrNull()
        assertTrue("an unplugged pod is an IOException, not a hang", unplugged is IOException)
        assertEquals(listOf(a.toList(), b.toList()), got.map { it.toList() })
        r.send(b)
        assertArrayEquals(FrameCodec.encode(b), t.written.toByteArray())
        assertNull("a quiet link times out with null", FrameReader(FakeTransport(emptyList()).apply { open() }).next(10))
    }
}
