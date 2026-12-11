# guide-challenge-5: door 2 calibration (tested on the PC, 2026-12-10)

Plan: `docs/chatgpt-tasks/guide-challenge-5-plan.md` (commit 0c49516c), followed as written. Code:
`tools/knowledge/source-pilot/guide_door.py` (tests `test_door.py`, 31 checks; `test_honest.py` still passes). Data and
numbers: `tools/knowledge/guide-door/calib/` (`calib.jsonl`, `stats.jsonl`, `calibration.json` with SHA-256 pins).
Every result here is **tested on the PC** (EmbeddingGemma 2, float16 vectors, LiteRT-LM on the CPU). Nothing ran on a
phone. The sealed set (guide-challenge-5) is **not** written, built or sealed.

## Result

- **Rule O is chosen, θ = 0.30.** It has more held-out gain than rule G (10 vs 4 lay units over the three folds), and
  every fold's held-out risk bound is under 5%.
- **The final threshold is 0.30.** The pooled and all three fold calibrations gave 0.30, so the strictest of the four
  is 0.30. Fixed-sequence testing rejected "risk > 2.5%" at every step from 1.00 to 0.30, so the risk bound never
  stopped the sequence: θ = 0.30 is the end of the plan's grid. Agreement between rankers and the 2-match rule do most
  of the limiting.
- `guide_door.CHOSEN = {"rule": "O", "threshold": [0.3]}`. A test checks that it equals `calibration.json`.

## Calibration data (unsealed, no audit)

| Writer | Uncovered units (target 300) | named / described / sibling | hard share | Lay units (target 114) |
|---|---|---|---|---|
| Gemini (agy, AI Ultra) | 348 | 119 / 116 / 113 | 66% | 114 |
| Qwen2.5-14B (local) | 216 | 91 / 85 / 40 | 58% | 67 |
| Phi-4 (local) | 153 | 72 / 55 / 26 | 53% | 90 |
| **All** | **717** | 282 / 256 / 179 | | **271** |

- Each unit has keyword, question and spoken shapes. Each writer has at least half hard units.
- **Shortfalls.** The two local models are short of the targets after one first pass and one top-up pass per part.
  - The stopping rule was fixed before any calibration number was seen: data ends when the queued top-ups finish,
    whatever the results.
  - Qwen loses most lay rows to the exclusion of earlier sets' wordings. It re-writes keywords it wrote for the sealed
    sets; this was counted by code, aggregates only.
  - Phi-4 loses rows to over-long keywords and repeated wordings.
- **Dropped by the build:** 13 uncovered topics that overlapped an earlier topic, 2 uncovered and 1 lay with a repeated
  wording (all Qwen).

## Folds (leave one writer out)

Risk: uncovered units where door 2 lists anything on any shape. The bound is one-sided 95% Clopper-Pearson. Gain: lay
units whose three shapes all pass with door 2 and not without it.

**Rule O**

| Held out | θ learned on the other two | Learn risk | Held-out risk | Bound | Held-out gain |
|---|---|---|---|---|---|
| Gemini | 0.30 | 2/369 | 1/348 | 1.36% | 7/114 |
| Qwen2.5-14B | 0.30 | 2/501 | 1/216 | 2.18% | 1/67 |
| Phi-4 | 0.30 | 2/564 | 1/153 | 3.06% | 2/90 |
| Pooled (all three) | 0.30 | | 3/717 | | 10/271 |

**Rule G** (Bonferroni over 99 grid cells)

| Held out | (τ, γ) learned | Held-out risk | Bound | Held-out gain |
|---|---|---|---|---|
| Gemini | (0.80, 5.5) | 0/348 | 0.86% | 2/114 |
| Qwen2.5-14B | (0.78, 3.5) | 3/216 | 3.55% | 2/67 |
| Phi-4 | (0.78, 3.5) | 1/153 | 3.06% | 0/90 |
| Pooled | (0.78, 3.5) | 4/717 | | 9/271 |

G's strictest final threshold, (0.80, 5.5), would gain 3/271 with 0/717 risk. Both rules are eligible. O wins on
held-out gain, 10 to 4.

## External check (spent sealed sets 2-4; code only, aggregates only; nothing tuned)

Rule O at θ = 0.30. The sets were loaded through `guide_challenge.load_set` with their committed freeze files.

