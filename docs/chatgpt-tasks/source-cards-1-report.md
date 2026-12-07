# source-cards report: source cards with code gates (rounds 1 and 2, 2026-12-07)

**Status (round 2, branch `claude/source-cards-2`).** Built by Claude, not the ChatGPT lane. The builder, its seven
gates and the planted-defect test are done; the HTML pilot runs on all register pages. PDFs are phase 2: PDF behaviour
is kept working (the plant run covers it), but PDF coverage was not worked on. Every number below is **measured on
the PC** (`tools/.venv-docling`, `python -I`).

**html_tree.py and register.json changed in round 2**, so the test-question freeze guards
(`source-pilot/test_questions.py`, `test_measure.py`) fail until the coordinator rebuilds and re-freezes. That is
expected.

## What is built

| File | What it is |
|---|---|
| `tools/knowledge/source_cards.py` | The builder (`build`), a `readiness` report and the `medical-sample` audit draw |
| `tools/knowledge/source-card-patterns.json` | Cross-reference, opening-reference, inherited-context and footnote patterns; the default scope |
| `tools/knowledge/source-card-medical-terms.json` | Medical terms for the Audience gate, as data with examples |
| `tools/knowledge/source_cards_plants.py` | The planted-defect test (the release gate for the code) |
| `tools/knowledge/test_source_cards.py` | Unit tests |

A **unit** is one whole publisher section (the rows with one heading path, in reading order) plus its inherited
context (parent-level warnings and cautions, footnotes). A **card** is a unit that passes every gate; it carries
`title` (the whole heading path, so "Don't:" is never shown alone), `path`, `document`, `publisher`, `edition`,
`audience`, `audienceStated`, `subjects`, `retrieved`, `lastReviewed`, `recheckBy`, `rights`, the rows and the
inherited rows. HTML cards also carry `decorativeImages`.

**Gates** (all code, all fail closed; a gate that raises rejects the unit):

