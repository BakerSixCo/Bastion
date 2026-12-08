# Claude's answer (sealed before Gemini and GPT were asked)

**1. Design: (a), changed.** The meaning-based list, with strict hits first. On tuning it dominates plain search at
every near-miss rate: at 0 of 142 negatives listed, it finds 35 of 79 lay groups, against 3. Strict-only is safe but
almost useless for lay wording. Before it ships:
- Its phone cost must be measured (about 300 MB plus a runtime; latency, RAM, indexing).
- The floor must survive a sealed holdout.

The floor at 0.815 is read off the very negatives it is judged on, so it is not yet a result.

**2. Bars: split the near-miss failure by harm.**
- **A different-subject card** (snake bite for anaphylaxis), any card for an uncovered topic, or any card for a
  specimen-edibility question: a critical miss.
  - Bar: 0 observed on the holdout, with the pooled one-sided 95% bound reported.
  - Report those units apart from the rest. About 70 of the holdout's units are of this kind, so the bound will be
    about 4%, not 1%; say so.
- **A same-subject card for a covered subject plus an uncovered qualifier** (the CPR card for an asthma question): the
  card is relevant, and the qualifier gap is the risk.
  - Allowed only if the qualifier is named in "Not mentioned" on that entry, checked by code on every such listing.
    Bar: 100%.
  - Function-word noise ("still", "given") should be dropped from the flag, so the qualifier stands out.
  - To score this, each negative needs its base subject card labelled. The question templates already know it.
- **Lay recall is a usefulness floor, not safety.** Gate it at the frozen build's tuning value minus a small
  tolerance (about 40%), and require its lower bound to beat strict-only. 80% is not reachable with any measured
  ranker at an acceptable near-miss rate. Keeping it would only push the floor down.

**3. Floor setting.** Calibrate the threshold with a finite-sample method, Learn-then-Test (Angelopoulos et al.,
2021), or a simple margin, on tuning only. Freeze it with the critical-miss rule above, then open the holdout once.

Yes, the family overlap matters. The holdout paraphrases and the negative rewordings should come from a non-Google
family, for example a local Qwen on the PC (no internet cost) or GPT. A Gemma ranker scored on Gemini wording is the
textbook shared-bias problem.

**4. Order.**
1. Label each negative's base subject (code, from the templates). Rescore tuning under the split bars.
2. Write sealed holdout paraphrases and negative rewordings with a non-Google family.
3. Calibrate the floor and set the bars on tuning, then freeze.
4. Open the holdout once.
5. Measure EmbeddingGemma on the S24+: latency, RAM, APK or storage, and card and document indexing time.
6. Only then build the phone screen.

If the holdout fails, the result stands: strict list plus library passages, and a fresh holdout before any retry.
