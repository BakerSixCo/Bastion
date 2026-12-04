package com.bastion.terminal.data

import com.bastion.terminal.ai.SourceTier
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Library rebuild step 5: superseded kit editions leave the library; nothing else does. */
class KitRetiredTest {
    private val a = "a".repeat(64)
    private val b = "0123456789abcdef".repeat(4)

    @Test fun onlyWellFormedHashesAreRead() {
        val json = """{"retired": [
            {"sha256": "$a", "file": "docs/old.pdf"},
            {"sha256": "${b.uppercase()}"},
            {"sha256": "not-a-hash"}, {"sha256": "${a.dropLast(1)}"}, {"file": "docs/no-hash.pdf"}, "loose string"
        ]}"""
        assertEquals(setOf(a, b), KitRetired.parse(json))
        assertEquals(emptySet<String>(), KitRetired.parse("""{"about": "nothing listed"}"""))
    }

    @Test fun onlyDocumentsTheKitPutInADocsFolderAreRemovable() {
        assertTrue(KitRetired.fromKit("From BASTION's docs folder · PDF text layer extracted · 2026-11-22"))
        assertTrue(KitRetired.fromKit(SourceTier.REFERENCE_DOCS_PROVENANCE + " · Markdown · 2026-11-26"))
        assertFalse("a note", KitRetired.fromKit(LibraryStore.NOTE_PROVENANCE))
        assertFalse("the user's own import", KitRetired.fromKit("Imported via file picker · 2026-11-21"))
        assertFalse("a PDF from a ZIM bundle", KitRetired.fromKit("From “Post-disaster library” (zimgit-post-disaster_en_2024-05.zim) · PDF"))
    }

    @Test fun theLibraryRemovesOnlyListedKitDocumentsAfterImporting() {
        val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
            .resolve("java/com/bastion/terminal/data/LibraryStore.kt").readText()
        assertTrue("hash and kit provenance both required", "c.getString(1) in retired && KitRetired.fromKit(c.getString(2))" in src)
        assertTrue("after the docs-folder import", src.indexOf("KitRetired.parse") > src.indexOf("indexBytes(f.readBytes()"))
    }
}