| Set | Door-2 false listings (uncovered units) | Bound | Lay gain | Lay units revised already passes |
|---|---|---|---|---|
| guide-challenge-2 | 0/222 | 1.34% | 2/158 | 148 |
| guide-challenge-3 | 1/218 | 2.16% | 0/139 | 129 |
| guide-challenge-4 | 0/183 | 1.62% | 5/227 | 210 |
| **All** | **1/623** | | **7/524 (1.3%)** | 487 |

The risk holds on the audited sets. The gain is lower than on calibration because revised already passes more of them:
37 failing lay units against 48 of 271 in calibration. Door 2 recovers a similar share of the failures (7 of 37, 10 of
48).

## Power (before the sealed lay size is fixed)

- **The plan's check passes.** At the held-out gain rate (10/271 = 3.7%) and the planned 342 sealed lay units, the
  chance of at least 5 better units (p = 0.031) is 99.6%. 181 units would give 80%. By the plan, the lay part is not
  enlarged.
- **Caution, outside the plan's rule.** At the external gain rate (7/524 = 1.3%), the chance at 342 units is 48%, and
  about 502 units would be needed for 80%. At set 4's rate alone (2.2%), it is 87% (304 units). The calibration lay
  questions fail revised more often than the audited sets' did, so the held-out rate may be optimistic. Whether to
  enlarge the lay part beyond the plan is a decision for before writing; I did not change it.

## Error analysis (calibration only; rule O at 0.30)

**False listings: 3 units, 4 lines.** All 3 are hard kinds: by kind, named 0/282, described 1/256, sibling 2/179.

- "ankle ligament tear" (Phi-4 sibling) → sprains and strains. The page covers ligament tears.
- "brain swelling" (Qwen sibling) → high altitudes. The page names cerebral edema.
- "blister white parasite" (Gemini described) → venomous spiders. Two of its words are words that page uses about
  bites.

So 2 of the 3 look like label noise: the writer's "uncovered" topic is in fact on the page, and the code check did not
catch it. As the plan says, they still count as false (no audit). Label noise can only add false listings, so the risk
estimate leans conservative.

**Gains: 10 lay units.**

- In 9, revised failed only the keyword shape: 2-3 word queries the names-only hybrid cannot match, such as "rolled
  ankle", "heart stopped", "swimmer pulled out" and "numb white fingers".
- In 1 (Phi-4), door 2 fixed both the question and spoken shapes ("wheezing and hives after eating peanuts").
- Two gains list another page that the unit also counts as right: NWS heat illness for a NIOSH heat-illness target,
  and CDC frostbite for an NWS cold target.

**Lay misses.** 48 lay units fail revised on some shape: 36 keyword, 17 spoken and 10 question shapes. The 63 failing
shapes break down like this:

| Why the shape still fails | Shapes |
|---|---|
| The hybrid listed a page, so door 2 is not tried (by design) | 19 |
| Door 2 listed the right page, but another shape of the unit still fails | 17 |
| Fewer than 2 weighted matches | 10 |
| The rankers disagree | 8 |
| Coverage under 0.30 | 5 |
| No candidate | 4 |

**Uncovered silence.** There were 1,327 uncovered lines where the hybrid listed nothing. Door 2 stayed silent on 1,323
of them:

| Why door 2 stayed silent | Lines |
|---|---|
| No candidate | 963 |
| Fewer than 2 matches | 188 |
| The rankers disagree | 139 |
| Coverage under 0.30 | 33 |

**Other notes.**

- Some Qwen "named" topics are off-domain or easy, such as school maths or biology terms. These add easy
  silent units to the risk denominator. Gemini's and Phi-4's folds carry the hard ones.
- Qwen's calibration lay may sit close to its own earlier sealed-set wordings, which makes the external check less
  independent for that family. Exact repeats were dropped.

## Reproduce

```
tools/.venv-docling/Scripts/python.exe -I tools/knowledge/source-pilot/guide_challenge.py --set-name guide-door-calib build
tools/.venv-litert/Scripts/python.exe -I tools/knowledge/source-pilot/guide_door.py stats      # ~0.5 s a line, cached out of git
tools/.venv-litert/Scripts/python.exe -I tools/knowledge/source-pilot/guide_door.py calibrate
tools/.venv-litert/Scripts/python.exe -I tools/knowledge/source-pilot/guide_door.py errors --rule O --threshold 0.3
tools/.venv-litert/Scripts/python.exe -I tools/knowledge/source-pilot/guide_door.py external   # ~30 min, aggregates only
```

`calibration.json` pins `guide_door.py` as it was when calibrated. Since then it has changed only by setting `CHOSEN`.
