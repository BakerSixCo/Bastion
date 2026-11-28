package com.bastion.terminal.ai

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.bastion.terminal.data.ImportResult
import com.bastion.terminal.data.LibraryStore
import com.bastion.terminal.kiwix.ZimLibrary
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class HistoricLibraryRetrievalTest {
    @Test
    fun historicPassageStaysInLibraryAndIsAnAskFallback() = runBlocking<Unit> {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val store = LibraryStore.isolated(context, "historic-filter")
        val listed = "EPA-Burn-Wise-Best-Wood-Burning-Practices-Historic.md"
        val historicText = "The lilacpocketwatch inventory entry records catalogcaseonly and archivecaseonly labels."
        val currentText = "The lilacpocketwatch appears in the current museum inventory in the brass case."
        val historic = store.importBytes(historicText.toByteArray(), listed, "Historic test fixture") as ImportResult.Ok
        val current = store.importBytes(currentText.toByteArray(), "catalog-fixture.md", "Current test fixture") as ImportResult.Ok
        val reference = store.importBytes(
            "The catalogcaseonly label identifies the item displayed in the south gallery.".toByteArray(),
            "reference-fixture.md",
            SourceTier.REFERENCE_DOCS_PROVENANCE,
        ) as ImportResult.Ok
        val query = "lilacpocketwatch"

        assertTrue(listed in checkNotNull(store.listHistoricFilenames()))
        assertTrue(store.listDocs().any { it.id == historic.doc.id })
        assertTrue(store.search(query).any { it.docId == historic.doc.id })
        assertEquals(historicText, store.docText(historic.doc.id))

        val retriever = Retriever(store, ZimLibrary.get(context))
        for (wide in listOf(0, 6)) {
            val passages = retriever.retrieve(query, wide = wide)
            assertFalse(passages.any { it.docId == historic.doc.id })
            assertTrue(passages.any { it.docId == current.doc.id })

            val fallback = retriever.retrieve("catalogcaseonly", wide = wide)
            assertEquals(listOf(reference.doc.id, historic.doc.id), fallback.map { it.docId })
            assertEquals(listOf(SourceTier.REFERENCE, SourceTier.HISTORIC), fallback.map { it.sourceTier })

            val historicOnly = retriever.retrieve("archivecaseonly", wide = wide).single()
            assertEquals(historic.doc.id, historicOnly.docId)
            assertEquals(SourceTier.HISTORIC, historicOnly.sourceTier)
        }
    }
}