| Gate | Fails when |
|---|---|
| Verbatim | Any shown row differs from the tree export (PDF) or html_tree's rows (HTML); the file's SHA-256 differs from the register; the title is not the whole heading path; a register field on the card differs; an HTML entry has no retrieved date |
| Parse check | PDF: text, order or table cells disagree with PDFium's text layer. HTML: html_tree's three-parser check fails, now or in its report |
| Whole | A row, table cell, list item, inherited row or footnote is missing, extra or out of order. HTML: an image or embedded media html_tree skipped in the unit's sections, unless the page marks it decorative (`alt=""`, role `presentation`/`none`, `aria-hidden="true"`) |
| Stands alone | A cross-reference or opening reference points outside the unit. HTML: the section holds only link titles (html_tree's link notes); a footnote mark html_tree noted has no footnote among the inherited rows |
| Current | Overlap label (PDF) or recheckBy (HTML) not current; OCR; any register flag; any scope other than the default |
| Audience | A medical unit from a source that is not lay; any clinician source |
| Rights | No basis, attribution or thirdParty list; third-party text located in the unit; any flag; any scope other than the default |

## Round 2 changes

1. **Decorative images (WCAG H67 / ARIA).** html_tree now notes every `<img>`, with `decorative` naming the reason.
   The builder counts those and fails Whole on every other image, video, iframe, svg or canvas, as before.
2. **Links-only sections.** html_tree notes each kept link's text. A unit whose own rows, with those link titles
   removed, hold no letter or digit fails Stands alone. Heading words are not used.
3. **Footnote marks.** html_tree notes a `<sup>`, or an in-page link (`#...`), whose whole text is a mark. It shows
   numeric marks as superscript digits ("symptoms:¹²"), in all three parsers. A noted mark without its footnote
   among the card's inherited rows fails Stands alone.
4. **Titles.** A card's title is its whole heading path; `path` is always on the card.
5. **MedlinePlus rights.** Each page's `thirdParty` now lists its real heading paths, read from the snapshot's own
   h1/h2: "Topic Image" (image), "MEDICAL ENCYCLOPEDIA" (text, A.D.A.M.) and every resource-link section (link). A
   script checked that each page's rows sit only under the h1 and "Summary", and that no row lies under a third-party
   path. The scope is now the default: html_tree's MedlinePlus selector already limits these pages to the title block
   and the summary.
6. **Queued items.**
   - PDFium's line-end hyphen (code 2) reads as "-".
   - Cards carry the phone's fields.
   - Any non-default scope is not carded. This was not done before: only "not/never carded" wording was rejected.

Each item has tests that failed on the round-1 builder; that was checked by running them against it.

## Planted-defect test (measured on the PC, code commit `61edfc20`)

`source_cards_plants.py --seed 20261207 --per-class 60 --controls 100` exited 0 ("PASS: every planted defect caught
by the gate meant for it").
- **All 20 PDF classes: 60/60** each, caught by the gate meant for it (36 fixture PDFs, 660 of 660 clean units
  carded).
- **All 13 HTML classes: 60/60** each. These are the 10 from round 1 plus 3 new:
  - links-only section, caught by Stands alone (list, paragraphs, or a single link);
  - footnote mark without its footnote, caught by Stands alone (`<sup>7</sup>`, `<a href="#fn7">7</a>`, a linked
    `<sup>`, `<sup>*</sup>`);
  - title without its heading path, caught by Verbatim.
- **Clean controls:** 100, with 0 rejected.
- **Twin failures:** 0. The twins are:
  - for media: a decorative image, rotating `alt=""`, role `presentation` and `aria-hidden`;
  - for links-only: the same links plus one sentence of guidance;
  - for footnote marks: `<sup>TM</sup>`;
  - for the medical-term classes: the unit without the planted term.

## HTML pilot (measured on the PC, build date 2026-12-07)

Register: 64 entries. html_tree passes 61 pages and fails 1 (`cdc-concussion-signs`: a left-out block holds safety
words). There are 2 PDF entries, out of scope. Gate counts are units; a unit can fail several gates.

| | Units | Cards | Whole | Stands alone | Current | Rights | Input | Verbatim | Parse check |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Before (merge, round-1 builder) | 687 | 282 | 101 | 19 | 281 | 311 | 3 | 1 | 1 |
| After (round 2) | 687 | 289 | 101 | 28 | 296 | 296 | 3 | 1 | 1 |

Top reasons after round 2:
- "Never carded" scopes: 274 units. These are the NPS park FAQs ("only the items in faq.onTopic").
- `medical-sections-outdated` flag: 25 units.
- Non-default scope: 15 units, all `nps-yell-backcountry-safety`. Its scope adds one descriptive sentence ("Bear
  questions are the page's question headings."). Left rejected: changing the register text to pass a gate is the
  register owner's call.
- Images with alt text, or embedded video, in the unit's own or inherited section: about 100 units.
- Links-only sections: 9 units, for example "Resources" and "More information" on CDC pages.
- "The following" with nothing after it: 5 units.

All 11 MedlinePlus pages now give cards: 29 in all, with 1 unit rejected by Stands alone. Before round 2 they gave
none.

## Ten random passing cards, read as a user sees them (seed 20261208)

- Seven read well: their titles carry the path, for example "Heat-related Illnesses > Rhabdomyolysis > First aid".
- **A stub card:** "Animal Bites" is only "Also called: Cat bites, Dog bites". It is MedlinePlus's title block, and it
  is not guidance. Not fixed; a rule is needed.
- **A lead-in only:** "Preventing Frostbite > Don't wait— take action > Avoid, spot, treat…" is one introductory
  sentence. It is correct but thin.
- **A layout flaw:** "Campfires > Making a Fire" has an empty line inside a list item.
- Still passing, because each has non-link words (the strict rule lets them through): "Fact sheets" ("Available in
  English, Spanish, and Vietnamese."), "Keep Reading: …", "View infographic to learn more", "Report it now".

## Medical audit, third draw (seed 20261209, 30 of the 3,003 units the terms cleared)

There were 2 misses:
- an HHS case study: a shelter should have asked a woman "expecting any day" for her birth plans;
- a WHO wasting guideline: "poor maternal health".

Fixed: a `maternal-care` term (maternal, doula, birth plan, prenatal, antenatal, postnatal, postpartum, perinatal,
"expecting any day"), with examples and non-examples. Both units now match. The other 28 are not medical: tactics,
knots, housing, ICD code tables and nutrition.

## Tests (measured on the PC)

- `test_source_cards.py`: 61 pass.
- `test_html_tree.py`: 70 pass.
- `source-pilot/test_register.py`: 7 pass, 1 skipped (no snapshots in the worktree).
- `test_questions.py` and `test_measure.py`: 1 freeze guard each fails, as expected.

## Open

- Thin or stub sections, such as "Also called" or a lone lead-in, need a rule that does not guess from heading words.
- HTML footnotes in `<ol>` reference lists are never recognised as footnote rows, so any marked unit is rejected. This
  is safe, and costs coverage only if pages use footnotes; none of the 61 pilot pages has a footnote `<sup>`.
- PDF phase 2: section tree, overlap map and rights for lay PDFs.
