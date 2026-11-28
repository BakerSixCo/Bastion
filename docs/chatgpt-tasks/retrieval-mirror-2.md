# Task retrieval-mirror-2: reach device parity on phone-faithful text, and measure the 5,000-candidate cap (branch `chatgpt/retrieval-mirror-2`)

**Lane B (Session 2). Python only: never Gradle, `adb` or the emulator.** Builds on your merged-or-pending
`retrieval-mirror-1` branch. Start from it:

```powershell
git fetch origin
git switch -c chatgpt/retrieval-mirror-2 chatgpt/retrieval-mirror-1
```

Rules: `AGENTS.md`, `CLAUDE.md`. No network, no app-code changes.

## Why

`retrieval-mirror-1` reproduced `RetrievalEvalTest` exactly (13/13, same passage counts, character counts and
titles) but missed the ≥ 90% kit parity bar. Two causes are now addressable:

1. **Text.** You read the old PC cache: 33 PDFs were missing, and it differs from the phone's text (Session 3
   measured 75–92% similarity on many documents). Session 3 has now written **phone-faithful text for all 118 kit
   PDFs** to `C:\Users\owner\StudioProjects\Bastion\tools\kit\.textcache-pdfbox\` (PdfBox-Android on the host, same
   settings as `LibraryStore.kt:147-151`, one `\f` per physical page). Use it via your `--text-cache` option.
2. **The candidate cap.** `LibraryStore.retrieve` fetches `… WHERE chunk_fts MATCH ? LIMIT 5000` with **no ordering**
   (`data/LibraryStore.kt:446-449`, `MAX_CANDIDATES` `:659`), so BM25 only ever scores the first 5,000 matching
   rows in table order, not the best 5,000. You measured more than 5,000 matches on 27 of 52 questions, and raising the
   cap changed the top-3 files on 13 of 52. Documents imported later (the new kit-4/5 additions) may be cut first.

## Do

1. Rebuild the index from `.textcache-pdfbox` and re-run parity against the device capture
   (`C:\Users\owner\StudioProjects\Bastion-chatgpt\android\build\kit-3-measure\combined-logcat.txt`, and Lane A's
   `kit-3-measure-report.md` when it is committed). Reproduce the device's import order as closely as the receipts
   allow. Report top-3 agreement and classify every divergence as before.
2. **Cap study, as evidence for Claude's decision:** over `kit-questions.json`, `tools/model-eval/kit-coverage-v1.json`
   (tuning only) and `questions-v2.json`, report how many queries exceed 5,000 matches; the top-3 change at caps of
   10k, 20k and unlimited; whether later-imported documents are cut disproportionately; and the cost (rows scanned and
   PC wall time as a proxy for the phone). Do not change the app.

## Done when

`docs/chatgpt-tasks/retrieval-mirror-2-report.md` is committed with parity on phone-faithful text (≥ 90% top-3, or
every gap explained) and the cap study table. Then start `retrieval-screen-1`.
