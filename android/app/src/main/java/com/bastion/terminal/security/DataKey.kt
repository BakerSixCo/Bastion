package com.bastion.terminal.security

import android.app.Application
import android.content.Context
import android.system.Os
import android.system.OsConstants
import com.google.crypto.tink.Aead
import com.google.crypto.tink.KeysetHandle
import com.google.crypto.tink.StreamingAead
import com.google.crypto.tink.aead.AeadConfig
import com.google.crypto.tink.aead.PredefinedAeadParameters
import com.google.crypto.tink.integration.android.AndroidKeystoreKmsClient
import com.google.crypto.tink.integration.android.AndroidKeysetManager
import com.google.crypto.tink.integration.android.SharedPrefKeysetReader
import com.google.crypto.tink.integration.android.SharedPrefKeysetWriter
import com.google.crypto.tink.streamingaead.PredefinedStreamingAeadParameters
import com.google.crypto.tink.streamingaead.StreamingAeadConfig
import net.zetetic.database.DatabaseErrorHandler
import net.zetetic.database.sqlcipher.SQLiteConnection
import net.zetetic.database.sqlcipher.SQLiteDatabase
import net.zetetic.database.sqlcipher.SQLiteDatabaseHook
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.nio.file.Files
import java.nio.file.StandardCopyOption.ATOMIC_MOVE
import java.security.KeyStore
import java.security.SecureRandom
import java.util.concurrent.Executors

/** Keys and the on-disk formats for BASTION's private stores. */
internal class DataKey private constructor(private val app: Application) {
    enum class Migration { COPY, CLEANUP, DONE }

    private class Primitives(val small: Aead, val stream: StreamingAead)

    // Held only for key setup and short filesystem operations. Long copies can finish writing temporary
    // ciphertext, but cannot publish it once the wipe starts.
    private val storage = Any()
    private var wiping = false
    private var primitives: Primitives? = null
    private val passphrase = File(app.noBackupFilesDir, "private-db-key")
    private val openDir = File(app.cacheDir, "open")
    private var cleanedCache = false

    fun <T> access(block: () -> T): T = synchronized(storage) {
        check(!wiping && !AppLock.hasPendingWipe(app)) { "BASTION is finishing a wipe" }
        block()
    }

    private fun keys(): Primitives = access {
        primitives ?: loadKeys().also { primitives = it }
    }

    private fun loadKeys(): Primitives {
        AeadConfig.register()
        StreamingAeadConfig.register()
        val prefs = app.getSharedPreferences(KEYSET_PREFS, Context.MODE_PRIVATE)
        val existing = prefs.contains(KEYSET)
        // An interrupted crypto-erase or unavailable Keystore must never silently create a replacement key.
        val master = if (existing) AndroidKeystoreKmsClient().getAead(MASTER_URI) else {
            check(!passphrase.exists()) { "The private data keyset is missing" }
            AndroidKeystoreKmsClient.getOrGenerateNewAeadKey(MASTER_URI)
        }
        val reader = SharedPrefKeysetReader(app, KEYSET, KEYSET_PREFS)
        if (!existing) {
            // Seed both entries atomically, using the encrypted writer only. AndroidKeysetManager also
            // supports cleartext keysets, which are forbidden for these stores.
            KeysetHandle.newBuilder()
                .addEntry(KeysetHandle.generateEntryFromParameters(PredefinedAeadParameters.AES256_GCM)
                    .withRandomId().makePrimary())
                .addEntry(KeysetHandle.generateEntryFromParameters(PredefinedStreamingAeadParameters.AES256_GCM_HKDF_4KB)
                    .withRandomId())
                .build()
                .write(SharedPrefKeysetWriter(app, KEYSET, KEYSET_PREFS), master)
        }
        // Reject anything that cannot be authenticated as a wrapped keyset before handing it to the manager.
        KeysetHandle.read(reader, master)
        val keyset = AndroidKeysetManager.Builder()
            .withSharedPref(app, KEYSET, KEYSET_PREFS)
            .withMasterKeyUri(MASTER_URI)
            .build().keysetHandle
        fun <P> primitive(type: Class<P>, entry: KeysetHandle.Entry): P =
            KeysetHandle.newBuilder()
                .addEntry(KeysetHandle.importKey(entry.key).withFixedId(entry.id).makePrimary())
                .build().getPrimitive(type)
        val streaming = (0 until keyset.size()).map(keyset::getAt).single { !it.isPrimary }
        return Primitives(primitive(Aead::class.java, keyset.primary), primitive(StreamingAead::class.java, streaming))
    }

