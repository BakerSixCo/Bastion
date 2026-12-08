**1. Two-list design — Reject**
The two-list split is wrong for a safety-critical mobile app. Strict-only fails users (2.5% lay recall causes dangerous false negatives), while a top "Matches" list invites **automation bias** (Parasuraman & Riley) by implying verified answers and sits empty ~97% of the time on lay queries. Follow **information-retrieval framing** (Nielsen Norman Group mobile search patterns; IEC 62366 usability engineering): use **one ranked list** labelled plainly as offline library search results, never "answers." Boost strict hits within that list without a separate "verified" tier.

**2. Search list rules — Change**
Unthresholded BM25 breaks the "not covered" rule by always returning up to 5 cards, surfacing dangerous near-misses (snake bite for spider bite; mountain sickness for radiation). The list must:
- **Abstain on weak matches** using a calibrated BM25 score and IDF-weighted term-coverage floor (plus score-drop pruning), showing "Not covered in offline library" when nothing passes.
- **Show term transparency** (Hearst, *Search User Interfaces*): highlight matched terms in the heading path and flag *unmatched* content words (e.g., `Not mentioned: "spider"`), helping stressed users spot mismatches—especially on medical topics.
- **Cap at 3–5 cards** showing heading path, publisher, audience, date, and inherited warnings; never show clipped snippets that drop negations ("Do NOT").
- **Label neutrally** ("Library sections with your words — check if it applies") and keep pre-search refusals for identification hazards (wild plants/mushrooms).

**3. Pre-ship measurement & holdout — Change**
BM25 has zero negative-set metrics. Follow **Cranfield/TREC IR evaluation** with **abstention-aware metrics** and a **pre-registered holdout protocol**:
- Measure on tuning first: (a) **Near-miss False-Positive Rate** on the 142 negatives plus lay-paraphrased negatives (bar: <=5% any result; 0% critical medical swaps at rank 1); (b) **Lay Recall@5** (>=80%) and **Recall@1 / MRR** (>=50% / >=0.60); (c) **Wrong-topic-above-right rate** (<=5%).
- Before opening the one-shot holdout, add sealed lay paraphrases of the negatives via the same blind method, freeze tokenizer, BM25 weights, abstention cutoffs, and bars in a committed spec, then open once. If any bar fails, build a new holdout—never re-tune on it.

**4. "No model on the finding path" — Accept for v1 (Change rationale)**
BM25 already delivers 83% lay Recall@5 with zero model footprint, deterministic output, and explainable matching—right for v1. Plainly, though, stopping embeddings conflated *generation* (hallucinating text) with *neural retrieval* (ranking verbatim cards). Since pure embeddings often worsen near-miss confusion ("spider bite" sits close to "snake bite"), ship BM25 first. Later, test **hybrid retrieval (BM25 + small bi-encoder via Reciprocal Rank Fusion)** only if it lifts lay Recall@5 without raising near-miss FPR or breaching offline RAM/latency budgets.

**5. Next step — Reject building on the phone now**
Do not build the Android UI yet. First: (1) evaluate BM25 on the 142 negatives and tune abstention plus unmatched-term flagging on tuning; (2) freeze and pass the sealed holdout; (3) then build the single-list phone UI.
