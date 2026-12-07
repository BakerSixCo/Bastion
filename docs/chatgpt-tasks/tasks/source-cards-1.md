---
id: source-cards-1
lane: D
status: ready
order: 1
branch: chatgpt/source-cards-1
updated: 2026-12-06 19:45
---

# source-cards-1: build source cards with code gates, and test the gates on planted defects (owner 12-06)

Owner 12-06: "I'm not going to pay anyone. Find a better solution." BASTION stops writing card text. A source card
shows one whole section of a current official publication, unchanged. Read `docs/source-cards-design.md` first: it
is the spec, and this task builds its P1 and starts P2. Standard method: extractive over abstractive text, and
whole-topic reuse.

Branch from `origin/claude/hello-e9r4rq`. Python only. Read-only on `tools/knowledge/cards/`, flows and the kit.
**Never write, shorten or reword source text.** The only words you add are question wordings (`asks`).

## Build

`tools/knowledge/source_cards.py`, with `tools/knowledge/test_source_cards.py`.

**Input:**
- the accepted section-tree export and overlap labels that `tools/library/pack.py` reads (same validation: reuse its
  functions, do not copy them);
- the source register `tools/kit/sources.json`.

**Unit:** all section rows with the same document and the same heading path, consecutive in reading order, plus every
`warning` row under that path or in its parent's lead-in. Tables and lists come whole.

**Output:** `tools/knowledge/source-cards/<id>.json`, one per unit that passes every gate. Fields:
- `id`, `doc`, `sha256`, `edition`, `audience`, `path`, `pages`, `printed`, `boxes`;
- `rows`: each row's `text` verbatim, plus `cells` for tables;
- `label`, `see_also`;
- `asks`: empty in this task.

**Gates.** All are code, all fail closed, and each logs its reason to `source-cards-rejects.jsonl`.

| Gate | Fails when |
|---|---|
| Verbatim | Any row text differs from the tree export, or the file's SHA-256 differs from the register. |
| Whole | A row of the path is missing or out of order, a table or list is partial, or a warning in scope is left out. |
| Stands alone | The unit has a cross-reference ("see paragraph 4-21", "the steps above", "Table 3-2", "as described in") whose target is not in the unit. Write the pattern list as data, with tests for each pattern. |
| Current | The label is not `current` or `only-source`. Also fails on OCR text, and on a source marked historic, outdated or superseded. |
| Audience | A medical unit whose source audience is not `lay` or `trained`. |
| Length | Over 300 words (tables count their cells). Make it a constant. |

## Planted-defect test (the release gate for the code)

`tools/knowledge/source_cards_plants.py` makes defective copies of passing units. The classes:
- a changed word;
- a changed number;
- a dropped row;
- a dropped warning;
- rows out of order;
- a truncated table;
- a dangling cross-reference;
- a historic label;
- an OCR row;
- a clinician-audience source on a medical unit;
- an over-length unit.

Plant at least 60 of each class, with a fixed seed, plus 100 clean units as controls.

**Result: catch 100% of every class**, with each catch made by the gate meant for it. Also report how many clean
controls were rejected. This is code, so a miss is a bug to fix, not a rate to report.

## Pilot (first aid)

Run the builder on the first-aid documents that already have an accepted tree and overlap labels. Report:
- how many units passed;
- the rejects, counted per gate;
- 10 random passing units, quoted in full with source and page, so Claude can read them.

If no first-aid document has accepted labels yet, say so and stop after the plant test: that is a blocker report,
not a failure.

**Not in this task:** asks, matching and the phone. Asks and the relevance holdout are `source-cards-2`, after
Claude reviews this one.

Report in `docs/chatgpt-tasks/source-cards-1-report.md`. One commit per unit; never push or merge; check in with
`checkin.py`.
