# List-bars trinity, 2026-12-07: consensus

Owner 12-07: "Ask trin", on the one-list result (`docs/chatgpt-tasks/one-list-1-report.md`): no floor met 80% lay
recall at ≤5% near misses, with either plain search or meaning-based ranking. Brief: `brief.txt`. Claude's answer
was sealed first (a5b2f22f). Gemini (gemini-4-neon-high, agy) and GPT (Codex, high reasoning) answered blind and in
parallel.

Arithmetic checked:
- GPT: 0 of 142 gives a one-sided 95% upper bound of 1 − 0.05^(1/142) = 2.1%. Correct.
- Claude's sealed estimate of the holdout's off-topic units was wrong; the sealed text stays as written. The off-topic
  units are the adjacent, topic and identify families: 21 + 25 + 10 = 56. At 0 of 56, the bound is 5.2%, not "about
  70 units, about 4%".

**Verdict:**
- No list ships in Ask yet (3/3). The 0.815 floor is not a result, because it was read off the negatives it was judged
  on (3/3).
- The evaluation is fixed first: independent non-Google paraphrases, a separate calibration split, and an exact bound
  (3/3).
- The design that ships is not decided. Claude: meaning-based list, conditionally. Gemini: a compact model plus
  synonym expansion. GPT: library search and browsing, Ask list off.

## 3/3: agreed

1. **Nothing in the Ask list ships until a frozen candidate passes the sealed holdout once.** If it fails, a fresh
   holdout is needed before the next candidate.
2. **The floor is calibrated on separate data, with a finite-sample bound.**
   - Claude: Learn-then-Test.
   - Gemini: split tuning into development and calibration; conformal risk control (RCPS).
   - GPT: risk–coverage tradeoff, checked on separate calibration groups with an exact one-sided binomial bound.
   - Then freeze the cards, model, tokenizer, ranking, cutoff and tie rules, and open the holdout once.
3. **Independently written lay questions before the holdout is sealed.**
   - Written by a non-Google family. Gemini paraphrases scored by a Google embedding is a shared-bias risk.
   - GPT: the generator must be blind to the cards and scores, and write distinct scenarios.
   - Gemini: public consumer-health question sets could add real wording.
   - GPT: synthetic questions alone leave real-user performance unverified.
4. **Wrong card above the right one: 0.**
5. **Track near misses by kind:** a card on a different subject versus a same-subject card missing a qualifier.

## 2/3: majority

- **Split the near-miss gate by harm** (Claude, Gemini; GPT: count any card as a failure, and split only for
  diagnosis).
  - **A different-subject card, any card for an uncovered topic, or any card for an edibility question is a critical
    miss.** Claude: 0 observed, bound reported. Gemini: ≤1–2%, target 0.
  - **A same-subject card missing a qualifier is allowed only if the missing qualifier is shown unmistakably.** Gemini's
    wording: "Covers anaphylaxis; does NOT cover warfarin". Claude: checked by code on every listing. Gemini: ≤5%
    misleading or unflagged.
- **Lower the 80% lay-recall bar** (Claude, Gemini; GPT keeps 80% with a confidence interval). The two disagree on the
  value: Claude about 40% and better than strict-only; Gemini 60–70%. A miss is safe only if the fallback is safe; see
  the next item.
- **The fallback below "No matching card" is not automatically safe** (Gemini, GPT; Claude assumed it was). The
  library passage search there has no floor, and its near-miss behaviour has not been measured.
  - Gemini: floor it or remove it.
  - GPT: label it plainly as library search and test how it is presented.
- **Try source-grounded lay synonyms before, or alongside, another embedding model** (Gemini, GPT).
  - Gemini: an offline consumer-health vocabulary such as MedlinePlus's "also called" names.
  - GPT: synonyms taken from the sources, plus explicit checks for qualifiers.
- **Think twice about a 300 MB model** (Gemini, GPT).
  - Gemini: prefer a compact encoder of 50–100 MB.
  - GPT: synonyms and qualifier checks before trying another embedding model.

## 1/3: noted

- **Adopted:**
  - GPT: base the score margin on how much scores vary between supported Android runtimes and the PC. A floor set on
    PC vectors must hold on the phone.
  - GPT: add paired covered and uncovered questions that differ only by one qualifier.
  - GPT: until a candidate passes, ship library search and topic browsing, with the Ask list off. Release builds
    already show no source-card list (it is debug-only).
- **Not adopted now:** GPT asks for human-factors validation of the flags. It is already in the 12-06 acceptance
  method (about 15 lay users), at that milestone.

## Open for the owner before anything is frozen

- **The near-miss gate.** Option A, by harm: different-subject cards gated to 0; same-subject cards allowed if the
  qualifier is flagged. Option B, any card is a failure: a 95% bound of 5% or less.
- **The lay-recall bar:** about 40%, 60–70%, or 80%.
- **Which candidates to try:** source-grounded synonyms, a compact encoder, EmbeddingGemma.

## Next, if approved (evaluation fixes, no design chosen)

1. Label each negative by kind and base subject (code), and add paired one-qualifier questions.
2. Write independent lay paraphrases and negative rewordings with a non-Google model: local Qwen on the PC, at no
   subscription cost.
3. Split tuning into development and calibration.
4. Measure the library-search fallback against the negatives.
