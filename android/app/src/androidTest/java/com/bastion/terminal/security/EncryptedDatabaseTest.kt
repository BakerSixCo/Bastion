package com.bastion.terminal.security

import android.database.sqlite.SQLiteDatabase as PlainDatabase
import android.database.sqlite.SQLiteException
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import net.zetetic.database.sqlcipher.SQLiteDatabase
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Assert.assertThrows
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.DataInputStream
import java.io.File
import java.nio.file.Files

/** Exercises SQLCipher only on temporary fixtures. */
@RunWith(AndroidJUnit4::class)
class EncryptedDatabaseTest {
    private lateinit var dir: File
    private val key = DataKey.sqlKey(ByteArray(32) { it.toByte() })
    private val wrongKey = DataKey.sqlKey(ByteArray(32) { (it + 1).toByte() })
    private val phrase = "private compass bearing"

    @Before
    fun setUp() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        dir = Files.createTempDirectory(context.cacheDir.toPath(), "sqlcipher-test-").toFile()
        DataKey.loadSqlCipher()
    }

    @After
    fun cleanUp() {
        if (::dir.isInitialized) dir.deleteRecursively()
    }

    @Test
    fun encryptedDatabaseReopensWithFts4AndRejectsAWrongKey() {
        val db = File(dir, "library.db.enc")
        SQLiteDatabase.openOrCreateDatabase(db, key, null, DataKey.preserveDatabase).use {
            it.execSQL("CREATE VIRTUAL TABLE doc_fts USING fts4(content)")
            it.execSQL("INSERT INTO doc_fts(content) VALUES (?)", arrayOf(phrase))
        }
        val header = ByteArray(15)
        DataInputStream(db.inputStream()).use { it.readFully(header) }
        assertNotEquals("SQLite format 3", header.toString(Charsets.US_ASCII))
        assertThrows(SQLiteException::class.java) { open(db, wrongKey).close() }
        open(db).use(::assertFts)
    }

    @Test
    fun migrationPreservesIndexedTextAndVersionAfterAnInterruptedCleanup() {
        val plain = File(dir, "library.db")
        val encrypted = File(dir, "library.db.enc")
        val pending = File(dir, "library.db.enc.pending")
        PlainDatabase.openOrCreateDatabase(plain, null).use {
            it.enableWriteAheadLogging()
            it.execSQL("CREATE VIRTUAL TABLE doc_fts USING fts4(content)")
            it.execSQL("INSERT INTO doc_fts(content) VALUES (?)", arrayOf(phrase))
            it.execSQL("CREATE TABLE messages (id INTEGER PRIMARY KEY AUTOINCREMENT)")
            it.execSQL("INSERT INTO messages (id) VALUES (8)")
            it.execSQL("DELETE FROM messages")
            it.version = 3
        }
        pending.writeText("partial export")
        val stop = IllegalStateException("Interrupted after publishing the encrypted copy")
        var published = false
        val interruption = assertThrows(IllegalStateException::class.java) {
            DataKey.migrateDatabase(plain, encrypted, key) { operation ->
                operation()
                if (!published) {
                    published = true
                    throw stop
                }
            }
        }
        assertSame(stop, interruption)
        assertTrue(plain.isFile)
        assertFalse(pending.exists())
        open(encrypted).use {
            assertEquals(3, it.version)
            assertFts(it)
            it.rawQuery("SELECT seq FROM sqlite_sequence WHERE name = 'messages'", emptyArray<String>()).use { cursor ->
                assertTrue(cursor.moveToFirst())
                assertEquals(8, cursor.getInt(0))
            }
        }
        assertThrows(SQLiteException::class.java) {
            DataKey.migrateDatabase(plain, encrypted, wrongKey) { it() }
        }
        assertTrue(plain.isFile)

        DataKey.migrateDatabase(plain, encrypted, key) { it() }
        DataKey.migrateDatabase(plain, encrypted, key) { it() }
        for (suffix in listOf("", "-wal", "-shm", "-journal")) {
            assertFalse(File(plain.path + suffix).exists())
        }
        open(encrypted).use {
            assertEquals(3, it.version)
            assertFts(it)
        }
    }

    private fun open(file: File, passphrase: ByteArray = key) = SQLiteDatabase.openDatabase(
        file.path, passphrase, null, SQLiteDatabase.OPEN_READONLY, DataKey.preserveDatabase, null,
    )

    private fun assertFts(db: SQLiteDatabase) {
        db.rawQuery("SELECT content FROM doc_fts WHERE doc_fts MATCH ?", arrayOf("compass")).use {
            assertTrue(it.moveToFirst())
            assertEquals(phrase, it.getString(0))
            assertFalse(it.moveToNext())
        }
    }
}
