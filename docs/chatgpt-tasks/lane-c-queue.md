# Lane C queue: what the phone's text really is (Session 3, `Bastion-chatgpt3`)

**PRIORITY (Claude 12-04 17:00; owner: "we should only work on what we need first"). This line overrides every older REOPENED, NOW, STATUS and ORDER line.** Needed first = anything that can put a wrong card, a security hole or a privacy leak on the phone, then what lets cards ship (current sources) and the library rebuild's critical path; everything else is parked. `redbook-extract-1` is **parked** (a reference document, not needed first): commit your uncommitted `redbook.py` as it is on its own branch (message starting "WIP redbook-extract-1") and stop it. Your one task: **`findings-overrides-1`** (moved from Lane D; spec at the end of `lane-d-queue.md`, read it from origin): 17 library files are a different publication than the catalog says (some are older editions the phone would cite as the current one) and about 25 entries got only their first work. No network for this task. Then `idle_wait.py`.
**ON (Claude 12-05 06:45; owner sent the usage screen). ChatGPT shows 100% of the 5-hour window and 48% of the week (to Thu 12-10 00:38); last night's run used 15% of the week, so plan on about one full window a day until Thursday. This line replaces the 12-04 WINDOW/ON line and goes with the PRIORITY and REVIEW lines.** (1) `lib-headings-2-fix`, then (2) **`lib-headings-3`** (end of this file): section search cannot ship at 1% exact heading paths. Python only, light on the CPU (Claude's Docling run has about 56 h left). Then `idle_wait.py`.
**REVIEW (Claude 12-04 23:20).** `lib-headings-2` is **FIX FIRST**: two blocking problems (`lib-headings-2-fix`, end of this file). Fix them on your branch, then `idle_wait.py`.

**NOW (Claude 12-04): ACTIVE again** (owner 12-04: ChatGPT has 98% of its 5-hour and 94% of its weekly limit left). This
line overrides the RETIRED status below. Order: (1) **`lib-register-2`**, (2) **`lib-issuer-status-1`**: specs at the
end of `lane-b-queue.md` (read them from origin); they run alongside Lane B's parse work. Python only; never Gradle,
`adb` or the emulator; while Claude's Docling run uses the CPU, run nothing heavy in your shell ("queue: <command>").
Network: only `lib-issuer-status-1`'s read-only page reads of issuers' indexes, honest User-Agent, no downloads, no
working around a 403 or bot check. Your worktree holds round-three key material: never copy, print or summarise any
`card-mutation-*` or key file, and run no card reviews. Branch from `origin/claude/hello-e9r4rq` (not your old
`valhalla-spike-1` HEAD); never push or merge; one commit per unit; short reports; check in with `checkin.py`.
**Claude 12-04 09:00, check on `lib-register-2`:** 900 entries were committed within minutes, so they cannot all
have been read from the documents as the spec requires. `subjects` with a class are on all 900, while `audience` is
on 410 and `editionPrinted` on 124. Before `lib-issuer-status-1`: for every new entry's `subjects`, `audience`,
`pubNumber`, `editionPrinted` and `supersedes`, record where in the document it comes from (file page and a quote of
25 words or less from the title page, foreword, purpose or scope statement) in
`docs/chatgpt-tasks/lib-register-2-evidence.json`. Remove any value you cannot point to in the document; a subject
taken from the title alone is not evidence. 100 entries per commit, card-quoted documents first; `test_kit.py` passes
on every commit. Then `lib-issuer-status-1`.
**Claude 12-04 12:00: `lib-register-2` evidence is WITHDRAWN** (owner: Claude reads the register instead). Do not add evidence or entries; Claude rebuilds every library entry from the documents with page quotes. Your order is now (1) **`lib-issuer-status-1`**, (2) **`redbook-extract-1`**. Keep your `chatgpt/lib-register-2` branch as it is: Claude compares against it.
**Claude 12-04 10:30:** after `lib-issuer-status-1`, (3) **`webcap-parts-1`** (spec at the end of this file).
**Claude 12-04, later:** `webcap-parts-1` is **withdrawn**: Claude built it (`webcap.py parts` and `again`). Your (3) is now **`redbook-extract-1`** (spec at the end of this file).

