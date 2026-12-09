# guide-challenge-4: the revised tag search, re-tested with the fixed judge (plan, fixed before any question is written)

guide-challenge-3 (12-09, `guide-challenge-3-report.md`) failed the revised search on uncovered honest only, 197 vs the
hybrid's 214 of 218. The cause was the PC judge, not the screen. `guide_honest.honest` read revised's Snowball stems with
matcher's stemmer. Post hoc, judged with its own stemmer, revised scored 214. Rule 2 stood: the phone keeps the hybrid.
The judge was fixed in 88646d2b: no default stemmer, every search names its own, checked by `test_honest.py`.

This set re-tests the same frozen revised search on fresh questions with the fixed judge. This plan is fixed before any
question is written, and it is not changed after. There are no people (decision 22).

## The set

Same parts, shapes, code checks, writers and blind audit as guide-challenge-3 (`guide-challenge-3-plan.md`), with
`guide_challenge.py --set-name guide-challenge-4`:
- **Writers:**
  - Uncovered topics: Gemini (agy, AI Ultra subscription).
  - Lay situations and details: local Qwen2.5-14B on the GPU, with new seeds.
- **Exclusions:** everything guide-challenge-3 excluded, plus guide-challenge-3's own topics and wordings
  (`.sealed/raw-3`).
- **Audit:** two fresh blind Claude Sonnet agents. A topic or situation is kept or dropped by the challenge-1 rule.
- **Size:**
  - Uncovered topics and details: the same targets as guide-challenge-3.
  - Lay situations: **5 per page** (guide-challenge-3: 3), with up to two top-up passes with new seeds.
  - Reason (power check before sealing, by code): set 3's paired lay difference was 6 better and 0 worse of 139. At 139
    units a re-test passes the McNemar test 45–72% of the time; at about 220, 71–96%.
  - The counts kept are fixed at the freeze, before opening.

## Candidates

The code is unchanged since 88646d2b. The candidates are the same as guide-challenge-3's:
- **revised (primary):** `guide_tags.py:revised_candidate`, i.e. `Search(keep=False).half().revised("tags")`.
- **hybrid (baseline):** `guide_hybrid.py:candidate`.
- **tags (reported):** `guide_tags.py:candidate`.
- **phone words (reported):** `guide_test.py` Filter mode common.

Each candidate names its own stemmer to the judge.

## Measures, bars and decision (pre-registered)

The measures, bars and decision rules are exactly guide-challenge-3's:
- **Measures and bars:** a unit passes only if its keyword, question and spoken shapes all pass. The bars are:
  - uncovered: the one-sided 95% upper bound on not-honest units is at most 5%;
  - lay: at least 80%;
  - detail: at least 80%.
- **Rule 1: revised replaces the hybrid on the phone** if, against the hybrid, paired by unit, all four hold:
  - more lay units pass, with an exact one-sided McNemar p < 0.05;
  - uncovered honest is at least the hybrid's;
  - uncovered nothing listed is at least the hybrid's;
  - detail is at least the hybrid's minus 2 units.
- **Before release under rule 1:** a JVM golden test and an emulator parity check of the same frozen code.
- **Rule 2:** otherwise the phone keeps the hybrid.
- **Either way:**
  - nothing is retuned, and the set is spent once opened;
  - every candidate's bars are reported;
  - also reported, with no bar: results by writer, the fresh subset, per shape and misspelled, and the discordant lay
    units.

## Freeze and opening

As in guide-challenge-3:
- **Freeze file:** `guide-challenge-4-freeze.json` is committed and pushed before opening. It names the primary, the
  decision above, the set's SHA-256, and the same pins on the code at the freeze commit. Those pins include the fixed
  `guide_honest.py`, `guide_tags.py`, `guide_test.py` and `test_honest.py`. `test_honest.py` must pass at the freeze.
- **Golden check:** the hybrid must list all of the phone's golden cases identically.
- **Opening:** `measure --open` runs once and prints aggregates only. Claude never reads a question or an audit answer.
- **Outputs:** `tools/knowledge/source-pilot/guide-challenge-4/results.json` and
  `docs/chatgpt-tasks/guide-challenge-4-report.md`. Every result is labelled "tested on the PC".
