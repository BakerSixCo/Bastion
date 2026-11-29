# Markdown noise in the retrieval mirror

**Use the table-row change on its own.** It retains 57/59 tuning and 24/44 legacy kit hits and restores the SAME row's combined-term match. The heading sidecar retains all scored hits and contributes zero gains, and the Anchorage target stays outside the shortlist. Every configuration with the cleanup projection loses legacy case `ft03`.

## Scope and tested variants

The experiment isolates Lane C's three proposals and all four interactions. Each run uses the same 20,000-row body-candidate cap, the 700/1,000 UTF-16 chunk target and hard limit, PDF U+FFFD cleanup, and the same four lean-kit ZIMs read in place using libzim. The PC host index admits 116 cached PDFs and 27 text files, including 26 Markdown files. Two PDFs fail the mirror's extraction usability check. This controlled host index excludes imported bundle PDFs and uses host import order. Use the scores as controlled PC comparisons.

The two eval inputs are from origin commit `ad2af2e15bbd3fcb1a77f693a788ed8a123b08b0`. Both eval inputs require the exact expected library filename and the case-insensitive, whitespace-normalized phrase in the same passage from the normal shortlist. Counts for cases with no answer label are shown separately. The scoring scope is retrieval.

| Input | Git blob bytes, SHA-256 |
| --- | --- |
| `kit-coverage-v1.json` tuning | `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` |
| `kit-questions.json` | `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` |

- **Cleanup.** Run a compact searchable-text projection before chunking `.md` and `.markdown`. Remove known standalone generator comments, the structurally recognized provenance block, exact detached HTTP(S) source lines, and one-line Markdown link destinations. Retain visible labels, substantive source prose, inline bare and autolink URLs, literals, code, and unknown comments. The indexed and returned Markdown body uses the compact projection. The original document bytes, byte count, and SHA are available separately.
- **Rows.** Recognize outer-pipe rows, delimiter-backed tables, and the audit's repeated converter format. Precompute row spans in UTF-16 coordinates. If the normal sentence/space cut lands inside a fitting row, move the cut to that row's start if the chunk can advance, or to its end if within the hard limit. Oversize rows fall back to the existing split. Across the kit, 82 fitting rows were fractured before the change and zero afterward, out of 1,759 recognized fitting rows.
- **Headings.** A Markdown-only FTS4 side table carries headings by chunk id. Within the existing body OR window, an eligible body anchor has three or more characters, at least one letter, body TF above zero, and body DF at most 5% of all chunks. When the heading matches a different query term absent from the body, multiply the existing score by `1 + 0.5 * supplied / query_term_count`, where `supplied` counts those heading terms once each. The body matchinfo, eligible row ids and evidence text are shared by the baseline and heading variant. Heading-only rows have no body anchor and receive no slot.

On the actual NOAA Anchorage probe, literal body AND returns three hits without the station chunk. The standard body OR window already contains that chunk (row 481 of 6,672 matches). Heading credit moves its BM25 rank from 3,021 to 4 and its score from 4.734 to 6.312. The relative cutoff is 7.524, and three chunks from the same document already occupy the per-doc limit. The chunk remains outside the normal shortlist.

## Eval results

| Variant | Tuning | Legacy kit | Tuning gained | Tuning lost | Kit gained | Kit lost |
| --- | ---: | ---: | --- | --- | --- | --- |
| Baseline | 57/59 | 24/44 | — | — | — | — |
| Cleanup | 57/59 | 23/44 (-1) | — | — | — | ft03 |
| Rows | 57/59 | 24/44 | — | — | — | — |
| Headings | 57/59 | 24/44 | — | — | — | — |
| Cleanup + rows | 57/59 | 23/44 (-1) | — | — | — | ft03 |
| Cleanup + headings | 57/59 | 23/44 (-1) | — | — | — | ft03 |
| Rows + headings | 57/59 | 24/44 | — | — | — | — |
| All three | 57/59 | 23/44 (-1) | — | — | — | ft03 |

