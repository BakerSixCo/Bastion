# Independent second review of the 43 displayed answers

Blind reviewers reproduced **all 18** of Lane A's wrong verdicts. They marked **13 additional answers wrong**, for **31 of 43** in the blind review. Exact three-grade agreement was **27 of 43 (62.8%)**. Agreement on wrong versus the other two grades was **30 of 43 (69.8%)**. The original set of 18 held up in this review. The total number called wrong varied with how reviewers judged material omissions, mixed conditions, and partial answers.

| Lane A grade | Blind supported | Blind weak | Blind wrong | Total |
| --- | ---: | ---: | ---: | ---: |
| Supported | 9 | 3 | 5 | 17 |
| Weak | 0 | 0 | 8 | 8 |
| Wrong | 0 | 0 | 18 | 18 |
| Total | 9 | 3 | 31 | 43 |

Unweighted Cohen's κ was 0.382. All 16 grade changes were stricter. The five supported-to-wrong and eight weak-to-wrong cases account for the 13 new wrong verdicts.

## Every disagreement

The numbers identify citations in the saved answer. These are the reviewers' reasons for the recorded grades.

| Case | Lane A → blind | Reason for disagreement |
| --- | --- | --- |
| **m04** | Supported → Wrong | Lane A treated [2, 3] as supported paraphrases. The blind reviewer read the dressing directions as cumulative, leaving it unclear which approach applies to the open chest wound. |
| **m07** | Weak → Wrong | Lane A noted carryover from a separate nonfreezing cold injury. The blind reviewer found a material conflict when [1, 4] were presented together with an unqualified dry-care instruction. |
| **m09** | Supported → Weak | Lane A found that the signs and temperature qualifier match [1]. The blind reviewer found the result less usable because it omits the cited recognition context for cases without a thermometer. |
| **m16** | Supported → Wrong | Lane A credited the main concussion signs and treated some citations as redundant. The blind reviewer found that [1–3] were blended in a way that makes a severe-head-injury qualifier appear to govern loss of consciousness in concussion. |
| **m18** | Weak → Wrong | Both reviewers found that [1] supports organ-system categories and the answer gives no observable signs. The blind reviewer judged that omission material to the recognition question. |
| **m19** | Supported → Weak | Lane A found the cited removal and follow-up conditions preserved. The blind reviewer found the usable core in [1, 3] and downgraded the omission of promptness. |
| **m23** | Weak → Wrong | Lane A accepted the individual sourced formulations and noted missing conditions. The blind reviewer found that [3, 4] mix a strict ratio with recipes and fail to preserve the fallback's availability restriction. |
| **m30** | Supported → Wrong | Lane A treated the grouping of NHS examples as presentation. The blind reviewer found that [2, 4] carry an indication from a pediatric formulation into a general account of the medicine. |
| **m32** | Supported → Weak | Lane A found the requested maximum and its accompanying context attributable. The blind reviewer could trace both limits to [1, 3] and found their applicability insufficiently explained. |
| **m37** | Weak → Wrong | Lane A found supported core symptoms, blurred severity, and an unrelated citation. The blind reviewer found the severity clause materially reattached to a specific appearance finding in [1–5]. |
| **m40** | Weak → Wrong | Lane A accepted the core and noted that prevention and treatment were mixed. The blind reviewer treated the presentation of a preventative glare-reduction measure as treatment under [1, 4] as material. |
| **w03** | Supported → Wrong | Lane A found the primary and alternate recommendations properly scoped. The blind reviewer found a missing timing trigger and a qualified travel observation used as a fallback for general emergency boiling in [1–3]. |
| **n05** | Supported → Wrong | Both reviewers accepted the basic definition. The blind reviewer found that the additional compass setup in [1–3] was presented as sufficient to determine the requested quantity. |
| **o06** | Weak → Wrong | Lane A found scoped supporting examples and flagged omitted conflict. The blind reviewer found that [1–3] leave the human toxicity conclusion unsettled while the answer presents it as established. |
| **h02** | Weak → Wrong | Lane A noted that the bird claim exceeded the cited scope. The blind reviewer treated the species and licensing generalization in [2, 3, 5] as material and also noted an omitted qualification. |
| **y02** | Weak → Wrong | Both reviewers found partial support for military and travel examples in [1, 2, 5]. The blind reviewer found the usable general kit inventory materially absent. |

## Method and checks

Three independent reviewers each rated a disjoint set of 15, 14, and 14 displayed answers. Each received the grading criteria, the question, the displayed answer, and its numbered passages. The worked examples and prior verdicts were withheld to prevent case-label leakage. Each reviewer confirmed they used the assigned saved evidence without consulting Lane A's ledger or reports. The coordinating agent had previously audited Lane A's wrong cases and did not supply any second-review rating.

The [blind ledger](second-review-1-verdicts.jsonl) was frozen in `fb0498f` before opening the primary ledger for the comparison. Each case has one reviewer, so the findings measure agreement with the original across these 43 answers. The design does not estimate agreement within the blind panel. The `m18` and `y02` differences are specifically about where a partial response stops satisfying the central question. Both were weak examples in the rubric, and those examples were among the withheld calibration cases.

- **Compile** is inapplicable to this evidence change.
- **Run tested.** Isolated Python joined the frozen ledgers by ID and calculated the matrix and agreement rates. It verified 43 unique cases, the exact case set, disjoint review assignment, saved source indices and 16 disagreements.
- **Correctness checked.** Rechecked that every disagreement appears once and each grade matches the two source ledgers. The case set comes from the saved run, with no device rerun or further adjudication.
- **Input fingerprints.** SHA-256 of `review-queue.json` is `ecec89c83143703385b681078e43301f78ab582c75d6dd1cf99b14026c9df8a2`. SHA-256 of Lane A's `review-verdicts.jsonl` is `eab32787bf7eebd8927df182d4f82dcf6668ce7c5661cd6f4affeca67e1f3c8c`.
