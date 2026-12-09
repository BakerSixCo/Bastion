# guide-challenge-3: the sealed test of the revised tag search (plan, fixed before any question is written)

guide-challenge-2 (12-09, `guide-challenge-2-report.md`) confirmed that the owner's tags find the right page more
often. Its threshold failed the near-miss rule, so the phone went back to the names-only hybrid. The revision
(`guide_tags.py` `Search.revised("tags")`, `tools/knowledge/guide-tags/measure-dev-3.md`) works in two steps:
- The hybrid's certified threshold decides whether anything is listed.
- The tags order what is listed.

This plan is fixed before any question is written, and it is not changed after. There are no people (decision 22).

## The set

Same parts, shapes, code checks, writers and blind audit as guide-challenge-2 (`guide-challenge-2-plan.md`), with
`guide_challenge.py --set-name guide-challenge-3`:
- **Writers:**
  - Uncovered topics: Gemini (agy, AI Ultra subscription).
  - Lay situations and details: local Qwen2.5-14B on the GPU, with new seeds.
- **Exclusions:** everything guide-challenge-2 excluded, plus guide-challenge-2's own topics and wordings.
- **Audit:** two fresh blind Claude Sonnet agents. A topic or situation is kept or dropped by the challenge-1 rule.
- **Size:** the same targets as guide-challenge-2.

## Candidates

- **revised (primary):** `Search(keep=False).half().revised("tags")`, with float16 vectors as the phone stores them.
- **hybrid (baseline):** `guide_hybrid.py:candidate`, the phone's search now.
- **tags (reported):** `guide_tags.py:candidate`, the 12-09 tag search.
- **phone words (reported):** `guide_test.py` Filter mode common.

## Measures and bars

As in guide-challenge-2. Keyword, question and spoken shapes count; a unit passes only if all three pass, and the
misspelled shape is reported. The parts are uncovered honest, uncovered nothing listed, lay and detail. The bars are:
- uncovered: one-sided 95% upper bound on not-honest units ≤ 5%;
- lay: at least 80%;
- detail: at least 80%.

## Decision (pre-registered)

1. **revised replaces the hybrid on the phone** if, against the hybrid on this set, paired by unit, all four hold:
   - more lay units pass, with an exact one-sided McNemar p < 0.05;
   - uncovered honest is at least the hybrid's;
   - uncovered nothing listed is at least the hybrid's;
   - detail is at least the hybrid's minus 2 units.

   It then needs a JVM golden test and an emulator parity check of the same frozen code before release.
2. **Otherwise the phone keeps the hybrid.**
3. **Either way:**
   - nothing is retuned on this set, and it is spent once opened;
   - every candidate's bars are reported.
4. **Reported, with no bar:** results by writer, the fresh subset (decoyTopic false), and per shape and misspelled.

## Freeze and opening

As in guide-challenge-2:
- **Freeze file:** `guide-challenge-3-freeze.json` is committed before opening. It names the primary and the decision
  above, the set's SHA-256, and the same pins as guide-challenge-2.
- **Opening:** `measure --open` runs once and prints aggregates only. Claude never reads a question or an audit answer.
- **Outputs:** `tools/knowledge/source-pilot/guide-challenge-3/results.json` and
  `docs/chatgpt-tasks/guide-challenge-3-report.md`.
- **Labels:** every result is labelled "tested on the PC".
