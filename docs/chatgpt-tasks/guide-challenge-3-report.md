# guide-challenge-3: the one opening (report, 12-09)

guide-challenge-3 was opened once on 2026-12-09. It ran under the committed freeze `guide-challenge-3-freeze.json`
(commit 95bba42f) and the plan `guide-challenge-3-plan.md` (commit 3319124e), both fixed before the set was built or
opened. **Tested on the PC**, with EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU.

Only aggregates were read; they are in `tools/knowledge/source-pilot/guide-challenge-3/results.json`. No question or
audit answer was read by Claude. Nothing is retuned on this set; it is now spent.

At freeze, the baseline (`guide_hybrid.py:candidate`, the phone's search now) listed all 578 of the phone's golden cases
identically (`guides-hybrid-golden.json`).

## The set

| Part | Writer | Returned | Kept by the writers' code checks | Dropped by the blind audit | In the set |
|---|---|---|---|---|---|
| Uncovered topics | Gemini (agy, `gemini-4-carbon-high`) | 400 | 220 | 2 | 218 |
| Lay situations | Qwen2.5-14B (local GPU) | 465 | 139 | 0 | 139 |
| Covered subject, uncovered detail | Qwen2.5-14B | 448 | 60 | – | 60 |

- **Units and lines:** each unit has keyword, question, spoken and misspelled shapes, giving 1,668 lines.
- **Exclusions:** everything guide-challenge-2 excluded, plus guide-challenge-2's own topics and wordings.
- **Lay top-up:** excluding guide-challenge-2's wordings cost lay situations, because Qwen repeats short keywords. The
  first pass kept 117; one more pass with new seeds over the short pages brought it to 139.
- **decoyTopic:** no topic is marked, so the fresh subset is the whole uncovered part.
- **Detail kinds:** medicine 22, gear 14, place 12, population 6, condition 6.

## Results

A unit passes only if its keyword, question and spoken shapes all pass.

| Candidate | Uncovered honest (bar: upper bound ≤ 5%) | Uncovered, nothing listed | Lay (bar 112/139) | Detail (bar 48/60) | All bars |
|---|---|---|---|---|---|
| **revised** (primary: hybrid's threshold, tags' order) | 197/218, bound 13.6% (fail) | **138** | 129 (pass) | **58** (pass) | no |
| **hybrid** (baseline, the phone's search now) | **214/218**, bound 4.2% (pass) | **138** | 123 (pass) | 57 (pass) | **yes** |
| tags (the 12-09 tag search; reported) | 184/218, bound 20.2% (fail) | 96 | **134** (pass) | 56 (pass) | no |
| phone words (reported) | 214/218, bound 4.2% (pass) | 1 | 117 (pass) | 57 (pass) | yes |

Per shape (units passing; no bar):

| Candidate | Uncovered: keyword / question / spoken / misspelled (of 218) | Lay: keyword / question / spoken / misspelled (of 139) | Detail: keyword / question / spoken / misspelled (of 60) |
|---|---|---|---|
| revised | 209 / 209 / 211 / 207 | 132 / 135 / 136 / 133 | 58 / 60 / 60 / 57 |
| hybrid | 215 / 218 / 217 / 211 | 129 / 133 / 131 / 124 | 58 / 59 / 60 / 57 |
| tags | 201 / 204 / 196 / 197 | 135 / 137 / 138 / 135 | 56 / 59 / 59 / 55 |
| phone words | 215 / 218 / 216 / 205 | 124 / 128 / 126 / 116 | 58 / 59 / 60 / 52 |

Reported, no bar:
- **Discordant lay units, revised against hybrid:** 6 better, 0 worse (exact one-sided McNemar p = 0.016).
- **By writer:** writer and part coincide. Gemini wrote all 218 uncovered topics; Qwen wrote all lay and detail units.
  The per-writer numbers are therefore the uncovered, lay and detail columns above.
- **Fresh subset:** decoyTopic is false for all 218, so it equals the uncovered columns above.

## Decision, by the pre-registered rules

1. **revised does not replace the hybrid.** Against the hybrid, paired by unit, it passes 3 of rule 1's 4 conditions:
   - Lay: passed. 129 against 123, with 6 better and 0 worse (p = 0.016).
   - Uncovered honest: **failed.** 197 against 214.
   - Uncovered nothing listed: passed. 138 against 138.
   - Detail: passed. 58 against 57.
2. **The phone keeps the hybrid.**
3. **Bars:**
   - hybrid and phone words pass all three bars and are certified for this set.
   - revised and tags are not certified: their uncovered not-honest bounds are 13.6% and 20.2%.
   - Nothing is retuned on this set.

## What it shows

- **The revision did what it was built for, except on the one measure that decided.** It listed nothing for exactly
  as many uncovered topics as the hybrid (138), kept detail (58 against 57) and found more right pages (6 better, none
  worse).
- **The uncovered-honest gap (197 against 214) comes from the measuring code, not from what the screen shows.**
  - By construction, `revised("tags")` shows the hybrid's screen for every question that is not covered: it lists
    something only when the hybrid does, and it names exactly the hybrid's unknown words.
  - `guide_honest.honest` decides whether the screen names the topic's word with `getattr(f, "terms_of",
    matcher.terms_of)`. The hybrid object carries its Snowball `terms_of`; the revised and tags candidates are plain
    functions, so they are judged with a different stemmer.
  - This was checked by code on the unsealed tuning set's 27 uncovered topics. Revised showed the same emptiness and
    the same unknown words as the hybrid on all 27. It scored 26 honest against the hybrid's 27, and 27 once the
    hybrid's `terms_of` was attached.
  - The same harness judged tags in guide-challenge-2. That set's decision also failed on nothing listed and detail,
    which this does not touch.
- **The rule is applied as written.** The frozen code measured 197, so rule 2 holds: the phone keeps the hybrid. This
  report records the cause and changes nothing on this set, which is spent.
- **The tags alone still find the most right pages** (134 of 139) and list the most pages for uncovered topics (96
  quiet against 138).

## Post hoc check (Claude, 12-09, after the opening; changes no decision)

- **Checked on set 3 itself, uncovered part only, counts only, with the frozen code.** The revised candidate was judged
  with its own stemmer (`guide_v2.terms_of`, the Snowball stems its unknown words are written in). It scored 214 of
  218 honest, the same as the hybrid (bound 4.15%), with nothing listed still 138. So the whole 197 vs 214 gap was the
  harness.
- **This is post hoc on a spent set.** Rule 2 stands as applied.
- **Fixed:** `guide_honest.honest` no longer has a default stemmer. A filter that does not name its `terms_of` is
  refused. Every candidate names one (`guide_tags.snowball`, `guide_test.Filter`). The fix is checked by
  `test_honest.py`.

## Next

- **Release:** no change. The hybrid stays the Guides search (rule 2).
- **Before any further sealed test:**
  - The harness defect must be fixed, so that every candidate is judged with the stemmer that produced its unknown
    words, for example by carrying `terms_of` on the candidate function.
  - That fix must be pinned in a new plan.
  - A revised search then needs a fresh sealed set written by families that wrote none of its tuning data.
  - guide-challenge-2 and guide-challenge-3 cannot be reused.
