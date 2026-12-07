package com.bastion.terminal.data

import java.io.File
import java.security.MessageDigest
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive

/** What identifies one state of a file for the hash cache: its path, size and modified time. */
internal data class FileFingerprint(val path: String, val size: Long, val modified: Long) {
    companion object {
        fun of(file: File) = FileFingerprint(file.absolutePath, file.length(), file.lastModified())
    }
}

/** Where computed SHA-256 digests are remembered, so a large PDF is hashed once, not on every open. */
internal interface HashCache {
    fun get(key: FileFingerprint): String?
    fun put(key: FileFingerprint, sha256: String)
}

/** A small in-memory cache (tests; and the layer in front of the stored one). */
internal class MemoryHashCache(private val max: Int = 32) : HashCache {
    private val map = object : LinkedHashMap<FileFingerprint, String>(16, .75f, true) {
        override fun removeEldestEntry(eldest: MutableMap.MutableEntry<FileFingerprint, String>) = size > max
    }

    @Synchronized override fun get(key: FileFingerprint) = map[key]
    @Synchronized override fun put(key: FileFingerprint, sha256: String) { map[key] = sha256 }
}

/** The result of checking a file against the digest its passage was indexed from. */
internal sealed interface CopyCheck {
    /** Same bytes as indexed, as long as the file still has this [fingerprint]. */
    data class Matches(val fingerprint: FileFingerprint) : CopyCheck
    /** A different file (another edition, a damaged copy): the recorded boxes cannot be used on it. */
    data object Differs : CopyCheck
    /** The file could not be read, or changed while it was being read. */
    data object Unreadable : CopyCheck
}

/** SHA-256 of whole files, off the main thread, with progress and cancellation, remembered by [FileFingerprint]. */
internal object PageHashes {
    private const val BUFFER = 256 * 1024

    /**
     * The file's SHA-256 (lowercase hex), from [cache] when this exact path, size and modified time was hashed before.
     * [progress] gets the fraction read so far (0 to 1). Cancelling the calling coroutine stops the read. Null when
     * the file cannot be read or changed while it was read.
     */
    suspend fun sha256(file: File, cache: HashCache, progress: (Float) -> Unit = {}): Pair<FileFingerprint, String>? {
        val key = FileFingerprint.of(file)
        if (!file.isFile) return null
        cache.get(key)?.let { return key to it }
        val sha = MessageDigest.getInstance("SHA-256")
        var read = 0L
        var reported = -1
        try {
            file.inputStream().use { input ->
                val buf = ByteArray(BUFFER)
                while (true) {
                    currentCoroutineContext().ensureActive()
                    val n = input.read(buf)
                    if (n < 0) break
                    sha.update(buf, 0, n)
                    read += n
                    // At most 200 updates for any size of file.
                    val step = (read * 200 / key.size.coerceAtLeast(1)).toInt().coerceAtMost(200)
                    if (step != reported) {
                        reported = step
                        progress(step / 200f)
                    }
                }
            }
        } catch (_: java.io.IOException) {
            return null
        }
        // A file replaced or still being copied while it was read gives a digest of nothing that exists.
        if (read != key.size || FileFingerprint.of(file) != key) return null
        val hex = sha.digest().joinToString("") { "%02x".format(it) }
        cache.put(key, hex)
        return key to hex
    }

    /** Checks [file] against [expected] (the indexed digest). */
    suspend fun check(file: File, expected: String, cache: HashCache, progress: (Float) -> Unit = {}): CopyCheck {
        val (key, digest) = sha256(file, cache, progress) ?: return CopyCheck.Unreadable
        return if (digest.equals(expected, ignoreCase = true)) CopyCheck.Matches(key) else CopyCheck.Differs
    }

    /** Whether a [CopyCheck.Matches] still holds: the file has not changed since it was checked. */
    fun stillMatches(file: File, check: CopyCheck?): Boolean =
        check is CopyCheck.Matches && FileFingerprint.of(file) == check.fingerprint
}
