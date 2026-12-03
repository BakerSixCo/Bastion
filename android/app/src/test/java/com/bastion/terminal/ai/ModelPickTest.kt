package com.bastion.terminal.ai

import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.File

/**
 * BASTION picks the AI model by the phone's memory, so nobody has to import one by hand (owner 12-02: "Can't we pick
 * the model automatically by detecting ram"). The PC setup tool copies one model by the same rule.
 */
class ModelPickTest {
    private val e2b = "gemma-4-E2B-it.litertlm" to 2_588_147_712L
    private val e4b = "gemma-4-E4B-it.litertlm" to 3_659_530_240L
    private val kit = listOf(e4b, e2b)

    private fun pick(memory: Long) = LocalAi.pick(kit, { it.second }, memory)

    @Test
    fun twelveGigabytePhoneGetsE4b() {
        // Galaxy S24+ (12 GB): /proc/meminfo MemTotal 11,350,668 kB, measured 12-02.
        assertEquals(e4b, pick(11_350_668L * 1024))
    }

    @Test
    fun eightGigabytePhoneGetsE2b() {
        assertEquals(e2b, pick(7_600_000_000L))
    }

    @Test
    fun aPhoneTooSmallForEitherGetsTheSmallest() {
        assertEquals(e2b, pick(5_600_000_000L))
    }

    @Test
    fun noModelsNoPick() {
        assertNull(LocalAi.pick(emptyList<Pair<String, Long>>(), { it.second }, 12_000_000_000L))
    }

    private fun toImport(waiting: List<Pair<String, Long>>, imported: List<Pair<String, Long>>, memory: Long) =
        LocalAi.toImport(waiting, imported, { it.second }, { it.first }, memory)

    private val s24 = 11_350_668L * 1024

    @Test
    fun theModelInTheFolderIsImportedWhenThePhoneShouldUseIt() {
        assertEquals(e4b, toImport(listOf(e4b, e2b), emptyList(), s24))
        assertEquals(e4b, toImport(listOf(e4b), listOf(e2b), s24))
    }

    @Test
    fun aModelThePhoneWouldNotUseStaysInTheFolder() {
        // S24+ 12-02: E4B imported by hand, E2B left in the folder. The next start must not import E2B.
        assertNull(toImport(listOf(e2b), listOf(e4b), s24))
        assertNull(toImport(listOf(e4b), listOf(e2b), 7_600_000_000L))
    }

    @Test
    fun aNewVersionUnderTheSameNameReplacesTheImportedOne() {
        val newE4b = e4b.first to e4b.second + 1
        assertEquals(newE4b, toImport(listOf(newE4b), listOf(e4b, e2b), s24))
    }

    private fun same(a: ByteArray, b: ByteArray) = runBlocking { LocalAi.sameContent(ByteArrayInputStream(a), ByteArrayInputStream(b)) }

    @Test
    fun byteComparisonCatchesAnyDifference() {
        val mb = 1 shl 20
        val a = ByteArray(2 * mb + 123) { (it * 31).toByte() }
        assertTrue(same(a, a.copyOf()))
        assertTrue(same(ByteArray(0), ByteArray(0)))
        assertFalse("last byte of a partial last chunk", same(a, a.copyOf().also { it[it.size - 1]++ }))
        assertFalse("first byte", same(a, a.copyOf().also { it[0]++ }))
        assertFalse("a chunk boundary", same(a, a.copyOf().also { it[mb]++ }))
        assertFalse("one longer", same(a, a.copyOf(a.size + 1)))
        assertFalse("one chunk shorter", same(a, a.copyOf(mb)))
    }

    private fun script(name: String) = sequenceOf(File("../../tools/$name"), File("../tools/$name"), File("tools/$name"))
        .first { it.isFile }.readText()

    @Test
    fun theSetupToolAndPhoneCheckUseTheSameMemoryShare() {
        for (name in listOf("provision.ps1", "phone-check.ps1")) {
            assertTrue("$name must use LocalAi.MEMORY_SHARE (${LocalAi.MEMORY_SHARE})", "\$share = ${LocalAi.MEMORY_SHARE}" in script(name))
        }
        assertTrue("provision.ps1 must copy the model to BASTION's models folder", "\$media/${LocalAi.KIT_DIR}/" in script("provision.ps1"))
    }
}
