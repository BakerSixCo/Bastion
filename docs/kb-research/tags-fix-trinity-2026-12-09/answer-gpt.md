## 1. Diagnosis

My ranking of likely causes is below. The sealed totals establish the regressions, but they cannot apportion them among components.

1. **Tags widened page admission.** Each page gained roughly 25 chances to produce a high cosine. Taking the maximum can only raise a page’s score when vectors are added. A shared symptom can also trigger the lexical branch, and a page can pass while scoring 0.02 below the best decoy. A verbatim snippet proves the symptom occurs on the page. It does little to distinguish a covered condition from an uncovered condition sharing that symptom. Empty uncovered units fell from 142 to 102.
2. **Tags weakened the warning independently.** A generated tag can absorb the only word that identifies the uncovered topic. That matters precisely when a plausible wrong page has already passed. Twenty-seven units failed honesty. Replaying identical lists with each warning vocabulary would isolate this effect.
3. **An unsupported detail can defeat a supported subject twice.** An added drug or gear name can pull whole-query cosine toward a decoy and exclude the subject page. If the page survives, a competing page matching a rare modifier can displace it from the five. The 57 versus 61 result calls for logging both exclusion and displacement.
4. **Tuning underestimated fresh-topic risk.** The uncovered result reversed even with Gemini writing both sets. Topic selection alone can change the difficulty. The experiment does not isolate writer effects.

## 2. The fix

Use **two-stage retrieval with a reject option**. Treat generated lay descriptions as **document expansion**. That method has evidence for improving retrieval, and your 13 lay wins against one loss are direct evidence for this library. [Document Expansion by Query Prediction](https://arxiv.org/abs/1904.08375) · [Selective Classification](https://papers.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html)

- **Listing.** Run the unchanged hybrid on the original query. If empty, stop. Otherwise retain every page in its original top five. Fill spare slots only with page-specific tag hits: require a complete subject alias or all defining cues from one indexed situation. Build those entries offline from individual passages. Have a second model check whether the passage supports the whole situation and challenge each entry with a similar uncovered subject.
- **Order.** Select the retained pages and qualifying extras first. Use the existing tag fusion to rank extras for available slots, then order the selected pages, giving an explicit title or topic-name match precedence. This preserves every hybrid detail success at five. A full hybrid list leaves no room for a new page.
- **Warning.** Use the hybrid’s original normalization and vocabulary from official names and page text. Keep the original query words available for display. An absent modifier can then be named while the covered subject page stays visible.

## 3. Is “revised” worth the seal?

**Partial, and worth one sealed test if it passes an independent rehearsal.** The hybrid switch guarantees identical empty results. Identical honesty also requires identical topic-word warnings. Neither guarantees identical visible pages: “tags first” can put a persuasive wrong page first or push the correct subject to sixth.

Revised recovered **54 of the 120 incremental dev hits, or 45%**. Those are lines, while release is decided on units. Before opening challenge-3, count lay misses where hybrid stayed empty, opened with a spare slot, or returned five pages missing the target. That gives a ceiling for my more conservative design. Keep challenge-3 for its frozen candidate.

## 4. Tuning without overfitting

Freeze the hybrid thresholds for this iteration. For a future rule that can reopen empty queries, split by **topic family** before generating wording. Keep sibling conditions and all four shapes together. Cross writer families with all three task types, hold one writer family out, and include uncovered siblings deliberately written to resemble covered cases. [Adversarial unanswerables in SQuAD](https://aclanthology.org/P18-2124/)

Choose one rule on development data. On independent calibration topics, require the one-sided 95% **Clopper–Pearson** upper bound on unit-level dishonesty to be at most 5%. Zero failures require at least 59 independent uncovered units. If selecting among thresholds on calibration data, use multiplicity-controlled **Learn then Test**. Retain the separate paired release criteria. These bounds concern the sampled topic distribution. Transfer to another writer requires testing. [Learn then Test](https://arxiv.org/abs/2110.01052)

## 5. Risks and pre-seal checks

On unsealed topics, add an unsupported detail to a covered query, then swap the covered subject for an uncovered sibling while retaining its symptoms. Record the warning, first page, and subject rank for each shape. Report plausible wrong first pages even when a warning earns an honesty pass. Inspect misspellings separately because the release unit omits them. Synthetic rehearsal can expose failures, but it cannot establish field performance.

## 6. One-line verdict

Keep the hybrid’s abstention and literal warning, protect its five-page successes, and let passage-supported lay tags earn spare slots.