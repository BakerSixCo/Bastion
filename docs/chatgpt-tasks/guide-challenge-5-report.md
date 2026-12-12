# guide-challenge-5: the one opening (report, 12-11)

guide-challenge-5 was opened once on 2026-12-11. It ran under the committed freeze `guide-challenge-5-freeze.json`
(commit e9ad9168), the plan `guide-challenge-5-plan.md` (commit 0c49516c) and its amendment 12-10 (commit 719c7247). All
three were fixed before the set was built or opened. **Tested on the PC**, with EmbeddingGemma 2 on LiteRT-LM 0.19.1,
CPU, on float16 vectors as the phone stores them.

Claude read only aggregates; they are in `tools/knowledge/source-pilot/guide-challenge-5/results.json`. Claude read no
question and no audit answer. Nothing is retuned on this set; it is now spent.

## Result

**Rule 2: the phone keeps revised.**

The door passed three of rule 1's four conditions and failed the standing uncovered bar.

| Rule 1 condition (door against revised, paired by unit) | Door | Revised | Met |
|---|---|---|---|
| 1. More lay units, exact one-sided McNemar p < 0.05 | 344 | 329 | yes: 15 better, 0 worse, p = 3.1 × 10⁻⁵ |
| 2. Uncovered not-honest one-sided 95% upper bound ≤ 5% | 114 of 403 not honest, bound 32.2% | same | **no** |
| 3. Uncovered honest ≥ revised's minus 1% of units, rounded down (4) | 289 | 289 | yes |
| 4. Detail ≥ revised's minus 2 | 73 | 73 | yes |

**Condition 2 fails on the baseline, not on door 2.**
- On the uncovered part, door, revised and the hybrid give the same numbers: 289 of 403 honest, 183 nothing listed. There
  are 0 discordant uncovered units.
- Per shape, door 2 made no written uncovered shape less honest, and it changed no unit's nothing-listed result.
  Revised itself, the phone's search now, would fail the same bar on this set.
- The plan's rule makes the bar absolute, so rule 2 stands.

## The set

| Part | Gemini (agy, AI Ultra) | Qwen2.5-14B (local) | Phi-4 (local) | In the set | Target |
|---|---|---|---|---|---|
| Uncovered topics | 200 | 111 | 92 | 403 | 200 per family |
| Lay situations | 171 | 102 | 147 | 420 | 3 per page per family, 513 (amendment 12-10) |
| Covered subject, uncovered detail | 25 | 25 | 25 | 75 | 25 per family |

- **Uncovered by kind:** named 170, described 180, sibling 53.
  - Gemini: named 80, described 79, sibling 41.
  - Qwen: named 51, described 52, sibling 8.
  - Phi-4: named 39, described 49, sibling 4.
  - Every family is at least half hard (Gemini 60%, Qwen 54%, Phi-4 58%).
- **Writing.** The writers followed the set's entry (commit ddd0aea2, fixed before writing): one first pass and one
  top-up pass per family and part.
  - The local families came out short of the uncovered and lay targets.
  - The other set and earlier wordings were excluded: calibration, sets 1–4, the pilot and the dev set.
- **Blind audit.** Two fresh Claude Sonnet agents audited the set under the challenge-1 rule, 433 questions each. Both
  files were checked complete and valid by code.
  - The audit dropped 39 uncovered topics (Gemini 16, Phi-4 10, Qwen 13) and 1 lay unit.
  - The build also dropped 2 uncovered topics that overlapped earlier ones and 1 lay unit with a repeated wording.
- **Size.** 3,592 lines. Each unit has keyword, question, spoken and misspelled shapes. One topic is marked
  decoyTopic.
- **At freeze:**
  - `test_honest.py` and `test_door.py` passed.
  - `guide_door.CHOSEN` is calibrate's choice: rule O at θ 0.30.
  - The hybrid listed 578 of 578 of the phone's golden cases identically.
  - The pins cover the door's code, its tests and the calibration result.
- **Power at the actual lay size (420), reported before opening, no bar.** This is the chance of at least 5 better
  units (5 better and 0 worse give p = 0.031): 99.95% at the calibration held-out gain rate (3.7%), and 66.1% at the
  external rate (1.3%). The set gave 15 better, 0 worse.

## Results

A unit passes only if its keyword, question and spoken shapes all pass.

| Candidate | Uncovered honest (bar: bound ≤ 5%) | Nothing listed | Lay (bar 80%) | Detail (bar 80%) | All bars |
|---|---|---|---|---|---|
| **door** (primary) | 289/403, bound 32.2% (fail) | 183 | **344**/420 (pass) | 73/75 (pass) | no |
| **revised** (baseline, the phone now) | 289/403, bound 32.2% (fail) | 183 | 329/420 (fail) | 73/75 (pass) | no |
| hybrid (reported) | 289/403, bound 32.2% (fail) | 183 | 294/420 (fail) | 72/75 (pass) | no |

**Per shape** (units passing; no bar). Misspelled is reported with no bar.

| Part | Candidate | Keyword | Question | Spoken | Misspelled |
|---|---|---|---|---|---|
| Uncovered | door | 355 | 322 | 335 | 293 |
| Uncovered | revised | 355 | 322 | 335 | 294 |
| Uncovered | hybrid | 355 | 322 | 335 | 294 |
| Lay | door | 370 | 407 | 392 | 388 |
| Lay | revised | 351 | 404 | 389 | 386 |
| Lay | hybrid | 337 | 375 | 353 | 357 |
| Detail | door | 73 | 75 | 74 | 72 |
| Detail | revised | 73 | 75 | 74 | 72 |
| Detail | hybrid | 73 | 74 | 74 | 71 |

Door 2 made exactly one uncovered line less honest: a misspelled one, which has no bar.

**By writer family** (door; revised where it differs):

| Family | Uncovered honest | Nothing listed | Lay | Detail |
|---|---|---|---|---|
| Gemini | 151/200 | 85 | 128/171 (revised 117) | 25/25 |
| Qwen2.5-14B | 80/111 | 56 | 85/102 (revised 85) | 23/25 |
| Phi-4 | 58/92 | 42 | 131/147 (revised 127) | 25/25 |

**Uncovered by kind** (the same for all three candidates):

| Kind | Honest | Nothing listed |
|---|---|---|
| named | 165/170 | 100 |
| described | 75/180 | 75 |
| sibling | 49/53 | 8 |

**Discordant units, door against revised:**
- Lay: 15 better, 0 worse (Gemini 11, Phi-4 4, Qwen 0).
- Uncovered, nothing listed and detail: none.

## What the uncovered result says (observations, not a decision input)

- **The uncovered part is much harder than sets 2–4.** In set 4, revised was honest on 180 of 183. The new "described"
  kind (a topic told without its name) is the main cause.
  - A described wording holds none of the topic's key terms by construction. So only "nothing listed" counts as honest
    for it.
  - The names-only hybrid lists a page for 105 of these 180 units.
- **Without the described units the bar still fails.** On named and sibling together, 9 of 223 are not honest, with a
  one-sided 95% bound of 6.9%. This is post hoc and is reported only for context.
- **Door 2 itself behaved as calibrated.** It added 15 lay units and removed none. It made no written uncovered shape
  less honest.
- **The baseline would fail too.** The phone's current search would not pass the standing uncovered bar on this set. A
  plan that measures that would be new work; this report changes nothing.
