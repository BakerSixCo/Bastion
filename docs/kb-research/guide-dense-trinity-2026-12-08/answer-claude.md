# Claude (Fable 5.2), sealed before Gemini and GPT saw the brief

VERDICT: Do not freeze and open the holdout yet. The direction is promising, but the one-use holdout would be spent on a test that cannot certify the uncovered bar, with a floor that may not survive the phone runtime, against a lexical baseline that was never tuned. Four cheap steps come first.

1. The holdout is too small for the 95% bar. Even if the true listing rate equals the tuning rate (1/27, 3.7%), 25 questions fail (2 or more listed) about 24% of the time; a true rate of 8% still passes about 40% of the time. Before opening, extend the sealed uncovered set by code to at least 93 questions (at most 1 listed gives a 95% upper bound of about 5%), or 59 with 0 listed. This is the standard exact binomial (Clopper-Pearson) bound.

2. The added questions need new shapes. Two templates set the floor, and people type "malaria" or "snake bite kid", not "first aid for X". Cosine scores shift with query length, so a floor read off long template questions may not transfer. Add sealed bare-keyword, misspelled and two-word queries, for both covered and uncovered topics.

3. The trick-kind result is being read backwards. At 0.42 nothing is listed for 34/37 contraindication, 16/22 subsymptom and 7/11 negation questions whose subject IS covered. A user typing "nosebleed on warfarin" gets an empty list where filter A shows the nosebleed page. That is a recall loss the lay bar does not see. Pre-register a bar for it (the covered subject's page listed, with the unplaced words shown), or the "win" on uncovered topics is partly the floor cutting long queries.

4. The baseline is a strawman. Only ANY-word (A) and ALL-word (B) were measured. Established practice is a tuned lexical baseline before dense retrieval: BM25 with minimum-should-match or a score floor, template phrases ("first aid", "how to") as stop-phrases, and a build-time entry-term list of lay synonyms per page (controlled vocabulary, like MeSH entry terms or a book index's "see" references). For 57 pages and 867 names that list is small, deterministic, inspectable, and fits the project's "written at build time, matched on the phone" design. The owner's rule says "beats plain search"; plain search has not yet had a fair run. Measure it on the tuning set first.

5. Evaluate the artifact that ships. The floor's margin is 0.03 to 0.05; a quantised LiteRT model will move scores by an unknown amount versus the bfloat16 PC run. Do the phone spike and a PC-versus-phone score parity check before freezing; open the holdout with the exact weights and runtime. First check the cheapest blocker: whether Google's gated release can be obtained at all without signing in, and whether Gemma terms suit a GPL kit. If not, EmbeddingGemma is out, and bge-small has no margin.

6. Same-family risk is real but partly answered: bge-small also beats A on recall. Still add paraphrases from a non-Google writer, and note the paraphrases derive from FAQ questions that may themselves be among the 867 names (leakage toward heading matches).

7. Best-single-name scoring is a maximum over 867 names: false listings rise as pages are added. Make the rule explicit: any change to pages, names, model or runtime voids the floor and needs a fresh sealed set.

8. Pass rule once fixed: both bars, better than A on both, the covered-subject bar in point 3, all on the shipping artifact. On failure: the phone keeps A, the holdout is spent, no retuning against it.

9. Is a 300M model right for a title filter? Not yet proven. Hybrid practice is lexical first, dense as a labelled supplement ("related by meaning"), so the "Words not in any guide" honesty is kept. Add it only if it beats the tuned lexical baseline in point 4.
