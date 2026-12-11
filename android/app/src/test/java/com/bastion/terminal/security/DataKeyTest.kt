package com.bastion.terminal.security

import org.junit.Assert.assertEquals
import org.junit.Test

class DataKeyTest {
    @Test
    fun migrationUsesThePlainSourceUntilAnEncryptedCopyHasBeenPublished() {
        assertEquals(DataKey.Migration.COPY, DataKey.migrationState(plainExists = true, encryptedExists = false))
        assertEquals(DataKey.Migration.CLEANUP, DataKey.migrationState(plainExists = true, encryptedExists = true))
        assertEquals(DataKey.Migration.DONE, DataKey.migrationState(plainExists = false, encryptedExists = true))
        assertEquals(DataKey.Migration.DONE, DataKey.migrationState(plainExists = false, encryptedExists = false))
    }

    @Test
    fun sqlCipherRawKeyPreservesAllThirtyTwoBytes() {
        val raw = ByteArray(32) { (it * 17).toByte() }
        assertEquals(
            "x'00112233445566778899aabbccddeeff102132435465768798a9bacbdcedfe0f'",
            DataKey.sqlKey(raw).decodeToString(),
        )
    }
}
