# Chunk-tables report

Skipped on base `d7c7fc0`. The task’s file scope does not contain the production consumers that would need to index a table heading and header alongside a noncontiguous row. A current-schema library also needs a reindex trigger to see the new passage format.

## Evidence

- The actual chunker and its return type are in `data/Retrieval.kt`. A chunk exposes start, end and an optional heading. A contiguous slice long enough to include the header with a late row can exceed the 1,000-character ceiling and include every intervening row.
- `LibraryStore.insertChunks` puts `text.substring(ch.start, ch.end).trim()` into the FTS content. Copying a column label into heading metadata alone would leave the label out of the indexed content. The ZIM text path in `ai/Retriever.kt` uses the same contiguous substring contract.
- `LibraryStore` uses DB version 3. Its original-text backfill runs for databases older than version 2. Version 3 opens skip that backfill, and reimporting an identical file is deduplicated by SHA-256.
- `DocExtract.normalizePdf` collapses horizontal whitespace. Some PDF tables therefore reach the chunker with their column alignment already gone. A delimiter-aware rule can handle clear Markdown tables, but an extracted PDF row needs reliable layout information before alignment is usable. Existing grounding also detects tables from multiple numeric-heavy lines, so one-row output needs explicit guardrail verification.

The smallest in-scope revision to the task would name `LibraryStore.kt` for a projected table body and transactional reindex, and `Retriever.kt` if table-aware ZIM passages are required. That would allow the existing passage ceiling, original files, pack IDs and existing retrieval assertions to be preserved while testing the new passages.

## Verification

- **Code-reviewed on PC.** Traced the chunk result to both consumers, the FTS insertion, the schema version and the upgrade checks.
- **Compile, run and correctness untested.** No implementation or eval case was committed. No before/after passage lengths or retrieval results were measured. Both existing emulator evals remain to be run when the required files are in scope.
