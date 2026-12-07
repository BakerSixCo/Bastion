# source-cards report: source cards with code gates (rounds 1 to 3, 2026-12-07)

**Status (round 3, branch `claude/source-cards-2`).** Built by Claude, not the ChatGPT lane. Round 3 fixes the 13
findings of GPT's card-gate review and the thin cards found in round 2's card read. The HTML pilot runs on every
register page. PDFs are phase 2: PDF behaviour is kept working and tested, and PDF tables are now not carded at all.
Every number below is **measured on the PC** (`tools/.venv-docling`, `python -I`).

**html_tree.py changed in round 3; register.json did not.** The test-question freeze guards
(`source-pilot/test_questions.py`, `test_measure.py`) still fail until the coordinator rebuilds and re-freezes. That
is expected.

## What is built

| File | What it is |
|---|---|
| `tools/knowledge/source_cards.py` | The builder (`build`), a `readiness` report and the `medical-sample` audit draw |
| `tools/knowledge/source-card-patterns.json` | Cross-reference, opening, inherited-context, footnote, stub and lead-in patterns; the default scope |
| `tools/knowledge/source-card-medical-terms.json` | Medical terms for the Audience gate, as data with examples |
| `tools/knowledge/source_cards_plants.py` | The planted-defect test (the release gate for the code) |
| `tools/knowledge/test_source_cards.py` | Unit tests |

A **unit** is one whole publisher section plus its inherited context. A **card** is a unit that passes every gate.
It carries the title (the whole heading path), the register's fields for the phone, the rows and the inherited rows.

**Gates** (all code, all fail closed; a gate that raises rejects the unit):

| Gate | Fails when |
|---|---|
| Verbatim | A shown row differs from the tree export or html_tree's rows; the file's SHA-256 differs from the register; the title is not the whole heading path; a register field on the card differs |
| Parse check | PDF: text, order or cells disagree with PDFium, or the unit shows a table (phase 2). HTML: html_tree's check fails, or any stored row field (text, cells, list items) differs from a fresh run |
| Whole | A row, cell, list item, inherited row or footnote is missing, extra or out of order. An ancestor's lead rows with safety or qualifier words must be inherited. HTML: a skipped image or media in the unit's sections (only `alt=""` is decorative); a second section with the same heading path |
| Stands alone | A cross-reference or opening reference points outside the unit; an "Also called" stub; a lone lead-in. HTML: only link titles, or links with fewer than 8 other words; an in-page link to outside the card; a footnote mark without its footnote |
| Current | Overlap label (PDF) not current. HTML: recheckBy not after the build date, or more than 12 months after retrieved. Any OCR row, flag, non-default scope or outdated subject |
| Audience | A medical unit from a source that is not lay; any clinician source |
| Rights | No basis, attribution or thirdParty list; third-party material in the unit, or on a page or in a section of a row it inherits; any flag; any non-default scope |

## Round 3 changes (GPT's card-gate review)

Each item has a test that failed on the round-2 code (`9b38dddc`) and passes now. This was checked by running the
new test files against that code.

1. **Heading marks.** A footnote mark or link inside a heading belongs to that heading's section.
2. **Decorative images.** Only `alt=""` counts as decorative (WCAG H67).
   - Role `presentation`/`none` or `aria-hidden` with alt text is content, so the unit fails Whole.
3. **In-page links.** A link to `#id` in kept text must target the unit's own section; otherwise Stands alone fails.
   - An empty `#` names no part of the page: it is the toggle on NWS accordion headings.
4. **Repeated heading path.** html_tree notes it. Units at that path, and the units below it, fail Whole.
5. **Lead text.** An ancestor's lead rows are inherited verbatim when they hold html_tree's `SAFETY` words. These
   are the rows between its heading and its first subsection. Whole fails closed when the vocabulary can't load.
6. **HTML parse check.** Every field of every stored row is compared with a fresh run, not only the id.
7. **PDF tables** are not carded until phase 2. The shifted-cell plant now moves each value with its cell box, so
   it agrees with PDFium cell by cell. Only the table rule rejects it.
8. **Medical terms.**
   - 10 new terms: IV/IO access, injection, catheter, advanced airway, oxygen therapy, chest injury care, analgesics
     and other medicines, fluids, surgery and wound closure, EMS.
   - In a source that is not lay, a chapter with a medical unit is medical throughout.
9. **Current:** recheckBy must be after retrieved, within 12 months of it, and after the build date.
10. **Rights** checks the pages and paths of inherited rows.
11. **Exponents.** A `<sup>` with no link, and no footnote label on the page, is plain superscript ("m²").
12. **Plant run.** A failed twin or control anywhere fails the run (`passed()`), and twins are counted per class.

