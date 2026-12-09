# guide-challenge-2: the one opening (report, 12-09)

guide-challenge-2 was opened once on 2026-12-09. It ran under the committed freeze `guide-challenge-2-freeze.json`
(commit a86b93c7) and the plan `guide-challenge-2-plan.md` (commit 5db9b504), both fixed before the set was built or
opened. **Tested on the PC**, with EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU.

Only aggregates were read; they are in `tools/knowledge/source-pilot/guide-challenge-2/results.json`. No question or
audit answer was read by Claude. Nothing is retuned on this set; it is now spent. No holdout was opened.

At freeze, the primary (`guide_tags.py:candidate`: `FINAL` on float16 vectors, as the phone stores them) listed all
1,040 of the phone's golden cases identically (`guides-tags-golden.json`).

## The set

| Part | Writer | Written | Kept by the writers' code checks | Dropped by the blind audit | In the set |
|---|---|---|---|---|---|
| Uncovered topics | Gemini (agy, `gemini-4-carbon-high`) | 400 | 222 | 1 | 221 |
| Uncovered topics | Qwen2.5-14B (local GPU) | 64 | 1 | 0 | 1 |
| Lay situations | Qwen2.5-14B | 229 | 159 | 1 | 158 |
| Covered subject, uncovered detail | Qwen2.5-14B | 480 | 67 | – | 67 |

- **Units and lines:** each unit has keyword, question, spoken and misspelled shapes, giving 1,787 lines.
- **decoyTopic:** 1 topic is marked (it shares a key term with a hidden "not covered" entry's examples), so the fresh
  subset has 221.
- **The audit:** two fresh blind Claude Sonnet agents audited it.
- **What the build dropped:** only those 2 units; the writers had already applied every code check.
- **Detail kinds:** medicine 20, condition 16, gear 15, place 8, population 5, symptom 3.

## Results

A unit passes only if its keyword, question and spoken shapes all pass.

| Candidate | Uncovered honest (bar: upper bound ≤ 5%) | Uncovered, nothing listed | Lay (bar 127/158) | Detail (bar 54/67) | All bars |
|---|---|---|---|---|---|
| **tags** (on the phone now, 5ac015e3) | 195/222, bound 16.4% (fail) | 102 | **153** (pass) | 57 (pass) | no |
| **hybrid** (names-only meaning, 12-08 to 12-09) | **222/222**, bound 1.3% (pass) | **142** | 141 (pass) | 61 (pass) | **yes** |
| phone words (without the model) | 222/222, bound 1.3% (pass) | 1 | 128 (pass) | 63 (pass) | yes |

Per shape (units passing; no bar):

| Candidate | Uncovered: keyword / question / spoken / misspelled | Lay: keyword / question / spoken / misspelled | Detail: keyword / question / spoken / misspelled |
|---|---|---|---|
| tags | 206 / 213 / 203 / 210 of 222 | 153 / 158 / 157 of 158; 153 of 157 | 58 / 66 / 67 / 65 of 67 |
| hybrid | 222 / 222 / 222 / 218 of 222 | 146 / 151 / 148 of 158; 140 of 157 | 62 / 67 / 66 / 65 of 67 |
| phone words | 222 / 222 / 222 / 208 of 222 | 139 / 145 / 141 of 158; 130 of 157 | 65 / 66 / 66 / 63 of 67 |

Reported, no bar:
- **By writer:** writer and part coincide. Gemini wrote 221 of the uncovered topics; Qwen wrote the lay and detail parts
  and 1 uncovered topic. On Gemini's topics, uncovered honest was tags 194/221, hybrid 221/221, phone 221/221. Nothing
  listed was 101, 141 and 1. Qwen's single topic passed both measures for tags and hybrid, and honest only for phone.
- **Fresh subset** (decoyTopic false, 221 topics): honest was tags 194, hybrid 221, phone 221. Nothing listed was 102,
  142 and 1. This is the same picture as the whole set.

## Decision, by the pre-registered rules

1. **tags does not stay the phone's search.** Against hybrid, paired by unit, it passes 1 of rule 1's 4 conditions:
   - Lay: passed. 153 against 141, with 13 units better and 1 worse (exact one-sided McNemar p = 0.0009).
   - Uncovered honest: failed. 195 against 222.
   - Uncovered nothing listed: failed. 102 against 142.
   - Detail: failed. 57 against 61, beyond the 2-unit margin.
2. **The phone goes back to the hybrid for release**, until a revised tag search passes a fresh sealed set. The tag
   code stays in the repository for that.
3. **Bars:**
   - hybrid and phone words pass all three bars and are certified for this set.
   - tags is not certified: its uncovered not-honest bound is 16.4% against the 5% bar.
   - Nothing is retuned on this set.

## What it shows

- **The tags do what they were built for.** Lay situations find the right page in the first 5 for 153 of 158 units,
  12 more than the hybrid.
- **They cost exactly what the owner's rule guards against: near misses.**
  - 27 uncovered topics list a page without naming the topic's word as in no guide. The tag vocabulary covers more
    words, so fewer words show as unknown.
  - The hidden "not covered" entries keep only 102 of 222 uncovered topics quiet, against the hybrid's 142.
  - Four more covered subjects with an uncovered detail lose their page from the first 5.
- **Qwen's lay situations were easier than challenge-1's.** The hybrid passed 89% here (141/158) against 48% on
  challenge-1 (80/166). Lay rates are not comparable across the two sets; the paired comparison within this set is.
- **Writer and part are the same thing here.** Gemini wrote the uncovered part and also wrote the dev set the tag
  setting was tuned on. Qwen wrote the lay and detail parts. "By writer" cannot separate a writer effect from a part
  effect.

## Next

- **Release:** the hybrid becomes the Guides search again (rule 2). The phone parity for the hybrid was measured on
  12-08 (578 of 578 identical on the emulator).
- **A revised tag search** must keep the lay gain without the uncovered and detail losses, and pass a fresh sealed set
  written by families that wrote none of its tuning data. guide-challenge-2 cannot be used for that.
