# Tags fix: Claude's answer (blind, 2026-12-09)

## 1. Diagnosis (largest first)

1. **Ranking evidence was used as listing evidence.** The tag gate is a union of doors (tag word + cosine 0.63, OR cosine 0.72). A union can only accept more than the certified gate. About 970 model-written tags hold generic words (pain, fever, water, child), so most uncovered topics hit a tag word and drop to the 0.63 bar.
2. **Max over more vectors inflates cosine.** Each page's best cosine is now taken over names plus about 25 tags and situations. The maximum of more draws is higher for any query, so 0.72 here is looser than the hybrid's 0.73.
3. **The unknown-word list shrank.** Tag words are model paraphrases, yet they removed words from "Words not in any guide", the fallback that made the hybrid honest when it did list something.
4. **Tuned to one writer on 60 uncovered lines.** Decoys and thresholds fit Gemini's dev topics. Decoys are known unknowns; fresh topics are unknown unknowns (the open-set recognition problem).
5. **Details lost in ordering.** Raw IDF sums reward a page matching the rare detail word over the subject's page; RRF with k = 5 is steep (the standard is 60), so one tag rank outvotes meaning; the decoy margin rejects a subject page when the detail resembles a decoy.

## 2. The fix

Split the two decisions: **selective retrieval with a reject option** (Chow 1970; El-Yaniv and Wiener 2010). One rule decides whether to list; a separate one orders.

**Listing, door 1:** the certified hybrid gate, unchanged.

**Listing, door 2** (only where door 1 lists nothing; recovers the remaining lay gain). All must hold:
- No content word of the query is unknown under the hybrid's vocabulary. An uncovered topic usually carries its own name.
- Two rankers agree: the top tag-word page and the top situation-meaning page are the same page (agreement-based abstention).
- Coverage, the owner's "5/5 before 4/5": matched tag words carry at least a set fraction of the query's IDF weight, with at least 2 distinct matches on that page. Normalised, not a raw sum.
- That fraction's threshold is set by risk control (section 4).
- It lists at most 2 pages.

**Order:** fielded lexical score (names weighted above tags, BM25F style) fused with meaning by RRF at k = 60 (Cormack et al. 2009). **Tag pages are added, never displace:** every page the hybrid lists stays in the first 5; tags fill the remaining places. Detail and lay are then at least the hybrid's by construction.

**"Words not in any guide":** the hybrid's vocabulary (page names and text) only. Never tag words.

## 3. The "revised" plan

Partial, and the right next step with two conditions.

- It is safe on "nothing listed" by construction. It is safe on "honest" only if the unknown-word list is the hybrid's.
- "Tag-ranked pages first, then the hybrid's own" can push the hybrid's correct page past place 5. Protect the hybrid's pages as above.
- It leaves every lay query where the hybrid lists nothing. On dev it keeps 54 of the 120-line gain (45%).
- **Power is the real risk.** Set 2 had 13 better, 1 worse. Forty-five percent of that is about 6 better. Exact one-sided McNemar: 6 vs 0 gives p = 0.016, 7 vs 1 gives 0.035, 6 vs 1 gives 0.0625, 5 vs 1 gives 0.109. It can be better and still fail.
- Where the hybrid already lists something for an uncovered query, revised changes which pages show. No metric sees that; report it.

Worth the set: yes, sets cost model time only. Build door 2 on dev now; it needs its own sealed set.

## 4. Tuning without overfitting

- **Leave-one-writer-out** validation (leave-one-group-out, the domain-generalisation standard): dev sets from three families (Gemini, Qwen, one more local model). Set the threshold on two, check on the third, and keep it only if it holds for every held-out writer. Group folds by topic too.
- **Risk-controlled thresholds**, not best accuracy: pick the strictest threshold whose Clopper-Pearson upper 95% bound on false listing meets half the bar (conformal risk control, Learn-then-Test; Angelopoulos et al.). Zero failures in 300 units bounds at 1%.
- **Many more negatives:** 1,000 or more uncovered topics, weighted to hard ones (sibling conditions, same symptoms, described without the name). Mine the ones the current gate lists, tune on half, test on the untouched half.
- One threshold per door. Take the conservative side of any plateau.

## 5. Risks, and detection before opening

- **Too few discordant lay pairs** (revised). Count them on dev in units; if under about 8 expected, enlarge the lay part.
- **Displacement** when the hybrid lists 4 or 5 pages. With protection, displaced units on dev must be 0.
- **Shared-vocabulary inflation:** if the tag writer and the lay-test writer are the same family, the gain is overstated. Compare the gain by test writer.
- **Uncovered topics described without their name** pass door 2's first condition. Test with an adversarial "described, not named" set from a writer unused in tuning.
- **Unit rule:** three shapes must all pass, so per-line rates flatter. Evaluate dev in units.

## 6. Verdict

Ship order from tags and listing from the certified gate, with the hybrid's pages protected; win back the rest through a second, conjunctive, risk-controlled door proven on its own sealed set.
