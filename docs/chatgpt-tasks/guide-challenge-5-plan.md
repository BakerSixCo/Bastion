# guide-challenge-5: the second door (design, calibration and sealed-test plan, fixed before any question is written)

## Why

- The phone runs "revised" (guide-challenge-4). The names-only hybrid decides whether anything is listed, and the
  owner's tags order the pages.
- When the hybrid lists nothing, Guides lists nothing. On the S24+, "my buddy got bit by a rattler on the ankle" lists
  nothing.
- On dev, 66 of the 120 lines the tags gained were in such hybrid-empty questions
  (`docs/kb-research/tags-fix-trinity-2026-12-09/consensus.md`).
- The trinity (2/3) prescribed a second, conjunctive door, used only where the hybrid lists nothing. Its thresholds are
  set by risk control on held-out writers, and it is proven on its own sealed set.
- Owner 12-09: "Yes" (start guide-challenge-5). The third writer family, Phi-4, was downloaded with the owner's OK the
  same day. There are no people (decision 22).

## The door (PC first: `tools/knowledge/source-pilot/guide_door.py`)

**Door 1 is unchanged.** The certified hybrid decides first; if it lists anything, revised's result is shown as now.

**Door 2 is tried only when the hybrid lists nothing.** It lists at most one page. The unknown words named on screen
stay the hybrid's (official page names and headings; never tags). There are two candidate rules, and one of them is
chosen on calibration data before sealing.

### Rule O: the owner's rule as a reject option

This is the owner's 12-03 design: "5/5 then 4/5 … down to a threshold". Claude's door in the trinity adds agreement
between rankers.

