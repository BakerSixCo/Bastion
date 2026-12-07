# source-cards-1 report: source cards with code gates (2026-12-07)

**Status note (WIP, stopped at the usage limit, 2026-12-07).** Done and committed:
- the HTML input path (html_tree imported, not copied, with a fresh `check()` at build time);
- medical per unit, with a fail-safe: every unit is medical when all of a document's register areas are medical;
- 87 medical terms, as data with tests;
- fail-closed register flags and scope;
- the lead-in patterns;
- skipped media fails Whole;
- unresolved opening references fail Stands alone;
- 54 unit tests, all passing (measured on the PC, `.venv-docling`).

The full planted-defect run on `3daae809` passed. All 20 PDF classes and 10 HTML classes caught 60/60 by the gate meant for each, 100 clean controls had 0 rejected, and there were 0 twin failures (measured on the PC). A rerun on `de88b15b` exited 0. **No plant run has been done on the last two commits** (`8f6895d3`, all-medical fail-safe; `75d95a28`, terms).

The HTML pilot ran on 48 pages at `3daae809` (measured on the PC). It made 341 units and 184 cards; nothing went to page-only.

| Gate | Units rejected |
|---|---:|
| Whole (all skipped media: 81 own images, 36 inherited, 19 video or iframe; many are decorative photos whose alt text marks them as informative) | 92 |
| Rights (all 11 MedlinePlus pages: the register's thirdParty "path" is a description, not a heading path; plus flags and scope) | 70 |
| Current (register flags or "not carded" scope) | 40 |
| Stands alone (cross-reference lead-ins such as "the tables below" and "listed above") | 13 |
| Input (the 2 PDF entries) | 2 |

Ten random passing cards were read. They raised these points:
- a links-only "More information" section passes;
- footnote marks are glued to words ("symptoms:12");
- a "Don't:" heading needs its path shown.

The medical audit used Docling units and seed 20261207:
- The first draw of 30 cleared units held 1 medical miss.
- The second draw held 1 more.
- Reading all 72 units cleared in WHO BEC and ATP 4-02.11 found about 45 medical, so the all-medical fail-safe was added.

Not done:
- this report's body below, which is still round 1;
- a plant run and pilot rerun on the final commits;
- a third audit draw;
- the queued items: PDFium's line-end hyphen; the phone metadata fields on cards; any non-default `scope` counting as not carded.

**Result:** the builder, its seven gates and the planted-defect test are done. Every planted defect was caught by
the gate meant for it, and no clean control was rejected (measured on the PC, on generated fixture PDFs). **The
first-aid pilot is blocked:** there is no accepted section tree and no full overlap map yet, and the one lay
first-aid source has no `rights` record. As the task says, this is a blocker report, so the work stops after the
plant test.

Branch `claude/source-cards-1` (built by Claude, not the ChatGPT lane; `checkin.py` was not used).

## What was built

| File | What it is |
|---|---|
| `tools/knowledge/source_cards.py` | The builder (`build`) and a read-only `readiness` report of what the pilot lacks |
| `tools/knowledge/source-card-patterns.json` | Cross-reference and inherited-context patterns, as data |
| `tools/knowledge/source_cards_plants.py` | The planted-defect test (the release gate for the code) |
| `tools/knowledge/test_source_cards.py` | Unit tests: every pattern, the comparison key, each gate's rules, the build outputs |
| `tools/library/pack.py` | Input checks split into functions (`accepted_inputs`, `overlap_relations`, `section_file`) so the builder reuses them; `build()` is unchanged in behaviour |

**Input** is what `tools/library/pack.py` reads: the accepted tree index, the full overlap map, the register and the
phone plan, checked by the same functions (`accepted_inputs`, `section_file`, `checked_sections`, `source_entry`).

**Unit:** the rows of one document with the same heading path, consecutive in reading order. Tables and lists come
whole. Its **inherited context**:
- every row at a parent or chapter path that is a `warning` row, or that matches an inherited-context pattern
  (signal word, prohibition, contraindication, population or age limit, prerequisite);
- every footnote on the unit's pages whose mark appears in the text the card shows.

A footnote is a row with `role: "footnote"`, or a prose row that starts with a footnote mark. There is no word
limit; `words` counts the rows and the inherited context.

**Output:** `tools/knowledge/source-cards/<id>.json`, one per unit that passes every gate. It has the fields the
task lists, plus `title` and `publisher` for the source line. `asks` is empty. Also:
- `manifest.json`: input SHA-256s, the parse engine and per-gate counts;
- `source-cards-rejects.jsonl`: one line per unit and failed gate, with the reasons;
- `source-cards-page-only.json`: documents that fail the parse check.

The output folder holds exactly one run's cards; stale card files are removed.

**Gates.** All are code, and all fail closed: a gate that raises an error rejects the unit.

| Gate | Fails when |
|---|---|
| Verbatim | Any of these differ from the tree export: a row's text, kind, cells or path; an inherited row's path or pages; the pages, printed labels or boxes. Or: the tree, register and PDF SHA-256 disagree; the PDF is missing; the title, publisher or edition differ from the register. |
| Parse check | A row's text, a table cell's text inside its own cell box, or the rows' order disagrees with PDFium's text layer (details below). Also: a cell spans a column gap it does not declare; table text falls outside every cell; page text sits outside every row's box (a lost footnote or paragraph); a row has no page box. Any failure in a document fails all of its units and lists it for page-only display. |
| Whole | A row of the section is missing, extra, repeated or out of order. Or: the section is split into separate places; a table or list is partial; an inherited row or footnote is left out, extra or out of order; the rows sit under no heading. |
| Stands alone | A cross-reference in any shown row (inherited rows included) does not resolve inside the unit (patterns below). |
| Current | A row's label, or the unit's label, is not `current` or `only-source`. Or: an inherited row is `historic` or `older-guidance`; any OCR row; the register flags the source historic, outdated, superseded, rescinded or withdrawn; a subject has `outdated` evidence. |
| Audience | A medical source (any subject area in `MEDICAL`, read from `tools/kit/test_kit.py`) whose audience is not `lay`. Or: a `clinician` source; no audience stated; no subject areas. Non-medical units from `trained` and `official` sources pass and carry their label. |
| Rights | The register has no `rights` object, or it lacks `basis`, `attribution` or a `thirdParty` list. Or: a third-party text item has no locator, or its pages, heading path or text fall in the unit. Or: the register flags `licence-unconfirmed`, `owner-copy-rights-unconfirmed` or `third-party-sections`. Image-only third-party items do not block text cards. |

### Parse check: which independent extraction

The parse check uses **PDFium** through **pypdfium2 5.15.2**, which is already pinned in `tools/requirements.txt`.

Why it is independent: Docling's default PDF backend takes its words from **docling-parse**, IBM's own C++ parser,
and TableFormer's cells are matched to those words. PDFium is Google's PDF engine, a separate code base. The check
compares characters, using the centre of each character, inside each row's page boxes and each table cell's box.

This departs from the task, which named `pdftotext -layout` or pypdf:
- **pdftotext:** the copy on the PC is Xpdf 4.06, which writes text without coordinates. Text without coordinates
  cannot be matched to one row's box or one table cell, so it cannot catch shifted cells or merged columns.
- **pypdf:** not installed, and this task installs nothing.

The comparison key (`text_key`) tolerates only extraction differences. Every letter, digit, unit symbol and minus
sign must agree. The tolerated differences:
- white space;
- NFKC compatibility forms (ligatures, superscripts);
- soft hyphens;
- dash, quote and bullet variants;
- a hyphen between two letters (a word broken at a line end).

Both engines read the same text layer. So a PDF whose glyphs do not match their Unicode passes both; catching that
needs the page image.

### Stands alone: pattern data

`source-card-patterns.json` holds 21 cross-reference patterns with 64 examples and 46 non-examples, and 5
inherited-context patterns with 22 examples and 11 non-examples. Each pattern's examples and non-examples are tests.

Each cross-reference pattern has one resolve rule:

| Rule | Resolves when | Patterns |
|---|---|---|
| `own-heading` | The number is the unit's own heading number | paragraph, section, chapter, appendix |
| `caption-in-unit` | "Table N" is captioned in the unit | table |
| `caption-on-pages` | The figure's caption is on the unit's pages (the original page is shown) | figure |
| `printed-page` | The page is one of the unit's printed pages | page |
| `step-in-unit` | Step N is in the unit's own rows | step |
| `later-row` | A row of the unit's own text (not a footnote) comes after the reference | "below", "that follow" |
| `never` | Never resolves | "above", "as described in", "previous/next section", "aforementioned", "described later", "see also", "see the section on", "see 'Title'", another publication |

Backward references ("the steps above") always count as dangling: when a unit starts below the referenced text, the
target lies outside it. This is strict by design. A section that says "above" about text inside itself is rejected;
that is a known false-reject source.

## Planted-defect test

Measured on the PC, 2026-12-07:

```
tools\.venv\Scripts\python -I tools/knowledge/source_cards_plants.py --seed 20261207 --per-class 60 --controls 100
```

It ran in 1 min 33 s and exited 0.

**The fixture library.** 36 generated PDFs, written as real PDF files:
- half are first-aid (lay); the rest are navigation, survival or preparedness (lay, trained or official);
- they have chapters, sections and subsections, prose, warnings, numbered and bulleted lists, captioned tables with
  empty cells, and footnotes;
- the rows a correct parser would export come with each PDF, plus register entries with rights and overlap labels.

`source_cards.py build` turned all **660 of 660** clean units into cards. Those cards are the pool the defects are
planted in.

**How defects are planted.** Each defect goes where a real error would arise:
- Parse corruption is planted in the tree export; the PDF is unchanged.
- A dangling cross-reference is written into the PDF and the tree alike, so only Stands alone can see it.
- Register defects (historic, audience, rights) are planted in the register entry.
- Card defects (word, number, row, order, table) are planted in the card.

A plant counts as caught only if **the gate meant for its class** rejects it.

The task's 13 classes appear as 15 rows: parse corruption is planted as its three named kinds, 60 each.

| Class | Gate meant for it | Planted | Base units | Caught | Other gates that also fired |
|---|---|---:|---:|---:|---|
| changed word | Verbatim | 60 | 60 | 60 (100%) | Parse check 60, Stands alone 1 |
| changed number | Verbatim | 60 | 60 | 60 (100%) | Parse check 60, Stands alone 2 |
| dropped row | Whole | 60 | 60 | 60 (100%) | Verbatim 60, Current 5, Stands alone 2 |
| dropped warning | Whole | 60 | 60 | 60 (100%) | Verbatim 60, Current 2 |
| dropped inherited warning | Whole | 60 | 60 | 60 (100%) | none |
| rows out of order | Whole | 60 | 60 | 60 (100%) | Parse check 60, Verbatim 60, Stands alone 8 |
| truncated table | Whole | 60 | 60 | 60 (100%) | Parse check 60, Verbatim 60 |
| parse corruption: shifted table cells | Parse check | 60 | 60 | 60 (100%) | none |
| parse corruption: lost footnote | Parse check | 60 | 60 | 60 (100%) | none |
| parse corruption: merged column | Parse check | 60 | 60 | 60 (100%) | none |
| dangling cross-reference | Stands alone | 60 | 60 | 60 (100%) | none |
| historic label | Current | 60 | 60 | 60 (100%) | none |
| OCR row | Current | 60 | 60 | 60 (100%) | none |
| non-lay source | Audience | 60 | 60 | 60 (100%) | none |
| missing rights | Rights | 60 | 60 | 60 (100%) | none |

**Clean controls:** 100 units drawn from 12 separately generated fixture documents (another seed); **0 rejected.**

**Variants planted** (from the result JSON):

| Class | Variants |
|---|---|
| changed word | prose 40, warning 16, list 4 |
| changed number | prose 42, table cell 13, list 5 |
| dropped row | prose 48, list 6, table 6 |
| dropped inherited warning | warning 54, inherited caution in prose 6 |
| rows out of order | adjacent rows swapped 32, rows apart swapped 28 |
| shifted table cells | one column moved down a row: column 1 23, column 2 21, column 3 13, column 4 3 |
| merged column | columns 1+2 32, 2+3 22, 3+4 6 |
| dangling cross-reference | 20 phrasings, 3 each: paragraph, section, chapter, appendix, table, figure, page and step numbers; "above", "below" (2), "as described earlier", "previous section", "next chapter", "described later", "aforementioned", "see also", "the section on", a quoted title, another publication |
| historic label | overlap label 20, register flag 20, subject outdated 20 |
| OCR row | prose 42, list 6, table 6, warning 6 |
| non-lay source | medical trained 15, medical official 15, medical clinician 15, non-medical clinician 15 |
| missing rights | no rights 9, no basis 9, no attribution 9, no third-party list 9, third-party text on the unit's page 8, third party without a locator 8, licence-unconfirmed flag 8 |

**Why other gates also fired.** These are expected; none is the counted catch.
- A changed word or number also disagrees with the PDF (Parse check). Where it hits a table caption, "Use Table N"
  no longer resolves (Stands alone).
- A dropped or reordered row also changes the card's pages, boxes or label against the tree (Verbatim, Current).
  Moving "the steps below" after its list leaves it pointing at nothing (Stands alone).
- Parse corruption, a dangling cross-reference and register defects fire only their own gate, by construction.

**A bug the plants found during development, now fixed:** in `resolve_later_row`, a footnote row after "below"
had counted as its target. Footnotes are now excluded.

## Pilot (first aid): blocked

Measured on the PC on 2026-12-07 (`source_cards.py readiness --subject first-aid`, against the main checkout's
library outputs and phone plan). There is no accepted section tree (`tools/library/out/accepted-tree/`) and no full
overlap map (`tools/library/out/overlap.json`). So no document of any subject can be built yet, and the pilot
counts, rejects and 10 sample units do not exist.

The register lists 11 documents with the `first-aid` subject area. Only one is lay-audience:

| Register id | Audience | Phone plan | Docling JSON | Accepted tree | Overlap labels | `rights` |
|---|---|---|---|---|---|---|
| doc-fema-are-you-ready-p-2064-2020 | **lay** | yes | yes | no | no | **missing** |
| doc-army-atp-4-02-11-casualty-response-tccc-first-aid-2026 | trained | yes | yes | no | no | missing |
| doc-hhs-ships-medicine-chest-medical-aid-at-sea-2003 | trained | yes | yes | no | no | missing |
| nwcg-irpg-incident-response-pocket-guide-pms-461-2025 | trained | yes | yes | no | no | missing |
| doc-who-icrc-basic-emergency-care-2018 | trained | yes | yes | no | no | missing |
| army-atp-3-50-21-survival-2018 | trained | yes | yes | no | no | missing |
| army-tc-3-21-76-ranger-handbook-2025 | trained | yes | yes | no | no | missing |
| army-tc-3-21-75-warrior-ethos-soldier-combat-skills-2013 | trained | yes | yes | no | no | missing |
| lib-f0101-5b4c0b9b81d0 (NWCG wildland fire first aid, 2023) | trained | yes | yes | no | no | missing |
| lib-gf-ifrc-first-aid-guidelines-eed67bdff38c (IFRC 2025) | trained | yes | no | no | no | missing |
| lib-f0364-ca297bbc329c (CERT participant manual, 2019) | trained | yes | yes | no | no | missing |

What the pilot still needs:
1. **An accepted v0 section tree and a full overlap map** that include FEMA P-2064. That is the library-pack chain
   (`lib-headings-*`, `lib-overlap-*`).
2. **`rights` for FEMA P-2064 in `tools/kit/sources.json`:** `basis`, `attribution`, and `thirdParty`. Its
   `licence` text today is "US government work (public domain)". That is a statement, not a recorded basis,
   attribution, or check for third-party material, so the gate rejects it. Rights were not guessed. The register
   shape is `lay-sources-1`'s.
3. **No other lay first-aid source exists.** The ten trained-audience first-aid documents fail Audience by design,
   so the pilot is one document until `lay-sources-1` adds lay sources.
4. **The tree exporter must emit what the parse check reads** (next section).

Not tested: the pilot. Every real-data number (cards, rejects per gate, false rejects) is unmeasured.

## What the tree exporter must emit

The parse check needs these fields in each section row. The fixtures emit them; the real exporter must too.
- `boxes`: `[page, left, top, right, bottom]` in PDF user space, bottom-left origin. `pack.py` already requires
  this.
- `cell_boxes` on table rows: one box (same format) per cell, or `null` for an empty cell. A spanned cell repeats
  its box and text. A table without cell boxes fails the parse check, because its cells cannot be checked.
- `role: "footnote"` on footnote rows. Without it, only a prose row that starts with a mark (`*`, `†`, a
  superscript or a bracketed number) is a footnote.

Rows from publisher HTML (`html-tree-1`) have no page boxes, so they fail the parse check until a check for HTML is
designed.

## Departures from the task, and open questions

1. **Parse engine:** PDFium (pypdfium2), not `pdftotext -layout` or pypdf. The reason is above.
2. **The medical list.** The Audience gate uses the register's own `MEDICAL` set in `tools/kit/test_kit.py` (34
   areas), read as a literal and never copied. It includes `first-aid`, `trauma-care`, `pediatrics` and `poisoning`,
   but not `nutrition`. Open question: should `nutrition` count as medical for cards? Changing that is a register
   change, not a card change.