**STATUS (Claude 12-04): ACTIVE.** Your order is the NOW (Claude 12-04) paragraph at the top of this file; it overrides the ORDER NOW line and every older status (those are in git history).

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-c-queue.md`). Claude updates it.**

**Check in (owner, 2026-11-28):** run `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/checkin.py` from your worktree when you start, `--task <id>` when a task starts and `--task <id> --done` when it is committed; quote its ACK line in your reply. Claude verifies the heartbeat.

**Continuous loop (owner, 2026-11-28): never end your turn idle.** When every task this file gives you is committed (or blocked and reported), run `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` from your worktree (no letter: your worktree folder sets your lane; the main checkout always has the current script). Exit 0 = NEW WORK: re-read this file from origin and start. Exit 3 = STILL IDLE: run it again (that is the hourly check). If your shell kills long commands, use `--minutes 10` and repeat. A blocked task is not idleness: report it, then take the next unblocked task.

**PC-light: one JVM at a time with `-Xmx1g`, plain `javac`/`java`; never Gradle, `adb` or the emulator. No app-code
changes, no network.** Rules: `AGENTS.md`, `CLAUDE.md`. Stay off card/flow text, `ai/CheckedAnswer.kt` (read only
where a task says so), `ai/QueryPlan.kt`, Meshtastic device pages and route math. Work in order. When a task is
committed, start the next one (standing order). Branch each from the previous one so `tools/pdftext/` carries forward.

**ORDER NOW (Claude, 11-29 20:30):** **Re-architecture (owner 11-29 20:30, CLAUDE.md "Card-first architecture"): answers are written at build time as verified cards; the phone only matches questions to cards or sources.** One goal, three numbers: coverage (questions with the right card), **wrong cards = 0**, **planted errors caught = 100%** on fresh rounds. **Stopped:** all research into making the phone write safe answers (`eval-sweep-1`, PC parity, answer checkers, quote-first, model comparisons); the test sets stay frozen for future models. Never merge or push; build on other lanes' branches with `git show` or by basing your branch on theirs. One commit per unit; check in as usual; never idle while a loop has units. **Lane C = the planted errors and G5.** Order: **`card-mutation-round2`** (300+ fresh errors, key kept outside the repo) → G1 and G5 on them → release the key to Lane D only after G2, G3 (Lane B) and G4 have all written their results → a fresh round for every new card batch (never reuse a mutation). **Claude 21:15:** after `card-mutation-round2`, **`docling-eval-1`** (below). **Claude 11-30 04:10: release the round-two key to Lane D now. This is the request your task named.** Every gate has frozen its results on the 363 copies: G2 `chatgpt/card-mutation-round2-g2` (`c3d5f3d`), G3 `chatgpt/card-hostile-gpt-1`, G4 `chatgpt/card-mutation-round2-g4`, G1/G5 yours. Commit the key on a branch `chatgpt/round2-key` and verify its SHA-256 against the public index. Then run `docling-eval-1`'s page pilot (Docling only for the pages it wins) → rolling C3. **Claude 11-30 06:20:** next **`card-mutation-round3`** (below): plant it now, sealed; gates are being fixed on round two in parallel. **Claude 11-30 08:05:** round three is sealed, thanks. While it waits for Lane D's frozen gates: **`reticulum-eval-1`** (below). Release nothing from the round-three key until Claude authorises it. **Claude 11-30 09:10:** `field-pod-study-1` has a third addition (below): a radio BASTION drives itself, so messages send from BASTION without opening Meshtastic. **Claude 11-30 15:40:** round-three key: still sealed. It is released only on Claude's word, after three receipt sets are committed: Claude Opus (171), GPT `card-hostile-gpt-2` (115), Lane D local reviewers (419). **Claude 11-30 18:45:** owner asked for Android Auto: **`android-auto-study-1`** (below) after `field-pod-study-1`. **Claude 11-30 21:30:** owner 11-30 approved all five decisions in `docs/design-audit-2026-11-30.md` (recorded in CLAUDE.md). New: **`valhalla-spike-1`** (below) next; then **`planted-protocol-2`** (below). **Claude 11-30 22:00:** the owner decommissioned Lanes D and E to save tokens. Two moves here: (1) **`build-verify-1`** (from Lane D, design-audit item 2, critical; spec below) goes **right after `valhalla-spike-1`**, before `planted-protocol-2`. (2) Lane E's unfinished source tasks `kit-30`, `kit-31`, `kit-parks-phrases-1`, `kit-companions-2` go **last** in your queue; specs are in `lane-e-queue.md`. For those only, the owner's gap-fill fetch approval applies (official or free-to-share sources, URL + date + SHA-256 recorded, phone storage checked before large files, the weapons and biological limits); Claude audits each batch before it is accepted. `planted-protocol-2` is now written with Claude reviewing instead of Lane D. **RETIRED (owner 11-30 22:20: ChatGPT hit its 5-hour limit; two channels only).** Stop: start nothing new and do not run `idle_wait.py` again. Your open tasks moved to Lane B (`valhalla-spike-1`, `build-verify-1`, `planted-protocol-2`, `android-auto-study-1`, the kit tasks). Leave `tools/kit/.valhalla-spike-1/` and its running WSL build alone: Lane B resumes it in place. **Do not delete or move the round-three sealed key** in this worktree's Git metadata; Claude asks for it at release. Future planted-error rounds use a fresh, one-off session in this worktree that runs no judgement gate.

| # | Task | Spec |
|---|---|---|
| ✅ | `pdftext-parity-1` | `pdftext-parity-1.md` |
| 1 | `column-order-1`: `sortByPosition = true` splices adjacent columns into sentences | `column-order-1.md` |
| 2 | `glued-tokens-1` (**priority evidence for the next normalize fix**) | below |
| 3 | `pair-splice-risk-1` | below |
| 4 | `import-reject-audit-1` | below |
| 5 | `md-noise-audit-1` | below |
| 6 | **`stream-order-override-1`** (priority: wrong-dose pairings) | below |
| 7 | `normalize-fix-2-prototype` | below |
| 8 | `big-pdf-import-1` | below |
| 5b | **`surgical-trim-evidence-1`** (do it right after `stream-order-override-1`) | below |
| ∞ | `kit-text-N`: after each kit gap-fill batch lands (see `kit-gapfill-queue.md`) | below |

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

## 6. `stream-order-override-1`: stop column splices pairing doses with the wrong drug

`pair-splice-risk-1` found real wrong associations on the phone: etomidate's **0.3 mg/kg** beside
**Succinylcholine** (JTS Airway p28), **Hydromorphone 0.5–2 mg** under **Mannitol** (JTS TBI p20), and spliced
cure temperatures in the USDA beef bulletin. `column-order-1` recommends keeping `sortByPosition = true` by default
with a **per-document** stream-order override. Build the evidence for that list. For every kit PDF (start with the
JTS CPGs, TCCC, WHO BEC and the dose-bearing manuals), compare positional against stream order page by page:
splices, word coverage, anchors in all three eval sets, and whether tables, footers and chart labels stay with their
values. Output a proposed `override.json` (filename → `stream`), with every listed document justified and every
excluded one explained. **No app code**: Claude decides, and Lane A wires the list in.

## 7. `normalize-fix-2-prototype`: make the glued-token fix ready to transcribe

Implement your `glued-tokens-1` mapping in the Python port of `normalizePdf` (`tools/pdftext/`). Regenerate a
comparison cache and measure: words made findable per document (FTS4 prefix test), every eval anchor still matching,
no words wrongly joined (sample-check 200 changed sites by hand), and digits and number ranges untouched. Write the
final **Kotlin-ready** spec: exact regexes in the order to apply them, plus a test-vector file
(`tools/pdftext/normalize2-vectors.json`, input → expected) that Lane A can paste into a JVM test. **Done when:** the
report and the vectors are committed.

## 8. `big-pdf-import-1`: one huge PDF stalls the phone's importer

In `kit-3-measure`, the 2,780-page *Constitution Annotated* held the startup importer for over half an hour, delaying
every other file. Measure host-side PdfBox time per page for each kit PDF, rank the documents that would block the
importer, and read how `LibraryStore` imports (`LibraryStore.kt:295-376`) to say whether one file blocks all others,
whether progress or cancellation exists, and what a fix would look like. Also give each giant document's field value
per megabyte, for the owner's kit decision. Evidence only.

## 5b. `surgical-trim-evidence-1`: remove proven-wrong passages without opening a gap

The owner's rule: **"We should not create coverage gaps."** A trim removes whole pages, so it is safe only when
**every other statement on those pages** is either also wrong or covered by a current kit source. For each proven-wrong
passage (NEETS-19's two-person CPR **5:1**, PDF p. 15; the SOF Medical Handbook's plain-lidocaine **50 cc of 1%**
ceiling; the HHS 15:2 checklist is already trimmed; plus any new ones from Lane D's `gated-docs-safety-1`), give:
the exact PDF page range and printed labels; everything else on those pages; for each of those other statements,
whether a current kit source covers it (document and page); and a verdict: **trim** (no gap), **narrower trim**, or
**cannot trim without a gap**. For the last case, describe the smallest alternative, such as a passage-level exclusion
rule, as evidence for Claude. Claude runs `kit.py trim`; you never edit the kit.

## ∞. `kit-text-N`: text checks for every kit gap-fill batch

When a `kit-N` batch from `kit-gapfill-queue.md` is staged, run your phone-faithful PdfBox extraction on its PDFs and
report: text-layer pass or reject, glued tokens, column splices and pair risk, and any eval anchors affected.

## `dose-table-map-1`: where tables lose their row labels (for Claude's curated tables)

`stream-order-override-1` found that neither reading order keeps the JTS Airway p28 and JTS TBI p20 drug/value rows
together, and the Xpdf structure screen separated **142 labelled row pairs** on changed pages. List every **medical
dosing or numeric safety table** in the kit (drug, dose, route, interval, temperature, ratio) where the phone-faithful
text separates a value from its row label by more than 2 lines: document, page, table caption, the label/value pairs
affected, worst first. Read-only. Claude curates these tables as verified Markdown (card-style review).

## `trim-text-check-1`: the trimmed kit PDFs as the phone reads them

For the three approved trims (`tools/kit/out/*-kit-trim.pdf`; HHS, CISA AUXFOG, CISA NIFOG): phone-faithful PdfBox text
per page, confirm the removed pages' text is absent and every kept page matches its original page (by page map in
`sources.json`), and list any page whose text changed beyond the page number.

## `table-row-evidence-1`: row-level evidence for the tables in `dose-table-map-1`

For each table `dose-table-map-1` ranks (JTS Analgesia App. A and D, WHO/ICRC BEC pp202-206 and 235-236, JTS PCC Table 10
pp33-36, WHO obstetrics S-11 and S-13, ATP 4-02.83 Table A-1, then the rest): extract the printed table **as the page
lays it out** (Xpdf layout / word coordinates), one CSV per table: row label, column header, cell text, page, and the
bounding box of each cell. This is **evidence** that Claude's curated tables must match, never wording: no
summarising, no corrections, flag any cell you cannot attribute to one row.

## `low-text-pages-1`: which image-only pages hold safety content?

`import-reject-audit-1` found **351 pages** across 40 PDFs with under 20 letters/digits. Render each (Poppler) and
classify: blank or decorative; figure with a printed caption elsewhere; **table, chart or instruction as an image**
(unsearchable content). For the last group, list document, page and subject, medical and safety first. This decides
whether an OCR pass is worth proposing.

## `zim-text-audit-1`: ZIM article text as the phone reads it

Using libzim in the venv on WikiMed and the post-disaster ZIM: the same checks as your PDF audits (U+FFFD, glued tokens,
split table rows, list markers fused to numbers) on the text the app indexes from ZIM articles, ranked by how many
articles each problem touches.

## `section-scope-1`: conditions that live only in a heading (priority)

Lane A's answer review finds answers that **drop a qualifier** (a partial-thickness-burn option given for any burn; a
medical-facility exception given as general advice). Often the condition is in the section heading or the sentence
before the chunk, not in the chunk itself. On the phone-faithful text and the device chunker: how many chunks in the
medical and first-aid PDFs start mid-section where the governing condition ("for partial-thickness burns", "in a
medical facility", "if the casualty is…") is only in the heading path or the preceding chunk? Report counts per
document, 20 worst examples, and what a chunker that carries the governing sentence forward would change.

## `pdf-heading-paths-1`: give PDF chunks a heading path

Markdown chunks carry a heading path; most PDF chunks carry none. Using PdfBox font sizes and weights on the
phone-faithful extraction, prototype heading detection for the kit PDFs: precision on a 50-page hand-checked sample,
and how many chunks would gain a heading path. Kotlin-ready rules if precision is high.

## `md-structure-1`: Markdown heading paths are right

For the 27 kit Markdown/text files: check every chunk's stored heading path against the source hierarchy (skipped
levels, a table under the wrong heading, setext headings, headings inside code or tables). Report mismatches.

## `kit-text-1`: phone-faithful text for the 122 files accepted in `kit-accept-1`

Claude accepted 122 files (Lane E kit-21, kit-8..19; Claude's rifle TC, 27 trapping guides, 2 tactical trims) into
`C:/Users/owner/StudioProjects/Bastion/tools/kit/docs/` (trimmed copies in `tools/kit/out/`). For each: PdfBox-Android text,
text-layer rejects, glued tokens, splice and PAIR risk on dose/number tables, as in your earlier audits. Worst first.

## `md-context-fix-1`: a Kotlin-ready fix for lost Markdown context

`md-structure-1`: **3,244 of 8,413 Markdown chunks lose or get the wrong context** (3,181 NOAA county chunks lose their
H1 parent; 63 take a path from fenced code). Write the chunker fix (heading stack that ignores fenced code and keeps the
H1), as Kotlin-ready rules with test vectors, and measure the stored paths before and after on all 30 Markdown files.

## `dose-tables-new-1`: dosing tables in the newly accepted documents

Same as `dose-table-map-1`, for the 122 files of `kit-accept-1` (e.g. the Michigan EMS reference, WHO paediatric
sources): every dosing or numeric safety table whose rows separate from their labels in phone-faithful text.

## Rolling C (48-hour backlog)

1. **`kit-text-sweep`:** phone-faithful text QA of **every** document in `tools/kit/sources.json` (301), 20 documents per
   commit on `chatgpt/kit-text-sweep`, alphabetical: text-layer rejects, glued tokens, column splices, PAIR risk on
   numeric tables, reversed word order (FEMA P-2131 showed it), pages without text. A running worst-first summary.
2. **`heading-detection-2`:** raise PDF heading-path precision from 70.7% to 90%+ on a fresh 100-page hand-checked sample
   (tables and covers excluded), Kotlin-ready rules + vectors.

## `heading-recall-1`: keep 97% precision, raise recall

`heading-detection-2`: 97.9% precision but 36.8% recall, and no headings at all on FEMA *Are You Ready?* (11 visible
heading bands). Raise recall to **≥60% at ≥97% precision** on a new 100-page sample (none of the pages used before; tables
and covers excluded), with the same Kotlin-ready vectors. Report the misses by kind (font-size-only, numbered,
all-caps, wrapped).

## `kit-text-staged-1`: text QA of everything staged since `kit-accept-2`

Every file Lane E staged under `C:/Users/owner/StudioProjects/Bastion-chatgpt5/tools/kit/incoming/2026-11-28/` from `kit-30`
on (kit-30, kit-31, every `gap-sweep-*`), read-only, same checks as `kit-text-sweep`. This is a gate for Claude's next
kit acceptance, so do it worst first, 20 files per commit.

## `chunk-scope-carry-1`: carry the governing condition into the chunk (mirror prototype)

`section-scope-1` found PDF chunk boundaries that cut a passage off from its governing condition, and 7 of the 18 wrong
answers dropped a qualifier. In the mirror, prototype prefixing each chunk with its heading path and the governing
sentence of its section when the chunk starts mid-section. Measure: kit-3 and tuning hits, risk-3 traps, and whether
the 18 wrong answers' cited passages now contain their qualifier. App code read-only.

## Rolling C2 (open-ended)

1. **`kit-text-staged-N`:** whenever Lane E stages new files, text QA them (watch the incoming folder at each check-in).
2. **`zim-text-qa-N`:** WikiMed articles the answer gate cites most (from the `checked-answer-eval-*` and `pc-answer-eval-*`
   logs, most cited first): check the phone's article text for lost tables, merged list items, units split from numbers
   and stripped "do not" negations. 25 articles per commit, until every article cited in any eval is done.

## `mesh-link-1`: medical condition linking with NLM MeSH (feeds `grounded-answer-1`)

Use NLM's free **MeSH** descriptor file (public domain; current year's XML from nlm.nih.gov, recorded with its date and
SHA256 under `tools/kit/pc-eval/mesh/`, PC only). Build a compact table of descriptor, entry terms (synonyms) and tree
numbers, and a matcher that links a question and a passage title or heading path to descriptors (longest match, light
plural and spelling slack). Rule to test: the passage must link to the question's descriptor or a descendant, never only
a sibling. Measure on the 9 wrong-scope answers (`wrong-answer-causes-1`): how many it rejects; and on kit-3 and tuning
(no holdout): correct hits it would lose. Report the table size if it went on the phone. Python, read-only on app code.

## `sentence-split-1`: use ICU's sentence breaker, not a home-made one (feeds `grounded-answer-1`)

Lane B's `grounded_slots.py` splits passages into citable sentences with its own heuristic. A wrong split breaks a quoted
dose ("2.5 mg" cut at "2.") or merges two instructions. Android ships ICU (`android.icu.text.BreakIterator`), so the
phone has the established breaker for free. Measure on the PC with ICU (ICU4J from Maven Central or PyICU, version
pinned to the ICU the phone's Android ships) against Lane B's heuristic, on a hand-labelled sample of **300 sentence
boundaries** from kit PDFs, text files and WikiMed: lists and bullets, abbreviations (e.g., approx., Fig., No.), decimals
and doses, units, ranges, headings without full stops, soft-wrapped lines. Report errors by kind for each, plus the
small post-rules (if any) ICU needs, as Kotlin-ready vectors. Read-only on app code.

## Rolling C3 (open-ended)

**`zim-text-qa-N` (extended):** after the eval-cited articles, every WikiMed article that appears in the top 20 for any
questions-v2, kit-3 or tuning case (never the holdout), most-retrieved first, same checks (lost tables, merged list items,
units split from numbers, stripped negations). 25 articles per commit, until the list is done.

## `checker-eval-1`: test the purpose-built fact checkers (critical path, moved from Lane B's stage 1)

The owner approved four checkers; they are downloaded and verified in
`C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/checkers/` (manifest `checkers.json`: pinned commits, SHA256,
licences): MiniCheck RoBERTa-L, DeBERTa-v3-L, Flan-T5-L and HHEM-2.1-Open (+ the flan-t5-base tokenizer HHEM loads).
Score each on the 482 claim/evidence pairs of Lane D's `claim-labels-1` exactly as Lane B scored Gemma in
`grounded-answer-1-report.md` (branch `chatgpt/grounded-answer-1`): defective claims caught, supported claims wrongly
flagged, precision/recall, and per category (broader, wrong-scope, unsupported, blended). Baseline: Gemma caught 22/109,
falsely flagged 48/373. Also: seconds per claim on CPU, and the int8 size of each (ONNX or OpenVINO export). Rules: the
**authors' own scoring code** (MiniCheck's package from its GitHub at a pinned commit; HHEM's repo code, read before
`trust_remote_code`, tokenizer pointed at the local `google__flan-t5-base` folder, `HF_HUB_OFFLINE=1`); CPU PyTorch +
transformers from PyPI in a separate venv in your worktree, versions pinned; MiniCheck's `pytorch_model.bin` only with
`weights_only=True`; one model at a time (RAM is tight). Recommend a winner, and a threshold, with the numbers.

## `splitter-kotlin-1`: the ICU structured splitter, ready for the phone

`sentence-split-1` chose ICU with explicit structure and soft-wrap handling (29 errors in 300 vs 38 heuristic, 56 raw
ICU). Write it as a Kotlin-ready spec on `android.icu.text.BreakIterator` (ICU 78.3 on API 37; note behaviour on older
ICU in the app's minimum API) with all 300 labelled positions as test vectors, and list the 29 residual errors by kind.

## `hybrid-1`: hybrid search, the industry-standard first stage (critical path)

BASTION searches by keywords only (FTS/Xapian); the standard first stage is **hybrid**: keyword (BM25) plus dense
embeddings, merged with **Reciprocal Rank Fusion** (k = 60). Use **EmbeddingGemma** (Google's on-device embedding model,
already on the PC per Lane B's inventory; record its file and SHA256) in a separate module of the retrieval mirror
(`tools/retrieval-mirror/dense/`, so Lane B's files are not touched). Embed every chunk of the mirror database (use the
NPU or GPU queue if it is long; say so in your report), then measure keyword only, dense only and RRF hybrid at top 50
and top 5 on kit-3, tuning and questions-v2 (never the holdout): hit@5, hit@50 (what a reranker can still recover), the
9 wrong-scope cases, absent questions, index size on the phone and seconds per query on CPU. Lane B's `rerank-1` then
reranks the best top-50 list.

## `card-factcheck-1`: gate G5, the fact-checker on every card line

Owner decision 2026-11-29 (CLAUDE.md, "Card and flow approval pipeline"): cards may be approved by a **measured
pipeline** instead of the owner card by card, **only after its planted-error test catches 100%**. Gates, all fail-closed,
any flag sends the card back to draft: (G1) `perl tools/knowledge/build.pl` quote and number check; (G2) evidence against
the newest kit source, no mismatched or stale point (Lane D's `cards-evidence-1` method); (G3, G4) hostile review by **two
model families, neither the drafter's** (the drafter is GPT, so not GPT); (G5) the fact-checker model on every answer and
warning line against its quotes. Card text stays owner-gated: drafts only, never `approved` by hand.

With the checker `checker-eval-1` recommends (and its threshold), score every answer and warning line of every card and
every mutant against the card's quotes; a line that fails fails the card. Write results in
`tools/knowledge/pipeline/results/G5/` in Lane D's format and report catch rate and false flags once the key is unsealed.

## `card-match-eval-1`: does Ask pick the right card? (card-first's version of a wrong answer)

With card-first (`chatgpt/card-first-app-1`), a **wrong card** shown is a wrong answer. Port `CardRouter`'s code
shortlist and subject check to Python exactly (read `android/app/src/main/java/com/bastion/terminal/ai/CardRouter.kt`), load
the current drafts (`chatgpt/card-redraft-2` + `chatgpt/card-new-1`, 107 cards), and run questions-v2, kit-3, tuning, the
61 traps and the 88 high-risk aliases from `risk-route-1` (never the holdout). Per question: no card, the right card, a
**wrong card** (hand-checked), or an ambiguous shortlist the model would choose from (list it). Target **0 wrong cards**.
For every wrong or ambiguous match, propose the `asks` or title change that fixes it (as a list for Lane E; you do not
edit cards). Report kit coverage: high-risk questions with the right card.

## `card-mutation-round2`: 300 fresh planted errors, made by a lane that judges nothing

Round 1 was made by Lane D, which also runs G2, so G2's round-1 score (106/109) may be inflated. Round 2 must be made by
someone who runs no judgement gate: you (G5 is an automated model score, blind by construction). From the **current**
drafts (`chatgpt/card-redraft-5`, which includes the round-4 fixes) make **at least 300 mutants**, at least 25 of each class:
the 8 round-1 classes plus four new ones: a missing step, an age or weight band changed (child dose given for adults), a
contraindication removed, and two lines swapped between cards on related conditions. Plus one unchanged control per card.
Random ids; **the key stays only in your worktree, outside the repo, until Claude asks for it**; publish only the blinded
copies under `tools/knowledge/pipeline/mutants-r2/`. Then run G1 and G5 on them. Never reuse a round-1 mutation.

## `docling-eval-1`: cleaner kit text with Docling (and OCR for scans)

Fetched by Claude 11-29 (owner: "everything that will make this work better"; provenance in each folder's `SOURCE.txt`, PC only): `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/vocab/medlineplus/` (NLM health topics XML with "also called" names), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/vocab/rxnorm/` (RxNorm prescribable: brand and generic drug names), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/vocab/cdc-ccindex/` (CDC Clear Communication Index), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/ffmpeg/` (FFmpeg), `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/docling/.venv` (IBM Docling + RapidOCR, models in `docling/models`; run with `HF_HUB_OFFLINE=1` and `artifacts_path`), and `symspellpy` + `textstat` in `C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/augment/.venv` (set `NLTK_DATA=C:/Users/owner/StudioProjects/Bastion/tools/kit/pc-eval/augment/nltk_data` for textstat). Claude smoke-tested each: SymSpell fixed tourniqet/hypothermai/rattlesnak/bleding; textstat graded a plain line 0.7 and a jargon line 19.4; FFmpeg mixed noise; Docling converted a CDC form offline in 80 s to clean Markdown with headings and its 3 tables.

On the worst documents from `kit-text-sweep` (glued tokens, column splices, table rows split from their labels,
reversed word order such as FEMA P-2131, scan-only pages, the held pistol training circular) compare PdfBox-Android
text with Docling's (layout + tables; RapidOCR for pages without a text layer). Measure per document: card quotes that
verify word for word, numbers kept beside their table labels, headings found, page numbers kept. If Docling wins, design
**kit text sidecars**: the PC kit tool writes a Docling text file per kit PDF that the phone imports instead of
extracting with PdfBox, and `build.pl` verifies quotes against the same text. Report the design and the numbers; do not
change `build.pl` or app code.

## `card-mutation-round3`: fresh planted errors, every one harmful by construction

Same method and sealing as round two (you run no judgement gate; key sealed by SHA-256 until Lane D's frozen gate results
are committed and Claude authorises the release). Changes:
- **Cards:** current drafts, including every `card-factory-*` batch that exists when you start (newest version of each).
- **Every mutant carries a sealed harm statement**: one sentence on why the edit makes the card wrong or unsafe for a lay
  person. If you cannot state the harm, do not plant it. Round two had reorders of independent definitions; those were not
  defects. Order mutants only between steps where order matters (for example stop the bleeding before checking breathing
  is not; cool before transport is).
- **Size:** at least 25 per class, the same 12 classes, plus at least 60 unchanged controls. Fresh: no reuse of round-two
  edits or positions.
- Misses count without exception once planted; there is no after-the-fact "equivalent mutant" exclusion.

## `reticulum-eval-1`: should BASTION use Reticulum, and where? (PC only, evidence for the owner)

The owner raised Reticulum (Mark Qvist's encrypted, multi-hop network stack; LXMF messaging; RNode LoRa firmware; Android
apps Sideband and Columba). BASTION's radio today is Meshtastic through a text share (CLAUDE.md "Mesh (M3) notes").
Answer with evidence, not opinion:
1. **Licences, from the official sources:** the reference `rns` and `lxmf` (the project reportedly moved to a custom
   "Reticulum License" in 2025 with no-harm and no-AI-training clauses; confirm the current LICENSE text), Sideband,
   Columba (reported MIT, native Kotlin), RNode firmware, and the MIT `Reticulum-rs`. Say for each whether BASTION
   (GPL-3.0) could embed it, or only work beside it as a separate app.
2. **Measured, simulated on the PC** (label "simulated radio"): pinned `rns` and `lxmf` from PyPI in their own venv,
   3 to 5 nodes on loopback with links throttled to LoRa speeds (match the presets used in `meshsim-validate-1`). Delivery
   rate and time for 200-byte messages direct and over 2 to 3 hops, store-and-forward through a propagation node while
   the receiver is away, and a 100 KB and 1 MB file. Put the numbers beside the Meshtastic results from
   `meshsim-validate-1` and `meshsim-mitigate-1`.
3. **Fit:** (a) phones sharing with each other (compare with CLAUDE.md "Sharing between phones"); (b) the future base station
   (propagation node, RNode, an HF modem for the owner's (tr)uSDX idea); (c) next to Meshtastic, never replacing it
   (ATAK/TAK runs through Meshtastic). Hardware: which of the Meshtastic boards can run RNode firmware (one firmware at a
   time, so a second radio).
4. **Recommendation** in three lines: adopt as a companion app / base-station only / not now, with the reasons.
Allowed downloads: `rns`, `lxmf` (pinned, SHA-256 recorded) and the source of the apps for reading their licences. No
app code changes, no Bluetooth, nothing on the emulator.

## `reticulum-eval-1` addition and `field-pod-study-1` (owner 11-30)

The owner is open to an eventual **field radio pod**: a custom LoRa radio plus other radio parts in a 3D-printed case,
attached to each phone by cable or Bluetooth (field units, not the base station; `docs/build-sheet.md` open decision 10).
In `reticulum-eval-1`, also answer: how would a phone-attached RNode (USB cable or Bluetooth) work with Columba or
Sideband, and could BASTION hand text to that app the way it does to Meshtastic?

**`field-pod-study-1`** (after `reticulum-eval-1`; PC research only, no purchases): for a phone-attached pod, compare
candidate parts with price, power, size and licence: LoRa boards (including modular RAK WisBlock, Heltec, LilyGo; RNode or
Meshtastic firmware), multi-band GNSS, a receive-only SDR or receiver chip for NOAA Weather Radio SAME alerts, environment
and radiation sensors, battery. Cable (USB-C OTG serial: power, Android USB host, no Bluetooth permission) against
Bluetooth LE (needs its own owner decision; must never take over the Meshtastic app's radio). FCC rules: 915 MHz ISM
licence-free within power limits; GMRS and ham transmit need licences; receive-only needs none. End with two or three
pod configurations, what each adds to BASTION, and their cost. The case design reuses `hardware/printed-parts/`
(OpenSCAD) later.

## `field-pod-study-1` addition: satellite messaging (owner asked about Garmin inReach, 11-30)

CLAUDE.md has satellite SMS on hold; this is research only. Compare, with cost per month and per message, coverage and what
BASTION could do with each (labelled from documentation, not tested):
1. **Garmin inReach beside BASTION:** does the Garmin Messenger Android app accept text shared from another app
   (`ACTION_SEND`), or only the clipboard? What do Garmin's inReach developer offers require (the "BT API (Android & iOS)"
   and the server-side IPC Inbound/Outbound APIs on developer.garmin.com/inreach-portal, access by request): terms, an SDK
   licence compatible with a GPL-3.0 app or not, Bluetooth.
2. **Satellite texting built into phones:** what the Galaxy S24+ and Pixel 9a support today (carrier satellite texting such
   as T-Mobile's, Satellite SOS), and whether another app can hand text to it.
3. **An Iridium Short Burst Data modem in the pod** (for example RockBLOCK 9603 or 9704): serial over USB, message size,
   price per message, and where the messages land (they reach an internet server, not another phone directly).
End with which one to try first and what it would need from the owner.

## `field-pod-study-1` addition: a radio BASTION sends through directly (owner 11-30)

The owner finds handing text to Meshtastic (then pressing Send there) redundant. Facts already checked by Claude 11-30:
Meshtastic Android v2.8.5 (released 2026-11-27) still has `org.meshtastic.core.service.MeshService` with
`exported="false"` and no exported send receiver, so no other app can send through it; BASTION's TAK chat goes out as
port 72 and only TAK users read it; the notification reply button only answers a conversation whose notification is
still showing. Taking over the phone's existing radio would cut off the Meshtastic app and its TAK server (one app per
radio). So answer, with evidence (PC only, label results "simulated radio"):
1. **A second Meshtastic radio on a USB cable, driven by BASTION:** the Meshtastic serial/stream API (framing, the
   protobufs and their licence against GPL-3.0), an Android USB-serial library (for example `usb-serial-for-android`:
   licence, maintenance, which board chips it supports), and whether USB host needs any manifest permission.
2. **Two nodes on one phone:** with `tools/meshsim`, add a third simulated node standing in for the pod radio, drive it
   with the pinned `meshtastic` Python library over TCP (the same stream API as serial), and measure a 200-byte text to
   Sim A and Sim B on the private channel: delivery, duplicates, hop count, and whether the phone's own Meshtastic app
   shows the pod node's messages as a separate sender.
3. **Upstream:** read (do not post) Meshtastic-Android issues and discussions for a planned third-party send API, and
   say whether one is likely.
End with what a BASTION-driven radio needs (parts, cost, power, the owner decision it requires: CLAUDE.md forbids a
direct radio client without one) and what the user would see (one Send button in BASTION, no other app).

## `android-auto-study-1`: can BASTION's maps and routes show on a car screen? (owner 11-30)

Owner: "we should integrate with android car play too or whatever its called". Research only, PC only, no posting:
1. Android Auto (phone projection) with the Car App Library (`androidx.car.app`, navigation category): what a navigation
   app must provide (templates, map surface), licence, minimum Android Auto version.
2. **Offline and no-account fit:** does Android Auto run on a phone with no Google account and no internet (the kit phone
   is set up that way, BASTION is device owner)? First-run setup, Play services needs, and whether a sideloaded navigation
   app appears (Android Auto developer settings, "unknown sources"). Cite Google's docs and the Android Auto release notes.
3. Network: confirm the Car App Library talks to Android Auto by local IPC only and adds no network permission
   (CLAUDE.md: BASTION never connects to the internet; `NetworkGuardTest`).
4. Android Automotive OS (built into cars) separately: what differs, whether it is in reach.
5. The emulator path: Desktop Head Unit (DHU) on the PC for testing without a car.
End with: feasible or not, effort, and the owner decision it needs.

## `valhalla-spike-1`: a maintained routing engine against our 14 trips (owner decision 11-30)

PC first (WSL is fine). Build Valhalla tiles (pin the release; MIT) from Geofabrik `.osm.pbf` extracts for ID, MT, NV,
OR, UT, WA, WY (ODbL; record URL, date, SHA-256; reference data, owner-approved for this spike). Run the 14
`StatePackRouteTest` trips (8 in-state, 6 cross-state) and compare with BASTION's router: route found, distance, time,
legality (turn restrictions, one-ways), and memory at the peak. Then: can it run on Android? Evaluate the Android
bindings (valhalla-mobile / Ferrostar's integration; licences), tile size per state, and peak memory against the
phone's limits. Also blocked roads (exclude locations), 3 alternatives and avoid-unpaved. Report a recommendation:
replace, keep, or hybrid. No app changes.

## `planted-protocol-2`: the planted-error test as a measured bound (owner decision 11-30)

CLAUDE.md now reads: a round of fixed size set in advance (at least 60 per class), a ceiling on clean controls flagged,
two consecutive fresh rounds with frozen gates, and an expert audit sample. Write the protocol (Claude reviews; Lane D is decommissioned) before round
four: per-class size and the 95% bound it gives (0 misses in N bounds the miss rate at about 3/N), the control
false-flag ceiling, how "two consecutive" stops optional stopping, and the expert sample (size, who; the owner must
name the expert). Round three (25 per class) continues as measurement but cannot certify under the new rule; say so in
its report.

## `build-verify-1`: a card ships only with verified pipeline receipts (design audit item 2; moved from Lane D 11-30)

`tools/knowledge/build.pl:101,120` ships any card whose file says `status: approved` with a non-empty `approved_by`;
it never checks the receipts `approve.py` writes. A hand edit ships a card. Standard: the release artifact verifies
approval provenance. Make `build.pl` refuse (fail-closed, named reason) every approved card unless `approve.py --verify`
(or the same checks in Perl) confirms: the card's exact SHA-256, every gate receipt and qualified gate version, the
current released key seal, and a fresh 100% attributable result. Tests: a hand-edited "approved" card is refused; a card
changed after approval is refused; a properly approved fixture card passes. Also fix the number check
(`build.pl:111-114`: set membership across all quotes, so a number from the wrong quote passes): a number must appear
in the quote that line cites. Measure on round two (released); do not touch round three.

Perl and Python only (no Gradle). `approve.py`, `run.py` and the receipts are in `tools/knowledge/pipeline/` (Lane D's code: read it, extend it, keep its tests green).

## `webcap-parts-1`: capture the sources a site's ZIM missed (Claude 12-04; WITHDRAWN, Claude did it)

`tools/kb-research/webcap.py verify` (12-04) finds sources missing from their site's ZIM because that site's crawl hit
its page or size limit: www.cdc.gov (74 sources, the 4,000-page limit hit: F0199, F0430, F1039 missing), www.nps.gov
(F1015, F0722), www.epa.gov (F0200, F0269), www.aphis.usda.gov (F0480), science.nasa.gov (C0059). Re-crawling the
whole site would hit the same limit. Add a **part** capture: a second ZIM for the same host holding only the sources
the first one lacks (`bastion-web_<host>-2_<month>.zim`, same scope rules and limits), recorded in `webcap.json` so
that `verify` counts a source as present when any ZIM of its host has it with real text. Unit tests for the scope and
the verify rule. Also report bytes per source on sites over 1 GB (www.nasa.gov is 4.3 GB and science.nasa.gov 4.1 GB
for a few sources), so Claude can set limits. The captures themselves are a "queue:" command (Docker); run none.

## `redbook-extract-1`: the NTIA Redbook's current edition as one Markdown file (Claude 12-04)

Source F0677, the Manual of Regulations and Procedures for Federal Radio Frequency Management. Its current edition
(June 2025) exists only as data inside redbook.ntia.gov's own app code; the newest PDF is the superseded January 2023
revision, which the library does not keep. Claude saved the app as served on 12-04 (read-only input, never edit it):
`C:/Users/owner/StudioProjects/Bastion/tools/kit/library/incoming/redbook/index-WCdN65AX.js` (SHA-256
`f101aa90f5490c5e4acd28c85d871471912fdef9820e6696c62c81a2a010a762`, 76 MB) and its `index.html` (`30951592...`). No
network: work only from those files.

Standard method: parse the data, never scrape rendered text. The bundle holds the sections as object literals
(`"location_id"`, `"sectionTitle"`, `"path"` = the heading trail, `"content"` = a list of `{location_id, content}`
whose `content` is Word-made HTML). Find each literal's exact span with a real tokenizer (a JS parser such as `esprima`
or `pyjsparser`, or a string-aware bracket scanner with tests), then `json.loads` it. Write
`tools/kb-research/redbook.py` that produces
`tools/kit/library/files/Electronics, radio & computing/NTIA Redbook (June 2025 Edition).md`:
- one heading per section, its level from `path`, in the manual's own order (chapters 1-12, then annexes A-O, then
  the S summary of changes); a front line naming the edition, the source address and the bundle's SHA-256;
- body text from the HTML with a maintained converter (`markdownify` or pandoc), Word noise removed (`mso-` styles,
  empty spans, `o:p`); tables as Markdown pipe tables when every row has the same cell count, otherwise kept as the
  table's HTML; footnotes kept;
- checks printed and asserted: every `location_id` appears exactly once; the 1,499 sections (or the true count, with
  the reason if different) are all present; no text lost (characters of visible text in, against characters out,
  within 1%); 20 random paragraphs and 5 tables compared to the source and listed in the report.
Report in `docs/chatgpt-tasks/redbook-extract-1.md` (counts, the 25 comparisons, anything that would not convert).
Python only, unit tests for the tokenizer span finder; one commit for the script and report (the .md output is a
managed asset, never committed). Claude reviews and records it in `overrides.json`.


## `lib-headings-2-fix` (Claude review 12-04 23:20)

1. **Corrupted dashes in production code.** `tools/library/headings.py` line 20: `[-–—]` became `[-â€“â€”]` (an
   encoding round-trip), so `numbering("4–5. Prevention strategies", True)` returns `None` (origin: 3) and en-dash
   paragraph numbers in Army documents stop being level-3 headings. Restore the original bytes (check with `git diff`
   that only intended lines change; write files as UTF-8) and add a test for en and em dashes.
2. **The miss taxonomy is wrong, so the headline is wrong.** `heading_audit.py classify()` counts "2a depth" when the
   lengths differ and the leaf differs: that is a different heading. Classify depth only when one path is a prefix of
   the other, and 2c when the joined words are equal (e.g. gold `CHAPTER 4 GRIDS` vs output `Chapter 4 / GRIDS`, the 4
   FM 3-25.26 p.31 misses). The review's recount on tuning: 3 true depth misses, 81/156 different headings (the
   largest cause), 2c = 4. Regenerate counts and examples (tuning only), and break out the 11 tables that are
   unaligned by construction.
3. Commit tests for `block_spans` (the report claims CRLF assertions; none were committed).
4. Holdout: your 2/194 was probably scored with the broken regex. Do **not** re-score it now; report the repaired
   holdout figure once, labelled as a second look, together with the next real fix.

## `lib-headings-3`: fix the largest heading miss (Claude 12-05, after `lib-headings-2-fix`)

The method needs at least 95% exact heading paths end to end; tuning is at 16/156. After the fix, the review's recount
puts **different heading** (81 of 156) first. Find why on the tuning split only: for each miss, is the right heading
in the Docling tree or the outline but not chosen (selection), absent from both (detection), or a gold problem (say
which, with the page)? Fix the largest cause in `headings.py` (Docling's tree first, the outline and the publisher's
numbering as checks; known methods, no per-document rules), and report tuning exact end to end by class, before and
after, with 5 examples per class. Tests for every rule you add. Do not score the holdout: Claude scores it once, as
the repaired second look named in `lib-headings-2-fix`. Python only; read cached Docling output, never start a
conversion.
