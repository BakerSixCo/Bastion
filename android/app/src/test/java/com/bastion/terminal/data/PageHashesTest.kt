package com.bastion.terminal.data

import java.io.File
import java.security.MessageDigest
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test

/** The copy check behind the highlight: SHA-256 with progress and cancel, cached by path, size and modified time. */
class PageHashesTest {
    private fun temp(bytes: ByteArray) = File.createTempFile("page-hash-", ".pdf").apply {
        deleteOnExit()
        writeBytes(bytes)
    }

    private fun sha(bytes: ByteArray) = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    /** Counts real reads, so a cache hit can be told from a second hash. */
    private class CountingCache : HashCache {
        val inner = MemoryHashCache()
        var puts = 0
        override fun get(key: FileFingerprint) = inner.get(key)
        override fun put(key: FileFingerprint, sha256: String) { puts++; inner.put(key, sha256) }
    }

    @Test fun matchesTheIndexedDigestAndDiffersFromAnother() = runBlocking {
        val bytes = ByteArray(700_000) { (it * 31).toByte() }
        val file = temp(bytes)
        val cache = MemoryHashCache()
        val ok = PageHashes.check(file, sha(bytes).uppercase(), cache)
        assertTrue(ok is CopyCheck.Matches)
        assertTrue(PageHashes.stillMatches(file, ok))
        assertEquals(CopyCheck.Differs, PageHashes.check(file, "0".repeat(64), cache))
        assertFalse(PageHashes.stillMatches(file, CopyCheck.Differs))
        assertFalse(PageHashes.stillMatches(file, null))
    }

    @Test fun aLargeFileIsHashedOnceUntilItChanges() = runBlocking {
        val bytes = ByteArray(1_000_000) { it.toByte() }
        val file = temp(bytes)
        val cache = CountingCache()
        repeat(3) { assertTrue(PageHashes.check(file, sha(bytes), cache) is CopyCheck.Matches) }
        assertEquals("hashed once, then served from the cache", 1, cache.puts)
        // Another file at the same size but a new modified time is hashed again, and no longer matches.
        val other = bytes.copyOf().also { it[0] = 99 }
        file.writeBytes(other)
        file.setLastModified(file.lastModified() + 5_000)
        assertEquals(CopyCheck.Differs, PageHashes.check(file, sha(bytes), cache))
        assertEquals(2, cache.puts)
    }

    @Test fun aCheckStopsHoldingWhenTheFileChangesAfterwards() = runBlocking {
        val bytes = ByteArray(10_000) { 7 }
        val file = temp(bytes)
        val ok = PageHashes.check(file, sha(bytes), MemoryHashCache())
        assertTrue(PageHashes.stillMatches(file, ok))
        file.appendBytes(byteArrayOf(1))
        assertFalse(PageHashes.stillMatches(file, ok))
    }

    @Test fun progressRisesToOneAndAMissingFileIsUnreadable() = runBlocking {
        val bytes = ByteArray(3_000_000) { 1 }
        val seen = ArrayList<Float>()
        PageHashes.check(temp(bytes), sha(bytes), MemoryHashCache()) { seen += it }
        assertTrue(seen.size in 2..201)
        assertEquals(seen.sorted(), seen)
        assertEquals(1f, seen.last())
        assertEquals(CopyCheck.Unreadable, PageHashes.check(File("does-not-exist.pdf"), sha(bytes), MemoryHashCache()))
    }

    @Test fun cancellingStopsTheReadAndCachesNothing() = runBlocking {
        val bytes = ByteArray(4_000_000) { 3 }
        val file = temp(bytes)
        val cache = CountingCache()
        val job = Job()
        try {
            withContext(job) {
                PageHashes.sha256(file, cache) { if (it > 0.1f) job.cancel() }
            }
            fail("expected cancellation")
        } catch (_: CancellationException) {
        }
        assertEquals(0, cache.puts)
        assertNull(cache.get(FileFingerprint.of(file)))
    }
}
