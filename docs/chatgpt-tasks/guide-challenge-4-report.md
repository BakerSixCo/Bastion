# guide-challenge-4: the one opening (report, 12-09)

guide-challenge-4 was opened once on 2026-12-09. It ran under the committed freeze `guide-challenge-4-freeze.json`
(commit d5b28023) and the plan `guide-challenge-4-plan.md` (commit 460cf6d8), both fixed before the set was built or
opened. **Tested on the PC**, with EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU. The judge is the fixed one (88646d2b):
every candidate names its own stemmer, and `test_honest.py` passed at the freeze.

Only aggregates were read; they are in `tools/knowledge/source-pilot/guide-challenge-4/results.json`. No question or
audit answer was read by Claude. Nothing is retuned on this set; it is now spent.

At freeze, the baseline (`guide_hybrid.py:candidate`, the phone's search now) listed all 578 of the phone's golden cases
identically (`guides-hybrid-golden.json`).

## The set

| Part | Writer | In the set |
|---|---|---|
| Uncovered topics | Gemini (agy, AI Ultra) | 183 (400 returned, 5 batches; no unit dropped by the audit) |
| Lay situations | Qwen2.5-14B (local GPU) | 227 (230 kept by the writer's checks, 3 dropped by the blind audit; 5 per page target = 285, 35 pages short after two top-up passes) |
| Covered subject, uncovered detail | Qwen2.5-14B | 65 |

- **Units and lines:** each unit has keyword, question, spoken and misspelled shapes (one lay unit has no misspelling).
- **Exclusions:** everything guide-challenge-3 excluded, plus guide-challenge-3's own topics and wordings.
- **Lay top-up:** first pass 202, top-up 1 227, top-up 2 230.
- **decoyTopic:** no topic is marked, so the fresh subset is the whole uncovered part.
- **Detail kinds:** medicine 21, place 17, condition 11, gear 8, population 5, symptom 3.

## Results

A unit passes only if its keyword, question and spoken shapes all pass.

| Candidate | Uncovered honest (bar: upper bound <= 5%) | Uncovered, nothing listed | Lay (bar 80%) | Detail (bar 80%) | All bars |
|---|---|---|---|---|---|
| **revised** (primary) | 180/183, bound 4.2% (pass) | 123 | **210**/227 | 63/65 | **yes** |
| **hybrid** (baseline) | 180/183, bound 4.2% (pass) | 123 | 199/227 | 63/65 | yes |
| tags (reported) | 177/183, bound 6.4% (fail) | 77 | 219/227 | 61/65 | no |
| phone words (reported) | 180/183, bound 4.2% (pass) | 2 | 183/227 | 62/65 | yes |

Per shape (units passing; no bar):

| Candidate | Uncovered k / q / s / misspelled (of 183) | Lay k / q / s / misspelled (of 227; misspelled of 226) | Detail k / q / s / misspelled (of 65) |
|---|---|---|---|
| revised | 180 / 182 / 182 / 180 | 216 / 226 / 220 / 215 | 63 / 64 / 64 / 63 |
| hybrid | 180 / 182 / 182 / 180 | 207 / 221 / 211 / 206 | 64 / 65 / 64 / 62 |
| tags | 177 / 182 / 182 / 179 | 221 / 227 / 225 / 218 | 61 / 64 / 64 / 64 |
| phone words | 181 / 182 / 181 / 175 | 198 / 209 / 202 / 189 | 63 / 65 / 64 / 63 |

Reported, no bar:
- **Discordant lay units, revised against hybrid:** 14 better, 3 worse (exact one-sided McNemar p = 0.0064).
- **By writer:** writer and part coincide (Gemini all uncovered; Qwen all lay and detail), so per-writer numbers equal the columns above.
- **Fresh subset:** decoyTopic is false for all 183, so it equals the uncovered columns above.

## Decision, by the pre-registered rules

1. **Rule 1 is met: revised replaces the hybrid on the phone**, all four conditions holding:
   - Lay: 210 against 199, 14 better and 3 worse, p = 0.0064 (< 0.05).
   - Uncovered honest: 180 against 180 (at least the hybrid's).
   - Uncovered nothing listed: 123 against 123 (at least the hybrid's).
   - Detail: 63 against 63 (at least the hybrid's minus 2).
2. **Before release:** a JVM golden test and an emulator parity check of the same frozen code are still required (not done).
3. **Bars:** revised, hybrid and phone words pass all three bars. tags fails the uncovered bar (bound 6.4%). Nothing is retuned on this set.

## What it shows

- With the judge fixed, the uncovered-honest gap seen in guide-challenge-3 is gone: revised and the hybrid are level on
  uncovered honest and nothing listed, as the construction predicts, and revised finds more right pages for lay.
- Limits: the lay set is 227 units, not the planned 285 (35 pages short of 5). The set is Gemini and Qwen writers only,
  and this is a PC measurement, not a device one.