| Corpus | Question | Baseline support | Changed variants | Observed shortlist |
| --- | --- | --- | --- | --- |
| Legacy kit | ft03 | rank 1 · `USDA-FSIS-Meat-Food-Safety-2026.md` | Cleanup, Cleanup + rows, Cleanup + headings, All three | miss · `USDA-FSIS-Meat-Food-Safety-2026.md`, `Meshtastic-User-Guide-2026-11.md` |

Tuning unscored cases with any retrieved passage: Baseline 8/8, Cleanup 8/8, Rows 8/8, Headings 8/8, Cleanup + rows 8/8, Cleanup + headings 8/8, Rows + headings 8/8, All three 8/8.
Legacy kit unscored cases with any retrieved passage: Baseline 8/8, Cleanup 8/8, Rows 8/8, Headings 8/8, Cleanup + rows 8/8, Cleanup + headings 8/8, Rows + headings 8/8, All three 8/8.

### Why cleanup loses `ft03`

The compact projection keeps both occurrences of the expected phrase and changes the USDA document from 50 to 49 chunks. The baseline puts the occurrences in separate ordinals 2 and 3. The stronger one scores 10.914 at library BM25 rank 3 and reaches rank 1 in the final shortlist. Cleanup collects both occurrences in ordinal 2, makes it 678 UTF-16 units instead of 583 for the stronger original chunk, and shifts its body term distribution. The resulting 7.000 score places it at rank 6 and fifth among chunks from the same document. All 6,323 matching body rows fit under the 20,000 cap. The expected document remains in the shortlist with other chunks. The three-per-document selection and rare-term pass leave the surviving anchor below the library shortlist.

## Index and timing checks

| Index projection | Chunks | Indexed Markdown UTF-16 units | Idaho URL prefix | Idaho preamble | NCCIH URL prefix | SAME row AND |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 71,453 | 2,525,375 | 38 | 1 | 259 | 0 |
| Cleanup | 71,368 | 2,455,461 | 0 | 1 | 199 | 0 |
| Rows | 71,461 | 2,526,768 | 38 | 1 | 259 | 1 |
| Cleanup + rows | 71,376 | 2,456,936 | 0 | 1 | 199 | 1 |

| Variant | Tuning library median / p95 (ms) | Legacy library median / p95 (ms) |
| --- | ---: | ---: |
| Baseline | 244.8 / 622.1 | 256.4 / 1097.8 |
| Cleanup | 231.1 / 565.5 | 269.0 / 853.9 |
| Rows | 255.3 / 546.7 | 281.4 / 778.2 |
| Headings | 267.5 / 607.6 | 277.3 / 864.0 |
| Cleanup + rows | 233.9 / 538.9 | 282.7 / 872.4 |
| Cleanup + headings | 252.9 / 640.9 | 333.1 / 708.6 |
| Rows + headings | 252.5 / 712.1 | 294.8 / 699.6 |
| All three | 269.0 / 660.2 | 309.7 / 1054.2 |

All four SQLite databases pass `PRAGMA quick_check`. Non-Markdown chunk payloads match across all four indexes, including source SHA, ordinal, heading, body and UTF-16 length (digest `2f2cd6c45aa2a094dabb58295c3fc2308e81c72a0a3e142ab07f2f439083b078`). The isolated mirror fixture passed 13/13 with baseline and all three changes at the same cap.

## Kotlin implementation points

Line numbers refer to `ad2af2e` under `android/app/src/main/java/com/bastion/terminal/data/`.

