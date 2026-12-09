# Claude (Fable 5.2), sealed before Gemini and GPT saw the brief

**Verdict: the index is missing situation words, not model capacity, so fix the document side with checked build-time aliases (doc2query), measure on a new cross-family sealed set, and do not touch the on-phone model yet.**

The evidence is in the brief: an 8B embedder hit the same ceiling as the small one. That is vocabulary mismatch on the page side, and the textbook fix is document expansion (Nogueira et al. 2019, doc2query; Gospodinov et al. 2023, Doc2Query--, which filters bad expansions).

## 1. Ranking

1. **(a) Build-time aliases — highest gain, low risk.** The phone change is small: more vectors, same model, same parity method. 57 pages × ~60 aliases ≈ 3,400 vectors × 768 floats × 4 bytes ≈ 10.5 MB, searched by brute force.
   - Score a page by the mean of its top 3 alias cosines, or require 2 aliases of the same page among the nearest 10. One bad alias then cannot list a page alone.
   - Add decoy aliases for uncovered topics as a reject class (open-set nearest neighbour): if the nearest neighbours are decoys, list nothing.
2. **(c) in extractive form — moderate gain, needs an owner change to decision 20.** Embed the publisher's own symptom and sign sentences ("cannot speak", "lips turn blue"), chosen at build time, word for word. No AI text is involved. The risk is that page text mentions many things, so uncovered topics get noisier; limit it to signs and "when to" sections. Do it only if (a) falls short.
3. **(b) Fine-tune — later, if ever.** Its training data is the alias set, so (a) must exist first. With 57 pages it overfits, it voids the 578/578 parity, and uncovered behaviour must be re-certified. Standard practice (Promptagator, Dai et al. 2022; GPL, Wang et al. 2022) puts it after index expansion is measured.
4. **(d) — only as a fallback.** When nothing is listed, show the 41 topic names. A triage tree written by us is our own medical text, which the source rule forbids; use one only if an official body publishes it.

**Reject (e).** The 8B result already answered it. A cross-encoder over names reads the same empty names.

## 2. Aliases and the "no AI answers" rule

There is no conflict. An alias is an index entry term, like a librarian's "see" reference or a MeSH entry term. It is never shown, it contains no advice, and the user still picks from official page names. Record it as an owner decision, and restrict aliases to situations (never actions or doses).

Checking thousands without paid reviewers:

- **Two families write**, from the page text, and each alias cites the page sentence that supports it.
- **Round-trip filter (Promptagator's consistency filter):** a family that did not write the alias sees only the alias and the 57 pages, and picks up to two pages or "none". Keep the alias only if its page is picked first. Aliases that fit two pages (heat exhaustion and heat stroke) are attached to both.
- **Measure the filter with planted errors:** swap 300 aliases onto confusable wrong pages, blind. With 0 misses the 95% bound is 3/300 = 1%. The filter qualifies only at that level.
- **Decoy check:** no alias may be the nearest neighbour of an uncovered tuning item.
- **Remaining risk is bounded by design:** a wrong alias costs a rank in a list of five named official pages; it never produces a shown answer.

## 3. The next sealed test

- **Build a situation-style tuning set first.** None exists, and the sealed set cannot be the first look.
- **Separate families by role.** If aliases come from families A and B, the test is written by family C plus a local open-weight family, and audited blind by a family that wrote neither. Report by writer family; each stratum must pass.
- **Add a human-written anchor.** 50 situations from the owner and friends cost nothing and are the only text no model wrote.
- **Writers get page text, not names,** with title words banned. Scenarios are new, not rephrasings of the spent set.
- **Freeze thresholds and rules before opening;** open once.

Sizes (one-sided 95%, 80% power):

- **Lay, bar 80%.** If the true rate is 85%: n = ((1.645·√(0.8·0.2) + 0.84·√(0.85·0.15)) / 0.05)² = ((0.658 + 0.300)/0.05)² ≈ 367. Use **400 units**; the pass mark is about 0.80 + 1.645·√(0.16/400) = 0.833, so **334 of 400**. If the true rate is 83%, n ≈ 1,050, so a fix that only just clears 80% cannot be proven.
- **The old bar was not a 95% claim.** 133 of 166 is a point estimate.
- **Units cluster by page** (about 7 per page). Use a page-level bootstrap for the interval.
- **Uncovered, bound 5%.** Zero failures needs ln 0.05 / ln 0.95 = 58.4, so 59. Realistically use **300 units, at most 8 failures** (Poisson upper limit for 8 is 14.43; 14.43/300 = 4.8%; 9 gives 5.2%). Today's 6 of 188 is 3.2%, and at a true 3% the test would need about 630 units, so the fix must also cut uncovered failures to about 1.5–2%.

## 4. Is 80% realistic?

As a point estimate with aliases, plausibly; my guess is 70–85%, and it is a guess. Two things work against it:

- **The all-three-shapes rule is conjunctive.** If shapes were independent, 80% per unit needs 0.8^(1/3) = 93% per shape.
- **Some situations are truly ambiguous.** Blue lips fits choking, carbon monoxide and drowning.

Keep 80% as the bar, proven as a lower bound (334 of 400). Report each shape separately. Add a stricter bar for the time-critical topics (choking, bleeding, heat stroke, carbon monoxide): right page in the first 3 for 90%. Never trade the uncovered bound for lay gains.

## 5. What I would not do

- Rewrite the query on the phone with a generative model (HyDE): rule 1 forbids it.
- Lower the 0.73 threshold globally, or bring back the subject gate.
- Fine-tune before aliases are measured.
- Tune on, or re-score as evidence, either spent sealed set.
- Let one family write both the aliases and the test.
- Show aliases, or let an alias carry advice.
- Ship before the real phone's latency is measured; 320 ms is an emulator figure.