1. **Terms.** T are the question's Snowball terms (`guide_v2.terms_of`).
2. **Weights.** Each term's weight is w(t) = ln((57+1)/(df(t)+0.5)), where df counts pages whose names and tags hold t
   (`Search.tag_terms`).
   - A term on more than a fifth of the pages weighs 0 (FINAL's common rule).
   - A term in no page's names or tags gets the full weight ln(58/0.5). An uncovered topic's own name therefore counts
     against coverage.
3. **Coverage.** For each page p, coverage(p) = the sum of w(t) over terms in both T and p's terms, divided by the sum
   of w(t) over T. This is the owner's "5/5, 4/5".
4. **Matches.** matches(p) is the number of distinct weighted terms shared by T and p.
5. **Agreement.** The candidate is the tag ranking's top page (`Search.final()`). It must also be the top page by whole-
   question meaning over names, tags and situations (`features()["all"]`).
6. **Listing.** The page is listed if it agrees, matches(p) ≥ 2 and coverage(p) ≥ θ. θ is the only free threshold.

### Rule G: Gemini's specificity gate (trinity)

1. **Score.** s(p) is the best cosine of the question with p's tags and situations.
2. **Background.** It is the median and the MAD of s over the pages ranked 10 to 57.
3. **Specificity.** z = (s(top) − median) / (1.4826 · MAD).
4. **Listing.** The top page is listed if s(top) ≥ τ and z ≥ γ.

The free thresholds are τ and γ. Decoys are not used.

## Calibration data (unsealed; tuning only; committed under `tools/knowledge/guide-door/calib/`)

- **Writers (three families):**
  - Gemini, through agy on the AI Ultra subscription;
  - Qwen2.5-14B, local;
  - Phi-4 (`phi-4-Q4_K.gguf`, MIT), local.

  All three write both parts, through the existing writer scripts, extended for this.
- **Uncovered topics.** Target 300 units per family, each in keyword, question and spoken shapes.
  - At least half are hard. "sibling" means a condition next to a covered one that no page covers. "described" means a
    topic told without its name (for example, a disease described by its signs).
  - The rest are "named".
  - Each unit records its kind. The code check (`questions.check_topic`) drops any topic a page holds.
- **Lay situations.** Target 2 per page per family, each in keyword, question and spoken shapes, keyed to the page.
- **Exclusions.** Every earlier set's topics and wordings: pilot, sets 1 to 4, and the Gemini dev set.
- **No audit by agents.** Claude reads the calibration questions and the door's errors on them; that is the error
  analysis. Only the sealed set is blind.
- **External check, not tuning.** The spent sealed sets 2, 3 and 4 are run by code once the rule and θ are chosen.
  Only aggregates are printed: door-2 false listings on their uncovered parts, and gain on their lay parts. These are
  reported before sealing. Nothing is tuned on them.

## Choosing the rule and its threshold (risk control; fixed now)

- **Risk.** The share of uncovered units where door 2 lists anything on any of the three shapes. A door-2 listing never
  names the topic, so it counts as not honest.
- **Gain.** Lay units whose three shapes all pass with door 2 and not without it.
- **Learn then Test** (fixed-sequence testing):
  - Test the threshold grid in order, strict to loose. For rule O: θ from 1.00 down to 0.30 in steps of 0.05.
  - At each step, reject "risk > 2.5%" if the one-sided 95% Clopper-Pearson upper bound is ≤ 2.5% (half the 5% bar).
  - Stop at the first step that is not rejected. Keep the loosest rejected threshold.
  - For rule G: the 2-D grid τ ∈ {0.60, 0.62, …, 0.80} × γ ∈ {2.0, 2.5, …, 6.0}, tested with a Bonferroni-corrected
    bound (α / the number of grid points), keeping the cell with the most gain.
- **Leave-one-writer-out.** For each family:
  - calibrate on the other two;
  - on the held-out family, report the risk with its bound, and the gain.
- **The rule is chosen before sealing:** the one with more held-out gain summed over the three folds.
  - Its held-out risk bound must be ≤ 5% on every fold. If neither rule meets that, there is no sealed test, and the
    result is reported.
- **The final threshold** is the strictest of four values: the threshold calibrated on all three families pooled, and
  each fold's threshold.
- **Power, checked before sealing.** By construction, door 2 cannot turn a passing lay shape into a failing one, so
  the McNemar "worse" count is 0, and 5 better units give p = 0.031.
  - From the held-out gain rate, compute the chance of at least 5 better units at the sealed lay size.
  - If that chance is under 80%, the lay part is enlarged before writing.

## Amendment 12-10, after calibration and before any sealed question is written (Claude)

- **Calibration verified by independent code.** Claude's own script, not `guide_door.py`, recomputed from
  `calib/stats.jsonl` (pins matched):
  - every fold, bound and gain for both rules (O: θ 0.30 on every fold, held-out risk 1/348, 1/216, 1/153, gain 10;
    G: held-out gain 4);
  - the final θ 0.30;
  - both power figures.
- **The lay part is enlarged** (allowed by the power rule above; a larger fixed n keeps the exact McNemar test valid).
  The plan's check used the held-out calibration gain rate (3.7%): 99.6% power at 342 lay units. The external check
  on the audited sets 2–4 gave 7/524 (1.3%): only 48% power at 342, and 502 lay units for 80%. The sealed set is
  audited like sets 2–4, and revised passes more of their lay units than of the unaudited calibration ones, so the
  lower rate is the more credible one.
- **New lay target:** 3 lay units per page per family (57 × 3 × 3 = 513).
- **Stopping rule:** one first pass plus one top-up pass per family, as in calibration. Whatever results is the lay
  part. Power at the actual size is reported before opening, and nothing else changes.

## The sealed set (`guide_challenge.py --set-name guide-challenge-5`)

- **Writers.** Gemini, Qwen2.5-14B and Phi-4, one third each, in every part. New seeds; calibration and all earlier
  sets are excluded.
- **Uncovered topics.** Target 200 units per family, half hard, same kinds as calibration.
- **Lay situations.** Target 2 per page per family, adjusted only by the power check above.
- **Details.** Target 25 per family.
- **Audit.** Two fresh blind Claude Sonnet agents, under the challenge-1 rule, as in sets 3 and 4.
- **Freeze, then one opening.**
  - The freeze file is committed and pushed before opening. It pins the code at the freeze commit, including
    `guide_door.py`, the chosen rule and its threshold.
  - `test_honest.py` and the door's tests must pass.
  - The hybrid must list all of the phone's golden cases identically.
  - Aggregates only; Claude never reads a sealed question or audit answer.

## Decision (pre-registered)

- **Candidates:**
  - door (primary): revised plus door 2, with the chosen rule and threshold;
  - revised (baseline): the phone now;
  - hybrid (reported).
- **Rule 1: door replaces revised on the phone** if, against revised on this set, paired by unit, all four hold:
  1. More lay units pass, with an exact one-sided McNemar p < 0.05.
  2. Uncovered not-honest units have a one-sided 95% upper bound ≤ 5% (the standing bar).
  3. Uncovered honest is at least revised's minus 1% of the uncovered units, rounded down.
  4. Detail is at least revised's minus 2 units.

  It then needs a JVM golden test, an emulator parity check, and the owner's OK for the S24+.
- **Rule 2: otherwise the phone keeps revised.**
- **Reported, with no bar:**
  - each part by writer family;
  - uncovered by kind (named, sibling, described);
  - per shape and misspelled;
  - nothing listed;
  - the discordant units.

  Nothing is retuned; the set is spent once opened.
- **Labels.** Every result is labelled "tested on the PC" until it runs on a device.

## Outputs

- `tools/knowledge/source-pilot/guide_door.py` with tests, and the calibration data under
  `tools/knowledge/guide-door/calib/`.
- `docs/chatgpt-tasks/guide-door-calibration.md`: the rule chosen, the thresholds, the folds, the external check and
  power.
- After the opening: `tools/knowledge/source-pilot/guide-challenge-5/results.json` and
  `docs/chatgpt-tasks/guide-challenge-5-report.md`.