    /** SQLCipher's raw-key syntax encodes all 256 random bits without passing binary NULs through SQL. */
    fun databaseKey(): ByteArray = access {
        val aead = keys().small
        val aad = "sqlcipher key".encodeToByteArray()
        val existing = passphrase.exists()
        val raw = if (existing) aead.decrypt(passphrase.readBytes(), aad) else
            ByteArray(32).also(SecureRandom()::nextBytes)
        try {
            if (!existing) publish(passphrase) { it.write(aead.encrypt(raw, aad)) }
            sqlKey(raw)
        } finally {
            raw.fill(0)
        }
    }

    fun read(file: File, purpose: String): ByteArray = keys().small.decrypt(file.readBytes(), purpose.encodeToByteArray())

    fun write(file: File, purpose: String, bytes: ByteArray) = access {
        val ciphertext = keys().small.encrypt(bytes, purpose.encodeToByteArray())
        publish(file) { it.write(ciphertext) }
    }

    fun readStream(file: File, purpose: String): InputStream {
        val stream = keys().stream
        val input = file.inputStream()
        return try {
            stream.newDecryptingStream(input, purpose.encodeToByteArray())
        } catch (e: Exception) {
            input.close()
            throw e
        }
    }

    fun writeStream(file: File, purpose: String, input: InputStream) {
        val stream = keys().stream
        publish(file) { output ->
            // Tink must close its stream to authenticate the last segment. Leave the descriptor
            // open for fsync before publishing the ciphertext.
            val sink = object : OutputStream() {
                override fun write(b: Int) = output.write(b)
                override fun write(b: ByteArray, off: Int, len: Int) = output.write(b, off, len)
            }
            stream.newEncryptingStream(sink, purpose.encodeToByteArray()).use { input.copyTo(it) }
        }
    }

    fun migrateStream(plain: File, purpose: String) {
        val encrypted = encryptedFile(plain)
        when (migrationState(plain.exists(), encrypted.exists())) {
            Migration.COPY -> plain.inputStream().use { writeStream(encrypted, purpose, it) }
            Migration.CLEANUP -> readStream(encrypted, purpose).use { input ->
                val buffer = ByteArray(DEFAULT_BUFFER_SIZE)
                while (input.read(buffer) != -1) {
                    // Authenticate the complete replacement before deleting the legacy copy.
                }
            }
            Migration.DONE -> return
        }
        Files.deleteIfExists(plain.toPath())
    }

    private fun publish(file: File, write: (FileOutputStream) -> Unit) {
        val tmp = access {
            val dir = requireNotNull(file.parentFile)
            dir.mkdirs()
            File(dir, file.name + ".pending")
        }
        try {
            FileOutputStream(tmp).use { output ->
                write(output)
                output.fd.sync()
            }
            access { publishFile(tmp, file) }
        } finally {
            tmp.delete()
        }
    }

    fun clearOpenCache() = access {
        if (!cleanedCache) {
            check(openDir.deleteRecursively()) { "Could not clear the original PDF cache" }
            File(app.cacheDir, "share/BASTION_ATAK_package.zip").delete()
            cleanedCache = true
        }
    }

    fun openCopy(file: File, purpose: String): File {
        val copy = access {
            clearOpenCache()
            openDir.mkdirs()
            File.createTempFile("original-", ".pdf", openDir)
        }
        try {
            readStream(file, purpose).use { input -> copy.outputStream().use { input.copyTo(it) } }
            access { check(copy.isFile) }
            return copy
        } catch (e: Exception) {
            copy.delete()
            throw e
        }
    }

    fun closeCopy(file: File) {
        if (file.parentFile == openDir) file.delete()
    }

    fun forget() = synchronized(storage) {
        keyStore().deleteEntry(MASTER_ALIAS)
        wiping = true
        primitives = null
        app.deleteSharedPreferences(KEYSET_PREFS)
        passphrase.delete()
    }

    companion object {
        private const val MASTER_ALIAS = "bastion-private-data"
        private const val MASTER_URI = "android-keystore://$MASTER_ALIAS"
        private const val KEYSET_PREFS = "private_data_keys"
        private const val KEYSET = "wrapped_keyset"
        private val hex = "0123456789abcdef"
        private val sqlCipher by lazy { System.loadLibrary("sqlcipher") }
        private val lock = Any()
        @Volatile private var instance: DataKey? = null

        /** Serial background I/O for the small stores and cache housekeeping. */
        val smallStoreIo = Executors.newSingleThreadExecutor()

        fun get(context: Context): DataKey =
            instance ?: synchronized(lock) {
                instance ?: DataKey(context.applicationContext as Application).also { instance = it }
            }

        private fun keyStore(): KeyStore = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }

