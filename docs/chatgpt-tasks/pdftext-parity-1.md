# Task pdftext-parity-1: extract the kit exactly as the phone does, and audit the gaps (branch `chatgpt/pdftext-parity-1`)

**Lane C (PC-light), Session 3, worktree `C:\Users\ccie5\StudioProjects\Bastion-chatgpt3`. Never run Gradle, `adb`
or the emulator.** One JVM at a time, with a capped heap (`-Xmx1g`): the PC has about 0.5 GB of RAM to spare.

```powershell
git fetch origin
git switch -c chatgpt/pdftext-parity-1 origin/claude/hello-e9r4rq
```

Rules: `AGENTS.md`, `CLAUDE.md`. No network, no `pip install`. **Do not change app code.** If the phone's extraction is
wrong, report it with evidence and Claude decides the fix. Stay off the owner/Claude-only zones.

## Why

Everything on the PC (the eval anchors in `tools/model-eval/kit-coverage-v1*.json` and `kit-questions.json`,
Session 2's search mirror, the GPU and NPU enrichment) reads `tools/kit/.textcache/`, which a PC extractor made. The
phone uses **PdfBox-Android 2.0.27.0** (`PDFTextStripper`, `data/LibraryStore.kt:144-147`) followed by
`DocExtract.normalizePdf` (`data/DocExtract.kt:144`). Nobody has checked that the two produce the same text.

**Lead to settle first (it may be a real retrieval defect):** four docs are heavily garbled in the PC cache. Count of
U+FFFD (`�`) characters: `PeaceCorps-Practical-Poultry-Raising-M0011-2015` **16,739**, `PeaceCorps-Backyard-Rabbit-
Production-R0041-2014` 6,877, `WHO-ICRC-Basic-Emergency-Care-2018` 3,521, `USDA-Complete-Guide-to-Home-Canning-2015`
3,297. In places `�` replaces the spaces between words ("Recommended�process�time"). The FTS4 **simple** tokenizer
the phone uses (`chunk_fts USING fts4(content)`, `LibraryStore.kt:123`) treats every code point ≥ 128 as part of a
word. If the phone's text has the same defect, those runs are **one unsearchable token**, so canning tables and basic
emergency care cannot be found. We need to know whether the phone is affected.

## Do

1. **A host-JVM extractor faithful to the phone.** Reuse the staging in `tools/pdfbox-text-test.py` (merged from
   `apk-pdfbox-audit-1`: `find_aar`, `find_android_jar`, `stage_library`, `javac`/`java` without Gradle) to run the
   pinned PdfBox-Android classes. Extract each PDF the way `LibraryStore.kt:144-147` does (same `PDFTextStripper`
   settings), one text per page in page order, then apply `DocExtract.normalizePdf` (port it to Python, citing
   `DocExtract.kt:133-150`, or call it). Write `C:\Users\ccie5\StudioProjects\Bastion\tools\kit\.textcache-pdfbox\<file>.txt`
   with pages separated by `\f`. Same layout as `.textcache`, so the other sessions can switch to it. The folder is
   git-ignored by `tools/kit/.gitignore`. Markdown and text kit files need no extraction; note them as identical.
2. **Audit, per document:** U+FFFD count (PC cache vs PdfBox), words glued by non-ASCII separators (a run of letters
   joined by a code point ≥ 128 that is not a letter), ligatures (`ﬁ ﬂ ﬀ ﬃ ﬄ`), hyphen variants (U+2010, U+2011,
   U+00AD soft hyphen, U+2212), pages that are empty in one and not the other, and character-level similarity per
   page. A table sorted worst-first.
3. **Settle the lead** for the four garbled docs: is the PdfBox text clean or garbled the same way? Show 3 sample
   passages side by side. If PdfBox is garbled too, show exactly which characters, and estimate how many words become
   unsearchable under the simple tokenizer. That is evidence for a `normalizePdf` fix, which Claude will make.
4. **Anchor parity:** check every `expected_phrase` in `tools/model-eval/kit-coverage-v1.json`,
   `kit-coverage-v1-holdout.json` and `kit-questions.json` against the PdfBox text of its `expected_file`, normalized
   the way the device test does (collapse whitespace, case-insensitive; `KitRetrievalEvalTest.kt:156`). List every
   anchor that fails, with the nearest PdfBox text. Do **not** edit the eval files: Claude fixes them through
   `curate_kit_coverage.py`.

## Files you may change

New files under `tools/pdftext/` (extractor, audit, tests), and your report. Nothing under `android/`. Nothing in
`tools/model-eval/`.

## Done when

`docs/chatgpt-tasks/pdftext-parity-1-report.md` is committed. It has: how to run the extractor; the per-document audit
table; a clear verdict on the four garbled docs (phone clean or phone garbled, with samples and the
unsearchable-word estimate); and the anchor-parity list. `.textcache-pdfbox/` is populated for every kit PDF.
