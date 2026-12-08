### 1. Ship the library

**(c) Ship offline library search and topic browsing. Keep the Ask menu off.** The 0.815 floor retrieves only 35/79 lay groups. Its zero near misses came from the same negatives used to pick it. Strict-only search is a useful baseline, but every word can appear in a card whose advice still fails to apply. The 79/79 publisher-worded result measures findability when users already know the vocabulary.

### 2. Keep the near-miss gate

Count any card in the Ask menu for a negative group as a failure. Track flagged same-subject cards and unrelated cards separately for diagnosis. A CPR card can look actionable even with “Not mentioned: asthma.” When the library lacks coverage, say so plainly and label the fallback as library search. Test the fallback presentation too.

For a future Ask release, require a one-sided 95% upper bound of **5%** on negative groups showing any card, zero observed dangerously misleading cards anywhere in the menu, and zero wrong cards above a right one. Keep **80% grouped lay recall@5** as the usefulness gate, with a confidence interval. These are proposed release gates. Human factors validation is the established way to test whether users understand the distinction under pressure. [FDA human factors guidance](https://www.fda.gov/files/medical%20devices/published/Applying-Human-Factors-and-Usability-Engineering-to-Medical-Devices---Guidance-for-Industry-and-Food-and-Drug-Administration-Staff.pdf)

### 3. Calibrate abstention by question group

Use the **risk–coverage tradeoff**. Tune candidate cutoffs, then check the chosen cutoff on separate calibration groups with an exact one-sided binomial bound. Count a negative group as a failure if any variant shows a card, including a strict hit. Even 0/142 on independent groups would give an upper bound of about 2.1%. Base any score margin on measured variation across supported Android runtimes. Freeze the cards, model, tokenizer, ranking, cutoff, and tie rules before opening the holdout. [Selective classification](https://arxiv.org/abs/1705.08500), [NIST exact binomial limits](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm)

Yes, include independently generated paraphrases before sealing the holdout. Use a non-Google generator blind to cards and scores, with distinct underlying scenarios. Shared authorship raises a bias concern, and synthetic queries alone leave real-user performance unverified.

### 4. Work in this order

Verify library search and browsing on low-end Android. On development data, test source-grounded lay synonyms and explicit checks for qualifiers before trying another embedding model. Include paired covered and uncovered queries that differ by one qualifier. Calibrate and freeze any candidate that clears the development gates, then open the holdout once. If it fails, keep Ask off and use a fresh sealed holdout for the next candidate.