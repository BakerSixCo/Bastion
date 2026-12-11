package com.bastion.terminal.security

import com.bastion.terminal.device.DeviceManager
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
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
        }

        assertTrue(AppLock.deleteMediaDocs(listOf(phone, null, sd, empty)))
        for (volume in listOf(phone, sd)) {
            assertFalse(File(volume, "docs").exists())
            assertEquals("test ZIM", File(volume, "zim/reference.zim").readText())
            assertEquals("test map", File(volume, "maps/reference.bmap").readText())
        }
        assertTrue(AppLock.deleteMediaDocs(listOf(phone, sd, empty)))
    }

    @Test
    fun wipeWordingStatesWhichCompanionAndReferenceDataSurvives() {
        val ordinary = AppLock.wipeDescription(deviceOwner = false)
        assertTrue(ordinary.contains("both PINs"))
        assertTrue(ordinary.contains("Meshtastic, ATAK and Kiwix data, the AI model and offline reference files"))
        assertTrue(ordinary.contains("recoverable from flash storage"))

        val owner = AppLock.wipeDescription(deviceOwner = true)
        assertTrue(owner.contains("factory-resets this phone, erasing internal data including BASTION, Meshtastic, ATAK and Kiwix"))
        assertTrue(owner.contains("Reference files on the SD card, including ZIMs and maps, are kept"))
        assertTrue(owner.contains("If the reset fails, BASTION deletes its private data and both PINs"))
        assertTrue(owner.contains("Companion apps' data, the AI model and reference files are then kept"))
    }
}
