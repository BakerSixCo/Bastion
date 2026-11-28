# Task retrieval-mirror-1: a PC mirror of BASTION's search, validated against the device (branch `chatgpt/retrieval-mirror-1`)

**Lane B (PC-light). Python only: never run Gradle, `adb` or the emulator in this lane.** Worktree
`C:\Users\ccie5\StudioProjects\Bastion-chatgpt2`. Start from Claude's branch:

```powershell
git fetch origin
git switch -c chatgpt/retrieval-mirror-1 origin/claude/hello-e9r4rq
```

Rules: `AGENTS.md`, `CLAUDE.md`. No network, no `pip install`. **Do not change any app code**: this task only reads
the Kotlin and reproduces it. Stay off the owner/Claude-only zones (card/flow text, `ai/CheckedAnswer.kt`,
`ai/QueryPlan.kt`, Meshtastic device pages, route math).

## Why

Every retrieval experiment (synonyms, chunk size, ranking) now waits for the single emulator. That emulator is also
needed for every UI task, and the PC has no memory for a second one. The PC eval harness cannot see a retrieval
change without a fresh device export. A **validated** Python mirror of the search lets ideas be screened on the PC in
seconds, so only the promising ones go to the emulator. The mirror is a **pre-screen, never the gate**:
`RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` 14/14 and the kit evals on the device stay the bar
(CLAUDE.md), the same way `tools/model-eval/cover-lib.pl` mirrors the checked-answer word checks.

## Port exactly (read the Kotlin, reproduce it; cite file:line in your code comments)

| Kotlin | What to reproduce |
|---|---|
| `ai/Grounding.kt` `STOPWORDS` (:42), `keyTerms` (:88), `keywordQuery` (:231) | query terms and the FTS `MATCH` string |
| `data/DocExtract.kt` `normalize` (:133), `normalizePdf` (:144) | text clean-up before chunking |
| `data/Retrieval.kt` `Chunker` (:18–127) | 700-char target / 1000 max, paragraphs, heading isolation, long splits |
| `data/LibraryStore.kt` `chunk_fts USING fts4(content)` (:123, default *simple* tokenizer), the candidate query with `matchinfo(chunk_fts,'pcnalx')` and `LIMIT MAX_CANDIDATES` = 5000 (:446–449, :659), `retrieve` (:437–483) | candidate scoring and the two-phase select |
| `data/Retrieval.kt` `Bm25` `decode`/`score`/`scored`/`scoreInMemory`/`select` (:129–283) | BM25+1 IDF × coordination, per-doc cap, char budget, relative cutoff, term-coverage pinning |
| `ai/Retriever.kt` `retrieve` (:49 on), incl. `subjectOf` / year filter | the union of library + ZIM passages, re-scored together |
| `ai/SourceTier.kt` tiers (:24–30) and `SourcePolicy.preferTruth` (:61–108) | which tier is used, and when REFERENCE is allowed |

Python's standard `sqlite3` has FTS4 and `matchinfo`; use it as is. For ZIMs use `libzim` (`Searcher`) from
`C:\Users\ccie5\StudioProjects\Bastion\tools\.venv-npu\Scripts\python.exe` (already installed). Document any place
libzim's search cannot match libkiwix exactly.

**Inputs (read in place, never copy into git):** kit text from `C:\Users\ccie5\StudioProjects\Bastion\tools\kit\.textcache\*.txt`
(PDF pages split on `\f`). The device extracts with PdfBox, the cache came from a PC extractor, so measure where
they differ. ZIMs from `C:\Users\ccie5\StudioProjects\Bastion\tools\kit\*.zim`. Mirror the emulator's current set:
WikiMed, `wwwnc.cdc.gov`, `nhs.uk_en_medicines`, `irp.fas.org`.

## Do

1. `tools/retrieval-mirror/`: `build_index.py` (text cache → SQLite with the same `docs` / `chunks` /
   `chunk_fts` shape) and `retrieve.py` (`retrieve(question, k)` returning passages with file, chunk, score and
   per-term hits, mirroring `Retriever.retrieve`). Add a CLI that prints the top-k for a question, and a batch mode
   that reads a `kit-questions.json`-schema file.
2. **Unit tests** (`python -I -m unittest`): golden `keyTerms`/`keywordQuery` on all `tools/model-eval/questions-v2.json`
   questions (derive the expected values by reading the Kotlin, and say so); `Bm25.score` on hand-made matchinfo
   vectors cross-checked against the Kotlin formula; `Chunker` boundaries on sample text with headings and long
   paragraphs.
3. **Parity check, which is the deliverable.** Run the mirror on the 13 `RetrievalEvalTest` questions (all 13
   must be hits, as on the device) and on `tools/model-eval/kit-questions.json`. When Lane A's
   `kit-3-measure-report.md` lands with device top-3 files, compare per question: device top-3 files vs mirror
   top-3 files. Report the agreement rate and **classify every divergence**: (a) extraction or chunking difference,
   with the two texts shown, (b) a logic difference in the port (fix it), or (c) ZIM search difference (libzim vs
   libkiwix).

## Files you may change

New files under `tools/retrieval-mirror/` and your report. Nothing under `android/`. The index and any output
stay out of git (add a `.gitignore` in the folder).

## Done when

`docs/chatgpt-tasks/retrieval-mirror-1-report.md` is committed. It has: the port table with file:line; unit tests
green with the command to run them; the 13 `RetrievalEvalTest` questions all hits in the mirror; the kit-questions
top-3 comparison (agreement %, every divergence classified). If the device results are not in yet, say so, give
the mirror's own results, and Claude will run the comparison once they are. **Bar to call it usable:** the mirror's
top-3 file set matches the device's on ≥ 90% of kit questions, with every mismatch explained.
