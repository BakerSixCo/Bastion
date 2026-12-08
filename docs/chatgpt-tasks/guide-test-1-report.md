# guide-test-1: result (Claude, 12-07)

The plan and bars were committed before measuring (92b30f57, `guide-test-1-plan.md`). Scripts:
- `tools/knowledge/source-pilot/guide_test.py` (the numbers);
- `guide_prototype.py` and `guide_prototype.html` (the clickable prototype).

Everything ran on the tuning set only; the holdout was not read. The pages are the 57 pilot pages with section rows: 4
are withheld by the register, and 3 have no rows (2 PDFs and one page that html_tree refuses).

The plan counted 162 lay questions in 79 groups: the ones whose answer is a card. Whole pages also reach the sections
that were never cut into cards, so all 202 paraphrases in 87 groups are scored.

## Numbers

| filter | lay: right page in the first 5 (bar 80% of groups) | uncovered topics: nothing listed (bar 95%) |
|---|---|---|
| A, any word | **75/87 groups (86%) — pass**, 174/202 questions | **8/27 (30%) — fail** |
| B, all words | 2/87 (2%) — fail | 27/27 (100%) — pass |

- **Browse (bar 3): pass.** Every page is at most 2 taps from the guide screen, checked by code.
- **Other trick questions:** with A, a page is listed for almost all of them (qualifier, symptom, age, edibility). With
  B, nothing is listed for any.
- **The prototype's filter** is a JavaScript port. It lists the same pages as the Python one for 524 of 526 questions;
  the other 2 differ only in the order of pages with equal scores.

## What it shows

- **Browsing works by construction.** Typed words find the right page for 86% of lay question groups when any word
  may match.
- **The same filter cannot also say "not covered" for an uncovered topic.** "What are the signs of malaria?" lists
  five pages that have "signs" in a heading, with "Words not in any guide: malaria" above them. Requiring every word
  fixes that, but then almost nothing is found.
- **This is the same tradeoff as every earlier matcher.** It does not go away by moving the matching from card text
  to page headings.
- **What changes is the stakes:** this screen lists page titles to tap, never an answer, and browsing does not depend
  on the filter. Whether a title list with "Words not in any guide: malaria" is acceptable is the owner's call.
- **Seen in the prototype:**
  - "rattlesnake bite" opens the snake page at its "Rattlesnakes" description, not its first-aid section.
  - Filler words show in the "not in any guide" line ("buddy, got"). Leaving them out would need an official
    vocabulary (MeSH), which this round did not test.

**Prototype:** https://claude.ai/artifact/8BVHYAq9a7AZMzHdDLuJ4h (private to the owner). The phone app is not built
or tested.