- **Cleanup.** At `LibraryStore.kt:144–156`, give `insertChunks` the source filename and project `.md` and `.markdown` before passing text to `Chunker.chunk`. Use the projected string for both UTF-16 offsets and the substring sent to `chunk_fts`. Pass the original name from the import call at line 421 inside the existing transaction. Keep writing original bytes in the existing branch at lines 422–425. The whole-document reader/index uses the original extraction at lines 416–419. For the existing library, bump `DB_VERSION` and add a Markdown-only passage rebuild to `onUpgrade` at lines 102–119, finding the filename in `docs` and regenerating derived rows from the preserved `.orig`. Remove that document's old `chunk_fts` and `chunks` rows and rebuild in the same transaction. When the original is absent, retain its existing passage rows for recovery.
- **Rows.** In `Retrieval.kt:20–68`, accept an opt-in Markdown flag with the current default behavior for existing callers. Compute sorted fitting spans once from the input and pass them to `splitLong`. At `Retrieval.kt:110–121`, determine the standard cut, binary-search the last row start at or before the cut, and when the cut is strictly inside the span prefer row start above the current offset, then row end at or below the hard limit. Keep the normal packing and UTF-16 limits. Enable this branch for `.md` and `.markdown` in `LibraryStore.kt:144–156,421`. Existing Markdown passages receive the new row boundaries when the same versioned reindex runs.
- **Headings.** If selected in a future build, add `fts4(heading)` in `LibraryStore.kt:135–142`. Backfill docids from current Markdown heading metadata on upgrade. Insert the heading alongside the body row at lines 144–156 and delete it with the body at lines 630–636. In `retrieve`, after scope filtering at lines 479–481, query the side table using the same prefixes and decode its `pcx` local term counts. Intersect the ids with the body candidates and use `Scored.termTf`, `termDf` and `rows` from `Retrieval.kt:181–195` to apply the tested guard and multiplier. Pass the score-adjusted records to the current `Bm25.select` calls. Use the existing FTS4 body query and cap at lines 462–466 and phase-two evidence load at lines 484–499.

## Verification and reproduction

**Tested, Python execution and correctness.** `python -B -m unittest discover -s tools/retrieval-mirror` passed 67 tests in the Lane B worktree. Tests cover escaped tables, overlong rows, UTF-16 offsets, scoped Markdown cleanup, score-only heading matching, and independent flags. The end-to-end run rebuilt the four indexes, checked the unchanged non-Markdown payloads, ran the isolated fixture with both profiles, and scored each approved eval question eight ways with shared ZIM lookups.

**App compilation, launch, runtime and correctness.** Untested in Lane B. The Kotlin notes specify the corresponding implementation for review.

Run from the project root with the installed kit venv. Use copies of the two approved eval inputs with the hashes above in the eval directory.

```powershell
$kit = 'C:/Users/owner/StudioProjects/Bastion/tools/kit'
$python = 'C:/Users/owner/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$out = Join-Path $env:TEMP 'bastion-md-noise-study'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$common = @('--kit',$kit,'--text-cache',"$kit/.textcache-pdfbox",'--replace-replacement-chars','--markdown-headings')
& $python -B tools/retrieval-mirror/build_index.py @common --db "$out/baseline.sqlite3"
& $python -B tools/retrieval-mirror/build_index.py @common --markdown-cleanup --db "$out/cleanup.sqlite3"
& $python -B tools/retrieval-mirror/build_index.py @common --markdown-rows --db "$out/rows.sqlite3"
& $python -B tools/retrieval-mirror/build_index.py @common --markdown-cleanup --markdown-rows --db "$out/cleanup-rows.sqlite3"
$variants = @(
    '--variant',"baseline=$out/baseline.sqlite3,20000",
    '--variant',"cleanup=$out/cleanup.sqlite3,20000",
    '--variant',"rows=$out/rows.sqlite3,20000",
    '--variant',"headings=$out/baseline.sqlite3,20000,headings",
    '--variant',"cleanup-rows=$out/cleanup-rows.sqlite3,20000",
    '--variant',"cleanup-headings=$out/cleanup.sqlite3,20000,headings",
    '--variant',"rows-headings=$out/rows.sqlite3,20000,headings",
    '--variant',"all-three=$out/cleanup-rows.sqlite3,20000,headings"
)
& $python -B tools/retrieval-mirror/screen_study.py @variants --kit $kit --eval-dir "$out/evals" --output "$out/results.json"
```
