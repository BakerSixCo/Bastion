# Lane C queue: what the phone's text really is (Session 3, `Bastion-chatgpt3`)

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-c-queue.md`). Claude updates it.**

**PC-light: one JVM at a time with `-Xmx1g`, plain `javac`/`java`; never Gradle, `adb` or the emulator. No app-code
changes, no network.** Rules: `AGENTS.md`, `CLAUDE.md`. Stay off card/flow text, `ai/CheckedAnswer.kt` (read only
where a task says so), `ai/QueryPlan.kt`, Meshtastic device pages and route math. Work in order. When a task is
committed, start the next one (standing order). Branch each from the previous one so `tools/pdftext/` carries forward.

| # | Task | Spec |
|---|---|---|
| ✅ | `pdftext-parity-1` | `pdftext-parity-1.md` |
| 1 | `column-order-1`: `sortByPosition = true` splices adjacent columns into sentences | `column-order-1.md` |
| 2 | `glued-tokens-1` (**priority evidence for the next normalize fix**) | below |
| 3 | `pair-splice-risk-1` | below |
| 4 | `import-reject-audit-1` | below |
| 5 | `md-noise-audit-1` | below |

---

## 2. `glued-tokens-1`: every character that silently makes words unsearchable on the phone

`DocExtract.normalizePdf` (`data/DocExtract.kt:144-149`) only collapses **`[ \t]+`** and only joins hyphenated line
breaks of an **ASCII** `-`. The phone's FTS4 simple tokenizer treats **every code point ≥ 128 as part of a word**, so
any such character between two words glues them into one token. Search runs as quoted prefix queries, so the word
*after* the glue character can no longer be found. U+FFFD is the proven case (canning: about 3,469 occurrences,
being fixed in Lane A's `normalize-fix-1`). Suspects that are **not** handled: U+00A0 no-break space, U+2009/U+202F
thin and narrow spaces, other Unicode spaces (category Zs), U+2010/U+2011 hyphens, U+2013/U+2014 dashes, U+2212
minus, U+00AD soft hyphen (including at line ends), and U+2019 right quote. On the phone-faithful cache, for every
non-ASCII, non-letter character that sits between two letters: count occurrences and **words made unsearchable**
(per document and kit-wide), then confirm with SQLite FTS4 prefix queries as you did for canning. Propose the exact
mapping (character → space, `-` or deletion) that makes the most words findable **without** joining words wrongly
(for example, U+00AD should be deleted, not spaced). Give a test-vector list for the Kotlin change. **Done when:** a
table by character class and a proposed mapping with test vectors are committed. Claude turns it into
`normalize-fix-2` for Lane A.

## 3. `pair-splice-risk-1`: can a column splice put the wrong number next to a dose subject?

The checked-answer **PAIR** check accepts a number only if it is within 2 lines of the question's subject words
(`CLAUDE.md` "Checked answers"; logic in `ai/CheckedAnswer.kt`, **read only**). When `sortByPosition = true` splices an
adjacent column into a line (your `column-order-1` result), a number from one column can land beside another
column's subject words, and PAIR would pass a wrong pairing. On the spliced pages from `column-order-1`, find lines
where a number with a dose, temperature, time or pressure unit sits within 2 lines of a life-safety subject word
from a **different column**. Rank by risk and quote the before and after text. Evidence only; Claude decides.

## 4. `import-reject-audit-1`: what does the phone silently refuse to index?

`DocExtract.extract` rejects a PDF whose letters-and-digits count is below `maxOf(20, bytes.size / 2000)`
(`data/DocExtract.kt:51-59`). You found two kit PDFs below it (the NCVEC diagrams and the USFS ax-manual rear covers),
and kit-4 rejected two scans (EPA 1991, USDA beekeeping). For every kit file, compute the outcome the phone would
reach (indexed, rejected and why, partially empty pages) and list pages with little or no text inside accepted PDFs
(figures and tables as images). **Done when:** a per-file table and an "indexed but mostly empty" page list are
committed. Claude decides whether anything needs a different treatment.

## 5. `md-noise-audit-1`: is Markdown indexed cleanly?

27 kit files are Markdown or text (FCC rules, NCVEC pool, NCHFP, FDA, CHEMM triage, founding documents). The phone
indexes them as text through `Chunker` (`data/Retrieval.kt:18-127`), which isolates headings. Measure Markdown noise
in the chunks the phone would build: `**bold**` markers, link URLs, table pipes, `#` heading marks, HTML remnants and
source headers. Find any that split words, inflate chunks or bury content. Port the chunker from
`tools/retrieval-mirror/` (Lane B's tool; copy, don't edit it). **Done when:** a per-file noise table and the top
three concrete fixes, with evidence, are committed.
