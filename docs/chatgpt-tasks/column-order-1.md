# Task column-order-1: does the phone mix adjacent columns into sentences? (branch `chatgpt/column-order-1`)

**Lane C (Session 3). PC-light: one JVM at a time, `-Xmx1g`, plain `javac`/`java`; never Gradle, `adb` or the
emulator.** Builds on `tools/pdftext/` from `pdftext-parity-1`:

```powershell
git fetch origin
git switch -c chatgpt/column-order-1 chatgpt/pdftext-parity-1
```

Rules: `AGENTS.md`, `CLAUDE.md`. No network, **no app-code changes**. This is evidence for Claude's decision.

## Why

`pdftext-parity-1` found three eval anchors broken on the phone because **text from an adjacent column is spliced into
the sentence**. FEMA *Are You Ready* p12 reads "Six inches *aware that snakes and other animals may* of moving water may
be enough"; Idaho Moose-Sheep-Goat p33 and Special Forest Products p40 do the same. The phone runs `PDFTextStripper`
with **`sortByPosition = true`** (`data/LibraryStore.kt:148`), which orders text by line across the whole page. On
multi-column layouts that interleaves the columns. A spliced sentence breaks phrase search and can put the wrong
words next to a number, which matters for the PAIR check that ties a dose to its subject.

## Do

1. **Measure how much is affected:** for every kit PDF, estimate the share of pages where a column splice occurs,
   for example by comparing with Poppler's reading order (`pdftotext` is installed with `pdfinfo`) or by detecting
   sentences broken mid-clause. Report it per document, worst first.
2. **Test the setting:** extract the worst 15 documents and a sample of single-column ones with `sortByPosition =
   false` (all else as on the phone). Compare splices, words lost or duplicated, and page similarity to the current
   output. Also check whether `false` breaks anything: tables, headers and footers, or documents whose content stream
   is in a poor order.
3. **Recommend with evidence:** keep `true`, switch to `false`, or decide per document (and how a per-document rule
   would be decided). Give the exact Kotlin location. Claude decides, and Lane A implements and measures.

## Done when

`docs/chatgpt-tasks/column-order-1-report.md` is committed with the per-document splice table, the before/after
comparison for both settings, and the recommendation with its risks.
