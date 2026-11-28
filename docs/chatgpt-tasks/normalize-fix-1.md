# Task normalize-fix-1: make the canning guide searchable on the phone (branch `chatgpt/normalize-fix-1`)

**Lane A (Session 1). Priority: right after `kit-3-measure`, before `kit-coverage-1`** (that measurement should
include this fix). Gradle, `adb` and the emulator are yours; nobody else runs them.

```powershell
git fetch origin
git switch -c chatgpt/normalize-fix-1 origin/claude/hello-e9r4rq
```

Rules: `AGENTS.md`, `CLAUDE.md` (`adb install -r` + `am instrument`, **never** `connectedAndroidTest`). Stay off the
owner/Claude-only zones. Claude reviews this branch closely: it is a retrieval change.

## Why (evidence: `pdftext-parity-1`, Session 3)

On the phone, `USDA-Complete-Guide-to-Home-Canning-2015.pdf` comes out of PdfBox with U+FFFD (`�`) where the page has
spaces ("Recommended�process�time�for�Peaches…"). The FTS4 **simple** tokenizer (`chunk_fts USING fts4(content)`,
`data/LibraryStore.kt:123`) treats every code point ≥ 128 as part of a word, so the whole run is **one token**.
About **3,469 word occurrences** in the canning guide cannot be found by their own spelling. An SQLite test on the p35
caption returned **0** for `process*` and `time*`. Canning tables are life-safety content.

## Do

1. In `DocExtract.normalizePdf` (`data/DocExtract.kt:144`), map **every U+FFFD to a space** before the existing
   whitespace handling. That is the whole change: no other characters, no other files except tests.
2. JVM unit test in the existing DocExtract test class (or a new one): the p35 caption with `�` separators normalizes
   to space-separated words, and text without U+FFFD is unchanged byte for byte.
3. The phone must **re-extract** the canning guide, because the existing index holds the old text. Do it without a
   wipe: move the PDF out of the emulator's `docs/` folder, Home → Rescan (it is dropped), move it back, Home → Rescan
   (re-imported with the new code). Do **not** clear app data.
   **In the same rescan cycle, apply the kit's trim rule (owner-approved 2026-11-28): a manifest entry with a
   `trim` plan ships its trimmed PDF to the phone, never the original.** Remove
   `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` from the emulator's `docs/` folder and push
   `C:\Users\owner\StudioProjects\Bastion\tools\kit\out\HHS-Ships-Medicine-Chest-2003-kit-trim.pdf` instead. It has 406
   pages: App. C-8–C-11, the outdated 15:2 CPR competency checklist, are removed; every other page is identical. Also
   push `CISA-AUXFOG-v1.1-kit-trim.pdf` and `CISA-NIFOG-v2.02-kit-trim.pdf` from that folder (their originals are not
   on the emulator and must not be).
4. Verify on the emulator: a search for "recommended process time" now finds the canning guide; a Library search for
   "15 chest compressions" finds **nothing**, and the HHS trim is indexed;
   `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` 14/14, and `KitRetrievalEvalTest` (kit-3's set) with no case
   that was a HIT turning into a MISS.

## Done when

`docs/chatgpt-tasks/normalize-fix-1-report.md` is committed with the diff summary, the unit test, before/after search
results for the canning caption, and the three eval results.
