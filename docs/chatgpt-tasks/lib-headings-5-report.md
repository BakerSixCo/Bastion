# lib-headings-5 report (Claude, 2026-12-07)

Branch `claude/lib-headings-5` (lane C's `chatgpt/lib-headings-4`, rebased on `claude/hello-e9r4rq`). Task:
`tasks/lib-headings-4-fix.md`. **Stopped** by the coordinator after the method trinity (3/3, 12-07): 95% exact heading
detection is the wrong gate, and PDFs move to phase 2 (publisher outline and printed TOC, boundary-correctness gate).
This report closes the work: what was done, the tuning numbers, the structure census and a phase-2 plan.

Every number is **measured on PC**, on the **tuning** partition only (156 passages, 30 pages, 13 documents). **The
holdout was not scored.** No export was written (see Export).

## Commits

| Commit | Unit |
|---|---|
| 4d15e097 | Fix 1: leaf numbers count in the 2b and 2c miss classes ("4-1. Purpose" vs "4-2. Purpose" is 2d) |
| f646031c | Fix 2: the cover title matches a heading exactly, never by suffix; multi-root outline exemption tested |
| 10f6adc9 | Fix 3: the run-in colon rule applies only to proposed headings, never to the outline's own entries |
| cf945365 | Fix 4: the outline decides only the depths it covers (unlisted headings allowed below an outline leaf); a 12+ word sentence ending in "." is a callout |
| 97202d10 | Fix 5: publication title on scanned covers (archive notice → caption title) and two-line cover blocks |
| dfb49e19 | Fix 6: one path convention (paths start below the document title); 42 recorded tuning-gold corrections (`parse-sample/tuning-corrections.json`, fail-closed loader) |
| c926231f | Fix 7 (WIP): Docling section records (`sections.py`) and reading-order heading assignment; `heading_audit --records docling` |
| 74570cfc, 695ea968 | `structure_census.py`: outline and printed-TOC counts by code (then a linear entry parser) |
| (this commit) | This report |

Tests: `test_heading_audit.py` 25/25 and `test_sections.py` 10/10, run with `python -I` (measured on PC).

## Tuning exact, by miss class

| Class | Lane 4 (PDFium harness, frozen gold) | Fixes 1–6 (PDFium harness, corrected gold) | Fix 7: Docling records |
|---|---:|---:|---:|
| exact | **51** | **64** | **80** |
| 2a depth | 10 | 11 | 6 |
| 2b ancestor | 25 | 24 | 28 |
| 2d heading | 30 | 30 | 18 |
| 2d ambiguous paths | 2 | 2 | 1 |
| 1 unaligned | 27 | 14 | 22 |
| 1 unaligned table (no table record) | 11 | 11 | 1 |
| total | 156 | 156 | 156 |

Gate: 149/156 (95%). Not reached: 80/156 (51%). Steps on the PDFium harness: fixes 1–3 changed nothing on tuning
(51), fix 4 gave 57, fix 5 61, fix 6 64. Lane 4's code cannot be run on Docling records (it had no record builder).
All 13 tuning documents are fully converted by Docling; none is missing.

Docling records, per document: FM 3-25.26 9/9, TB MED 508 17/19, Butter 10/11, HHS 15/19, Finding Your Way 17/23,
Planning 5/9, Home Canning 4/7, Analgesia 3/9, Airway 0/11, USCG 0/11, Mending 0/19, WHO BEC 0/8, WHO Sanitary 0/1.

### What the remaining 76 misses are (quoted, gold → output)

1. **Structure the method did not take from the publisher (no outline; a printed TOC would decide)**, 24:
   - Mending (no bookmarks; TOC on p.3 lists "Save mending" and "Patching and darning pointers" as siblings by
     indent): `Patching and Darning Pointers / Darns` → `Save Mending / Patching and Darning Pointers / Suit Mend to
     Break / Darns` (13 passages, one wrong parent; Butter has the same case once).
   - Airway CPG (no bookmarks; TOC on p.1): `SUCTION, OXYGEN, AIRWAY, … & OTHER EQUIPMENT / SUCTION` →
     `Airway Management Adjuncts / SUCTION` (10 passages).
2. **The gold disagrees with the publisher's own structure**, 18:
   - USCG: the outline and the type (14 pt) put `Life Jackets (33 CFR 175, Subpart B)` under `Equipment
     Requirements`, and `Safe Loading (33 CFR 183, subpart C)` under `Safety and Survival Tips`; the gold omits those
     parents (11 passages).
   - HHS: the printed TOC (p.3) lists `Plan for Continuity of Operations…` and `Support the Development of
     Individual Emergency Plans` as siblings of `Overall Planning Considerations…`; the gold nests them (3).
   - Finding Your Way: the gold makes the run-in label `Taking a compass bearing from a map:` a heading (3), and its
     warning includes the heading `A Word of Caution` (1).
3. **Layout segmentation, not headings**, 23 (`1 unaligned` and the table): one Docling table swallows WHO BEC
   p.35's prose and warning; the figure text of Mending p.8 and Analgesia p.9's appendix rows do not align with the
   gold passages.
4. **Wrong headings from type or the layout model**, 11: WHO BEC `Write the definition using the Glossary at the back of the
   workbook.` and a two-line module title cut to `Module 1: The ABCDE and`; WHO Sanitary `Section C. Refer also to
   the Technical fact sheet…` (a numbered sentence); TB MED `j. Clothing.` one level too deep (2); Home Canning
   front matter `Acknowledgments` used as a heading (2).

### Why 95% exact is the wrong gate (evidence)

- A passage-level score counts one boundary error many times: one wrong parent in Mending costs 13 passages, one in
  Airway 10, one in USCG 11. Three structure decisions are 34 of the 76 misses.
- 18 misses are the gold disagreeing with the publisher's own outline or printed TOC. A gate on the gold's
  ancestry measures agreement with a judgement, not with the document.
- Cards need the quoted section's start and end to be right; the ancestor titles above it are a label. The gate
  should measure boundaries, which is what the trinity chose.

## Export

**Not written.** The work stopped before the exporter, and no accepted tree exists. `sections.py` rows already carry
the pack.py contract: doc, sha256, kind, pages, printed, ocr, text, path, boxes (PDF points, bottom-left), and for
tables cells, cell_boxes (spans repeat; empty cells null) and caption; role `footnote` / `caption` / `figure` /
`title`; plus `docling_agrees`. Still missing: the per-PDF JSONL plus manifest (`schemaVersion: 0`,
`parser_versions`, `sections_sha256`) and an `accepted` flag set only by the phase-2 gate.

## Findings for other lanes (measured on PC, tuning documents)

- **Card builder bug:** `source_cards.PdfText` keeps PDFium's line-end hyphen (character code 2) as a character, so
  `text_key` sees `\x02` where the tree has `-`. Every row with a hyphenated line break would fail the parse check.
  Map code 2 (`FPDFText_IsHyphen`) to `-`.
- **Docling text is normalised:** it joins words hyphenated at a line end, straightens curly quotes, and drops list
  markers in `text` (`orig` keeps them). It must not be shown as the publisher's text. `sections.py` takes the
  characters from PDFium inside Docling's boxes and uses Docling's text only as a cross-check: 1,507 of 1,644
  checked rows agree.
- **Coverage:** 1,602 alphanumeric characters in the body band of the tuning documents' pages fall outside every
  Docling box. The card builder's coverage check will flag them, which is the intended fail-closed behaviour.

## Structure census

The census is `tools/library/structure_census.py`, measured on PC on 2026-12-07 while the Docling conversion was still
running. It uses code only, with no models:
- **Outlines:** PDFium's bookmark API, over every phone-plan PDF.
- **Printed TOCs:** read from the cached Docling output of fully converted documents. The census looks for a
  "Contents" heading or a Docling `document_index` table in the first 30 pages, then parses title and page entries
  token by token.
- **Reconcilable:** at least half of a TOC's entries name a heading that Docling found later in the document.

The definitions are fixed in the module docstring. Output: `tools/library/out/structure-census.json` (generated, not
committed).

| Count | Library (phone plan) | Tuning |
|---|---:|---:|
| PDFs | 1,879 | 13 |
| PDF not found at its plan path on this PC | 91 | 0 |
| Outline: at least one bookmark | 699 | 7 |
| Usable outline: 3+ bookmarks resolving to 2+ pages | 644 | 7 |
| Fully converted by Docling (TOCs are counted on these) | 1,696 | 13 |
| Converted, with a usable outline | 549 | 7 |
| Printed TOC found | 710 | 10 |
| Parseable printed TOC: 3+ title and page entries | 644 | 10 |
| Reconcilable printed TOC: half its entries name a later heading | 378 | 8 |
| Converted, with a usable outline or a reconcilable TOC | 677 | 10 |
| Converted, with neither | 1,019 | 3 |

Of the converted documents that have a readable PDF and a usable source:
- **both an outline and a TOC:** 250;
- **outline only:** 299;
- **TOC only:** 118.

The 982 with neither, by length:
- 260 have 1–4 pages;
- 467 have 5–20 pages;
- 191 have 21–100 pages;
- 64 have more than 100 pages.

So most documents without structure are short fact sheets, where one document or one page is a natural unit.

Tuning documents:
- **Usable outline:** FM 3-25.26, TB MED 508, HHS, Analgesia, USCG, Planning and WHO Sanitary.
- **TOC only:** Airway (24 entries, 23 reconciled), Mending (34, 25) and WHO BEC (11, 9).
- **Neither:** Butter (TOC 16 entries, 4 reconciled: OCR text), Finding Your Way (2 pages) and Home Canning 2009
  (129 entries, 4 reconciled).

The reconcilable count is a **lower bound**. The parser does not handle multi-line entries or chapter-page numbers
split across tokens, and OCR text spoils matches.

## Phase-2 plan: outline and TOC first, boundary-correctness gate

**Goal.** A PDF section card exists only where the section's start and end are verified against the publisher's own
structure. Every other passage stays an ordinary library result (the page-range fallback is decided at phase 2, as
the trinity noted).

**Sources** (code only, no models), in this order:
1. **Outline:** PDFium bookmarks, with title, level, destination page, and y when the destination carries one.
2. **Printed TOC:** a Docling `document_index` table or a "Contents" page in the first 30 pages. Each entry is a title,
   a printed page and a level (indent clusters or the publisher's numbering). The printed page maps to the file page
   through `/PageLabels`, or through the folio printed in the running head or foot (Docling furniture). The map is
   checked on every entry.
3. **Visible headings:** Docling `section_header` blocks, with PDFium text, size and weight. They locate an entry on
   its page and never add a boundary of their own.

**Reconciliation.** An entry is *verified* when all of these hold:
- a visible heading on its destination page has its title (same words after case, space and dash normalisation;
  equal publisher numbers when both carry one);
- the page agrees with the printed folio;
- where a document has both an outline and a TOC, they agree on title, page and level.

Any disagreement leaves the entry unverified and reported. It is never guessed. The gold conflicts above (USCG, HHS)
are this kind of case, and the publisher's structure wins.

**Boundaries.** A section runs from a verified entry's heading (page, y, and reading order from `sections.py`) to the
next verified entry at the same or a higher level. A section without a verified end gets no card. Headings below the
deepest verified level stay inside their section's text as labels, not boundaries.

**Gate: boundary correctness.** The gold is sampled sections with their true start and end (page plus first and last
words). It is drafted without the method, then frozen and sealed before tuning, and split by document family as now.
- **Wrong verified boundary** (gated): a boundary marked verified that is off by any block, at the start or the end.
  The gate is 0 observed with a 95% upper bound of 1% or less, so about 300 verified boundaries checked with none
  wrong.
- **Coverage:** the share of gold sections that get a verified boundary. It is reported per family, with a preset
  minimum so that an empty output cannot pass.
- **Disagreements** are counted by kind (outline vs TOC, TOC vs folio, heading not found) and reported.
- The holdout is scored once, by Claude, after the corpus, sampling plan, scorer and threshold are frozen.

**Reuse.**
- `sections.py` rows supply the content inside verified boundaries: PDFium text in Docling boxes, tables with cell
  boxes, and footnote roles.
- `structure_census.py` picks the documents.
- The heading-path audit and its 95% gate retire.
- The exporter writes the v0 tree, with `accepted` set only by the boundary gate's report.

**Order of work:**
1. TOC parser and printed-page map, with tests.
2. Reconciliation and the boundary builder.
3. Boundary gold for about 40 tuning sections, then the sealed sample.
4. The exporter.
5. The holdout, once.

**Where it cannot work.** Documents with neither a usable outline nor a reconcilable TOC get no section cards in
phase 2: 1,019 of the 1,696 converted, three quarters of them 20 pages or shorter. For those, the page-range fallback
(trinity 2/3, decided at phase 2) is the candidate: one verified page or one short document as the unit, with the
same boundary gate.

## Open questions

1. **Phase-2 gold follows the publisher.** Where the frozen heading gold contradicts the outline or the printed TOC
   (USCG, HHS, Finding Your Way above), the boundary gold should follow the publisher's structure. Confirm before
   drafting it.
2. **Documents without structure.** Use the page-range fallback (verified page or short document as the unit), or
   keep them as library results only? Decided at phase 2.
3. **Card builder.** Fix the PDFium hyphen (code 2) in `source_cards.PdfText` before any PDF card run.
4. **`sections.py` as phase 2's content layer.** Docling sometimes swallows prose into a table (WHO BEC p.35), and
   1,602 characters on tuning pages fall outside every box. Both are flagged by the card builder's checks, not fixed
   here.
