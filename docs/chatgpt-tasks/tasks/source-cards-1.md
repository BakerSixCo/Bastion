---
id: source-cards-1
lane: D
status: parked  # Claude is building this on claude/source-cards-1 (owner 12-07: "as quickly and as accurately as possible")
order: 1
branch: claude/source-cards-1
updated: 2026-12-07 06:55
---

# source-cards-1: build source cards with code gates, and test the gates on planted defects (owner 12-06)

Owner 12-06: "I'm not going to pay anyone. Find a better solution." BASTION stops writing card text. A source card
shows one whole section of a current official publication, unchanged. Read `docs/source-cards-design.md` first: it
is the spec (method checked by the trinity on 12-06, `docs/kb-research/source-cards-trinity/consensus.md`), and this
task builds its P2. Standard method: extractive over abstractive text, and publisher units reused whole.

Branch from `origin/claude/hello-e9r4rq`. Python only. Read-only on `tools/knowledge/cards/`, flows and the kit.
**Never write, shorten or reword source text.** The only words you add are question wordings (`asks`).

## Build

`tools/knowledge/source_cards.py`, with `tools/knowledge/test_source_cards.py`.

**Input:**
- the accepted section-tree export and overlap labels that `tools/library/pack.py` reads (same validation: reuse its
  functions, do not copy them);
- the source register `tools/kit/sources.json`.

**Unit:** all section rows with the same document and the same heading path, consecutive in reading order. Tables
and lists come whole. Each unit also carries its **inherited context**: every warning, caution, contraindication, age
limit or prerequisite stated at its parent or chapter level, and its footnotes. There is no word limit; record the
word count only.

**Output:** `tools/knowledge/source-cards/<id>.json`, one per unit that passes every gate. Fields:
- `id`, `doc`, `sha256`, `edition`, `audience`, `rights`, `path`, `pages`, `printed`, `boxes`, `words`;
- `inherited`: the inherited-context rows, verbatim, each with its own path;
- `rows`: each row's `text` verbatim, plus `cells` for tables;
- `label`, `see_also`;
- `asks`: empty in this task.

**Gates.** All are code, all fail closed, and each logs its reason to `source-cards-rejects.jsonl`.

| Gate | Fails when |
|---|---|
| Verbatim | Any row text differs from the tree export, or the file's SHA-256 differs from the register. |
| Parse check | The unit's text, reading order or table cells disagree with an independent extraction of the PDF's text layer (`pdftotext -layout` or pypdf; say which). Equality with Docling's own output only shows the text was copied correctly, not that the parse was right. A document that fails is listed for page-only display. |
| Whole | A row of the path is missing or out of order, a table or list is partial, or inherited context or a footnote is left out. |
| Stands alone | The unit has a cross-reference ("see paragraph 4-21", "the steps above", "Table 3-2", "as described in") whose target is not in the unit. Write the pattern list as data, with tests for each pattern. |
| Current | The label is not `current` or `only-source`. Also fails on OCR text, and on a source marked historic, outdated or superseded. |
| Audience | A medical unit (by the register's subject areas) whose source audience is not `lay`, or any unit whose source audience is `clinician`. Non-medical units from `trained` sources pass and carry the audience label. |
| Rights | The register has no redistribution rights or attribution recorded for the item. |

## Planted-defect test (the release gate for the code)

`tools/knowledge/source_cards_plants.py` makes defective copies of passing units. The classes:
- a changed word;
- a changed number;
- a dropped row;
- a dropped warning;
- a dropped inherited warning;
- rows out of order;
- a truncated table;
- parse corruption (shifted table cells, a lost footnote, a merged column), planted in the parsed text and caught
  against the PDF text layer;
- a dangling cross-reference;
- a historic label;
- an OCR row;
- a non-lay source;
- missing rights.

Plant at least 60 of each class, with a fixed seed, plus 100 clean units as controls.

**Result: catch 100% of every class**, with each catch made by the gate meant for it. Also report how many clean
controls were rejected. This is code, so a miss is a bug to fix, not a rate to report.

## Pilot (first aid)

Run the builder on the lay-audience first-aid documents that already have an accepted tree and overlap labels. If
the register lacks `rights` for them, list what is missing; do not guess rights. Report:
- how many units passed;
- the rejects, counted per gate;
- 10 random passing units, quoted in full with source and page, so Claude can read them.

If no first-aid document has accepted labels yet, say so and stop after the plant test: that is a blocker report,
not a failure.

**Not in this task:** asks, the question sets and the phone. Those are `source-cards-2`, after Claude reviews this
one: positives from publisher FAQs and headings, negatives that are not covered by construction, and two measures,
menu recall and false matches. Models never certify anything.

Report in `docs/chatgpt-tasks/source-cards-1-report.md`. One commit per unit; never push or merge; check in with
`checkin.py`.