3. **Rights shape.** The gate expects `rights: {basis, attribution, thirdParty: [...]}`. Each third-party item needs
   a `kind` and a locator (`pages`, a heading `path`, or `text`). Open question for `lay-sources-1`: confirm this
   shape, or name theirs, before rights are recorded.
4. **A document is all or nothing on the parse check.** One disagreement anywhere sends the whole document to
   page-only display. This follows "a document that fails is listed for page-only display". On real PDFs, figure
   labels and sidebars that the tree leaves out will trip the coverage check; how often is unmeasured until the
   pilot. If too many documents fall to page-only, the tree should mark such text (a figure row with its box), and
   the check should not be loosened.
5. **An `outdated` subject fails the whole document,** because the register gives no way to tell which units belong
   to that subject.
6. **Inherited rows labelled `see-also` are allowed;** `older-guidance` and `historic` are not. The unit's own rows
   must be `current` or `only-source`.
7. **What the plant test does and does not prove.** The plants run on simple fixture PDFs: one column, standard
   fonts, no images. They prove each gate catches its defect. They do not measure how often clean real units are
   rejected; the pilot measures that.
8. **Cards include `title` and `publisher`** beyond the listed fields, for the source line.

## Test results (measured on the PC, 2026-12-07)

- `tools/knowledge/test_source_cards.py` (`tools/.venv` Python, `-I`): 24 tests, all pass. Without pypdfium2, the 16
  PDF tests are skipped with the reason and the 8 others pass.
- `tools/library/test_pack.py`: 4 tests pass after the refactor. `tools/library/test_overlap.py`: 7 tests pass.
- `tools/knowledge/source_cards_plants.py`, seed 20261207: see the planted-defect test above.