        fun encryptedFile(plain: File): File = File(plain.path + ".enc")

        private fun publishFile(tmp: File, target: File) {
            Files.move(tmp.toPath(), target.toPath(), ATOMIC_MOVE)
            val dir = Os.open(requireNotNull(target.parentFile).path, OsConstants.O_RDONLY, 0)
            try {
                Os.fsync(dir)
            } finally {
                Os.close(dir)
            }
        }

        fun migrationState(plainExists: Boolean, encryptedExists: Boolean): Migration = when {
            !plainExists -> Migration.DONE
            encryptedExists -> Migration.CLEANUP
            else -> Migration.COPY
        }

        fun sqlKey(raw: ByteArray): ByteArray {
            require(raw.size == 32)
            return buildString(67) {
                append("x'")
                for (byte in raw) {
                    append(hex[(byte.toInt() and 0xf0) shr 4])
                    append(hex[byte.toInt() and 0x0f])
                }
                append("'")
            }.encodeToByteArray()
        }

        fun loadSqlCipher() = sqlCipher

        /**
         * Settings for every SQLCipher connection (WAL readers included), after Zetetic's performance guidance: every
         * page read from disk is decrypted and authenticated, so keep more decrypted pages in SQLite's own cache
         * (16 MB a connection instead of 2 MB), and turn off memory security, which locks and wipes every allocation
         * (the key lives in this process either way; the wipe destroys it). Found 12-10: on the emulator, library
         * search was 3.3x slower than plain SQLite without these.
         */
        val connectionHook = object : SQLiteDatabaseHook {
            override fun preKey(connection: SQLiteConnection) = Unit
            override fun postKey(connection: SQLiteConnection) {
                connection.execute("PRAGMA cipher_memory_security = OFF", null, null)
                connection.execute("PRAGMA cache_size = -16000", null, null)
            }
        }

        // SQLCipher's default corruption handler can delete a DB on failed open. Preserve it on any error.
        val preserveDatabase = DatabaseErrorHandler { _, exception -> throw exception }

        fun migrateDatabase(plain: File, encrypted: File, key: ByteArray, publish: (() -> Unit) -> Unit) {
            loadSqlCipher()
            val tmp = File(encrypted.path + ".pending")
            SQLiteDatabase.deleteDatabase(tmp)
            when (migrationState(plain.exists(), encrypted.exists())) {
                Migration.COPY -> {
                    try {
                        // ATTACH opens with the main connection's flags: without CREATE_IF_NECESSARY it cannot create
                        // the encrypted copy (ENOENT, found on the emulator 12-10). The source itself already exists.
                        val version = SQLiteDatabase.openDatabase(
                            plain.path, byteArrayOf(), null,
                            SQLiteDatabase.OPEN_READWRITE or SQLiteDatabase.CREATE_IF_NECESSARY, preserveDatabase, null,
                        ).use { source ->
                            val version = source.version
                            source.execSQL("ATTACH DATABASE ? AS encrypted KEY ?", arrayOf(tmp.path, key.decodeToString()))
                            source.rawQuery("SELECT sqlcipher_export('encrypted')", null).use {
                                check(it.moveToFirst()) { "Database export returned no result" }
                            }
                            source.execSQL("PRAGMA encrypted.user_version = $version")
                            source.execSQL("DETACH DATABASE encrypted")
                            version
                        }
                        check(databaseVersion(tmp, key) == version) { "Database export did not preserve the schema version" }
                        publish { publishFile(tmp, encrypted) }
                    } finally {
                        SQLiteDatabase.deleteDatabase(tmp)
                    }
                }
                Migration.CLEANUP -> databaseVersion(encrypted, key)
                Migration.DONE -> Unit
            }
            publish {
                if (plain.exists() || encrypted.exists()) {
                    SQLiteDatabase.deleteDatabase(plain)
                    for (suffix in listOf("", "-wal", "-shm", "-journal")) {
                        if (File(plain.path + suffix).exists()) throw IOException("Could not remove the old database")
                    }
                }
            }
        }

        private fun databaseVersion(file: File, key: ByteArray): Int =
            SQLiteDatabase.openDatabase(file.path, key, null, SQLiteDatabase.OPEN_READONLY, preserveDatabase, null)
                .use { it.version }
    }
}
