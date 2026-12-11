package com.bastion.terminal.security

import com.bastion.terminal.device.DeviceManager
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File

class WipePolicyTest {
    @get:Rule val temp = TemporaryFolder()

    @Test
    fun android14IsTheFirstVersionThatUsesWipeDevice() {
        assertFalse(DeviceManager.usesWipeDevice(29))
        assertFalse(DeviceManager.usesWipeDevice(33))
        assertTrue(DeviceManager.usesWipeDevice(34))
        assertTrue(DeviceManager.usesWipeDevice(37))
    }

    @Test
    fun onlyModelFilesAndTheirPreferencesAreOnTheKeepLists() {
        assertEquals(setOf("models"), AppLock.KEEP_FILE_DIRS)
        assertEquals(setOf("local_ai"), AppLock.KEEP_PREFS)
    }

    @Test
    fun everyAvailableMediaVolumeLosesItsDocsButKeepsReferenceFiles() {
        val phone = temp.newFolder("phone")
        val sd = temp.newFolder("sd")
        val empty = temp.newFolder("empty")
        for (volume in listOf(phone, sd)) {
            File(volume, "docs/reference").mkdirs()
            File(volume, "docs/reference/import.txt").writeText("test document")
            File(volume, "zim").mkdirs()
            File(volume, "zim/reference.zim").writeText("test ZIM")
            File(volume, "maps").mkdirs()
            File(volume, "maps/reference.bmap").writeText("test map")
            for (dir in listOf("speech", "embedding", "kit")) {
                File(volume, dir).mkdirs()
                File(volume, "$dir/reference").writeText(dir)
            }
        }

        assertTrue(AppLock.deleteMediaDocs(listOf(phone, null, sd, empty)))
        for (volume in listOf(phone, sd)) {
            assertFalse(File(volume, "docs").exists())
            assertEquals("test ZIM", File(volume, "zim/reference.zim").readText())
            assertEquals("test map", File(volume, "maps/reference.bmap").readText())
            for (dir in listOf("speech", "embedding", "kit")) {
                assertEquals(dir, File(volume, "$dir/reference").readText())
            }
        }
        assertTrue(AppLock.deleteMediaDocs(listOf(phone, sd, empty)))
    }

    @Test
    fun wipeWordingStatesWhichCompanionAndReferenceDataSurvives() {
        val ordinary = AppLock.wipeDescription(deviceOwner = false)
        assertTrue(ordinary.contains("both PINs"))
        assertTrue(ordinary.contains("Meshtastic, ATAK and Kiwix data"))
        assertTrue(ordinary.contains("ZIMs, maps, speech and embedding models"))
        assertTrue(ordinary.contains("the kit and the AI model"))
        assertTrue(ordinary.contains("Shared reference files are unencrypted by BASTION"))
        assertTrue(ordinary.contains("destroys the encryption key"))
        assertTrue(ordinary.contains("library, mesh inbox, casualty log, TAK files and approved radios"))
        // Crypto-erase covers the encrypted stores only; plainly deleted files keep the flash caveat (Claude 12-10).
        assertFalse(ordinary.contains("encrypted copies may still be recoverable"))
        assertTrue(ordinary.contains("deleted rather than encrypted, such as the docs folders and copies made before " +
            "encryption, may still be recoverable from flash storage"))

        val owner = AppLock.wipeDescription(deviceOwner = true)
        assertTrue(owner.contains("factory-resets this phone, erasing internal data including BASTION, Meshtastic, ATAK and Kiwix"))
        assertTrue(owner.contains("Reference files on the SD card, including ZIMs and maps, are kept"))
        assertTrue(owner.contains("If the reset fails, the BASTION-only wipe runs. $ordinary"))
    }

    @Test
    fun cryptoEraseDeletesTheKeyBeforeAnyPrivateData() {
        val calls = mutableListOf<String>()
        AppLock.cryptoErase(deleteKey = { calls += "key" }, deleteData = { calls += "data" })
        assertEquals(listOf("key", "data"), calls)
    }

    @Test
    fun failedKeyDeletionKeepsPrivateDataForTheNextAttempt() {
        val unavailable = IllegalStateException("Key unavailable")
        var deleted = false
        val error = runCatching {
            AppLock.cryptoErase(deleteKey = { throw unavailable }, deleteData = { deleted = true })
        }.exceptionOrNull()
        assertSame(unavailable, error)
        assertFalse(deleted)
    }
}