**Thin cards** fail Stands alone:
- An "Also called:" stub (data).
- A unit with no list or table whose last sentence ends with a colon, or introduces "these steps" (data).
- HTML links with fewer than 8 other words. A unit with a safety word is exempt ("Call 911 now." passes).

Empty lines inside a list item are collapsed; the words do not change.

## Planted-defect test (measured on the PC, code commit `edaec5d8`)

`source_cards_plants.py --seed 20261207 --per-class 60 --controls 100` exited 0 ("PASS: every planted defect caught
by the gate meant for it").
- **All 20 PDF classes: 60/60** each, caught by the gate meant for it.
  - The fixture library is 36 PDFs and 660 clean units: 475 are carded, and the PDF table rule alone rejects the
    other 185.
  - The four table classes also draw on those 185.
  - Shifted cells, which now move with their boxes, are caught 60/60 by Parse check.
- **All 13 HTML classes: 60/60** each. New variants:
  - an image with alt text and `role="presentation"` or `aria-hidden`;
  - links with only a few words;
  - footnote labels placed in a reference list on the page.
- **Clean controls:** 100, with 0 rejected. All 61 clean control units with a table are rejected by the table rule
  alone.
- **Twin failures:** 0 PDF and 0 HTML. Per class, they are 0 in every row.
  - The role and `aria-hidden` twins now carry `alt=""`.
  - The links twin has a sentence of 11 words.
  - The footnote twins are "TM" and the same `<sup>` mark with no label on the page.

## HTML pilot (measured on the PC, build date 2026-12-07)

The register has 64 entries. html_tree passes 61 pages and fails 1 (`cdc-concussion-signs`); 2 PDF entries are out
of scope. Gate counts are units, and a unit can fail several gates.

| | Units | Cards | Whole | Stands alone | Current | Rights | Input | Verbatim | Parse check |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Round 1 builder | 687 | 282 | 101 | 19 | 281 | 311 | 3 | 1 | 1 |
| Round 2 | 687 | 289 | 101 | 28 | 296 | 296 | 3 | 1 | 1 |
| Round 3 | 687 | 249 | 138 | 63 | 296 | 296 | 3 | 1 | 1 |

Round 3 loses 40 of round 2's cards and gains none. A card can count under two causes:
- **30:** the newly inherited lead text sits in a section with a photo that has alt text. Whole rejects any image in
  an inherited section; this rule existed before.
- **9:** the inherited lead text points elsewhere ("listed below", a closing colon, "the following").
- **5:** "Also called" stubs.
- **1** links with only a few other words; **1** an FAQ's in-page table of contents.

Other effects:
- 25 surviving cards now inherit 27 more lead rows.
- The repeated-path rule fired on no pilot page.
- Before the `#` exception, the in-page link rule wrongly rejected 25 NWS accordion headings.

**Medical (item 8).**
- All 64 pilot entries are lay, so the chapter rule moves 0 pilot units, and the new terms change no card's flag.
- Kit, measured with `medical-sample` on Docling's approximate units: 75 non-lay documents with a medical area, 8,974
  units.
  - The terms cleared 3,000 units with the round-2 list and 2,984 with the new terms.
  - The chapter rule makes 2,358 more medical, so 626 stay cleared.

## Ten random passing cards, read as a user sees them (seed 20261211)

- All 10 read correctly, and every title carries its path.
- Example: "Heat-related Illnesses > Heat cramps > First aid" is the lead-in plus its full list, including
  "Get medical help if the worker:" and its sub-items.
- No card was a stub, a lone lead-in or links only.
- One card ends with a link line, "Keep Reading: About Radiation Emergencies", after its guidance. It is harmless,
  and the rule lets it through.
- None of the ten inherited lead text. "Preventing Hypothermia > … > Avoid" did not inherit its parent's lead
  sentence, which has no safety word.

## Tests (measured on the PC)

- `test_source_cards.py`: 74 pass.
- `test_html_tree.py`: 75 pass.
- `source-pilot/test_register.py`: 7 pass, 1 skipped (no snapshots in the worktree).
- `test_questions.py` and `test_measure.py`: 1 freeze guard each fails, as expected.

## Open

- **Footnotes in HTML.** A footnote under a numeric mark is never carried, because the mark shows as "⁷" and the
  footnote row starts "7". Any unit with such a mark is rejected. That is safe, and it costs coverage only if pages
  use footnotes.
- **Lead text and photos.** Lead text is inherited whole, and any photo with alt text in that parent section rejects
  the child. That costs 30 cards. Telling a photo near the lead from one elsewhere in the section needs positions in
  html_tree's notes.
- **PDF phase 2:** tables, the section tree, the overlap map and rights for lay PDFs.
