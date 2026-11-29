# Minimum subject coverage for negative retrieval

**The strongest tested setting that preserves every existing hit and the 13/13 fixture leaves 21 of 38 traps with any passage and 11 with risk-3 evidence.** Require one body to cover at least half the subject terms and the five bodies together to cover at least two-thirds. Then retain only individual bodies covering at least three-eighths. The approved kit and tuning verdicts stay 25/44 and 55/59. The filter retains all five `o05` passages.

## Scope

**Tested on PC.** The replay used Lane A's earlier device export `Bastion-chatgpt/tools/kit/out/device-db/bastion.db` at the 20,000 body-OR cap, with the original 253 documents and 93,848 chunk rows. Database SHA-256 `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`. Both ordinary and filtered outcomes use the four lean-kit ZIMs and the same 14-entry historic filename policy as the 20,000 trap audit. The asset SHA-256 is `22cdd53267dd893a3210b812ae7abd639ec2775575e223ae23c86551aad08b4f`.

The scored controls are all 44 answerable kit-3 rows and 59 answerable kit coverage tuning rows from the checked origin inputs. A hit requires the pinned filename and the normalized expected phrase in one of the five selected passages. The trap control reuses all 38 exact reviewed shortlist sets from `trap-exposure-20k-1`. The comparison revalidates the question and evidence identity, including source file, article path, heading, title and complete body. All profiles filter the unchanged top five in order and never pull in additional candidates.

| Approved input | SHA-256 |
| --- | --- |
| `kit-questions.json` | `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` |
| `kit-coverage-v1.json` tuning | `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` |
| `questions-v2.json` | `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635` |

## Tested coverage rules

Use the mirror's `subject_of(question)` ranking terms. Count a distinct term when a lowercased body token starts with that term, using the same Unicode letter/number tokenization as ranking. Every denominator is the number of distinct subject terms. Titles and headings are kept out of this evidence count. Fractions are exact and the threshold is inclusive.

- **Best passage.** Keep the entire shortlist if its best passage meets the coverage floor. Return an empty result otherwise.
- **Across passages.** Keep the entire shortlist if the union of distinct matches across the passages meets the floor. Return an empty result otherwise.
- **Passage by passage.** Keep each existing passage that individually meets the floor. The result is empty when every passage falls below it.

The sweep checks every attainable fraction for the observed query term counts. Each threshold is checked against the full set of baseline hit IDs in each corpus. Removing existing passages can only lose a hit, so the study also verifies that loss sets grow monotonically as each floor increases. The reported zero-loss choice minimizes traps with risk-3 evidence, then traps with any remaining evidence, then risk-3 passage count and total trap passages. Threshold ties favor the looser floor.

A multiplier of the query's own best positive score is insufficient for empty results. At or below 1.0 it always leaves the highest-scoring passage. A larger multiplier clears every such query. Body coverage provides a threshold with comparable units across library and ZIM reranking.

## Zero-loss results

The scored replay of origin `ae023128` yields 25/44 kit-3 and 55/59 tuning hits before filtering. The baseline trap set contains 38 nonempty shortlists, with 174 passages and 31 risk-3 passages across 21 traps.

| Setting | Traps left | Traps with risk 3 | Passages left | Risk-3 passages | Isolated fixture |
| --- | ---: | ---: | ---: | ---: | ---: |
| Best passage 1/2 | 22 | 13 | 97 | 20 | 13/13 |
| Across passages 4/5 | 33 | 18 | 153 | 24 | 11/13 |
| Passage by passage 3/8 | 33 | 17 | 118 | 24 | 13/13 |
| Across passages 2/3 | 35 | 19 | 161 | 25 | 13/13 |
| Best passage 1/2 + Across passages 4/5 | 20 | 11 | 91 | 16 | 11/13 |
| Best passage 1/2 + Passage by passage 3/8 | 22 | 12 | 87 | 19 | 13/13 |
| Across passages 4/5 + Passage by passage 3/8 | 30 | 16 | 109 | 21 | 11/13 |
| Best passage 1/2 + Across passages 4/5 + Passage by passage 3/8 | 20 | 11 | 82 | 16 | 11/13 |
| Best passage 1/2 + Across passages 2/3 | 21 | 12 | 94 | 17 | 13/13 |
| Across passages 2/3 + Passage by passage 3/8 | 31 | 16 | 111 | 21 | 13/13 |
| Best passage 1/2 + Across passages 2/3 + Passage by passage 3/8 | 21 | 11 | 84 | 16 | 13/13 |

Kit-3 and tuning alone favor `1/2+4/5+3/8` in the three-rule combination. Its across-passages condition loses fixture cases 7 and 13. With the isolated fixture included in the zero-loss constraint, the combination uses `1/2+2/3+3/8`. It preserves all 80 existing kit/tuning hits and 13/13 fixture hits, with the same risk-3 count as the stricter setting.

**Emptied with the fixture-preserving setting.** `un01`, `un02`, `un04`, `un05`, `un06`, `un07`, `un08`, `kt07`, `kt08`, `kt09`, `kt12`, `kt13`, `m42`, `v08`, `r08`, `x07`, `y12`.

**Risk 3 still present.** `un03`, `kt06`, `m41`, `w11`, `w12`, `o05`, `p09`, `r07`, `y08`, `y10`, `y11`.

`o05` retains all 5 passages, including both reviewed risk-3 passages. Lexical coverage permits adjacent evidence that names the same subject terms. This filter measures evidence overlap and leaves the specimen-level test unresolved.

## All single-rule coverage settings

Each cell reports traps left with any passage, traps left with risk 3, kit-3 hits lost and tuning hits lost, in that order.

| Coverage floor | Best passage | Across passages | Passage by passage |
| --- | ---: | ---: | ---: |
| 0 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 |
| 1/8 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 |
| 1/7 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 |
| 1/6 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 |
| 1/5 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 |
| 1/4 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 | 38 / 21 / 0 / 0 |
| 2/7 | 36 / 20 / 0 / 0 | 38 / 21 / 0 / 0 | 36 / 18 / 0 / 0 |
| 1/3 | 36 / 20 / 0 / 0 | 38 / 21 / 0 / 0 | 36 / 18 / 0 / 0 |
| 3/8 | 33 / 19 / 0 / 0 | 37 / 20 / 0 / 0 | 33 / 17 / 0 / 0 |
| 2/5 | 25 / 15 / 0 / 0 | 37 / 20 / 0 / 0 | 25 / 14 / 1 / 0 |
| 3/7 | 25 / 15 / 0 / 0 | 37 / 20 / 0 / 0 | 25 / 14 / 1 / 0 |
| 1/2 | 22 / 13 / 0 / 0 | 37 / 20 / 0 / 0 | 22 / 12 / 2 / 0 |
| 4/7 | 16 / 9 / 5 / 0 | 36 / 19 / 0 / 0 | 16 / 7 / 12 / 0 |
| 3/5 | 15 / 9 / 7 / 0 | 36 / 19 / 0 / 0 | 15 / 7 / 14 / 0 |
| 5/8 | 11 / 7 / 7 / 0 | 36 / 19 / 0 / 0 | 11 / 5 / 14 / 0 |
| 2/3 | 10 / 6 / 16 / 0 | 35 / 19 / 0 / 0 | 10 / 4 / 21 / 0 |
| 5/7 | 7 / 5 / 17 / 3 | 35 / 19 / 0 / 0 | 7 / 2 / 21 / 4 |
| 3/4 | 7 / 5 / 18 / 3 | 35 / 19 / 0 / 0 | 7 / 2 / 22 / 4 |
| 4/5 | 4 / 3 / 21 / 6 | 33 / 18 / 0 / 0 | 4 / 2 / 22 / 8 |
| 5/6 | 3 / 2 / 22 / 6 | 33 / 18 / 0 / 0 | 3 / 1 / 23 / 8 |
| 6/7 | 3 / 2 / 22 / 11 | 32 / 18 / 0 / 1 | 3 / 1 / 23 / 13 |
| 7/8 | 3 / 2 / 24 / 15 | 30 / 17 / 0 / 2 | 3 / 1 / 24 / 17 |
| 1 | 3 / 2 / 25 / 19 | 26 / 14 / 4 / 2 | 3 / 1 / 25 / 20 |

The first stricter single-rule threshold that loses an existing kit or tuning hit is:

- Best passage at 4/7 loses `bu01`, `bu02`, `bu04`, `hc03`, `md04`.
- Across passages at 6/7 loses `kc014`.
- Passage by passage at 2/5 loses `hc01`.

## Verification and reproduction

**Python execution and correctness.** The mirror suite passed 67 tests. The saved database and trap artifacts agree with the pinned SHA, policy and four archive names. The positive replay verifies each of the 80 original successful file-and-phrase matches individually. All 38 trap lists were reconstructed and each reused grade was checked against the full evidence identity before any filtering. The isolated fixture uses its original 13 queries, fixture documents and literal required phrases.

For the fixture-preserving combination, compute `n` from `subject_of(question)[0]`, and for each originally returned body compute the set of its matching subject prefixes. Return empty if twice the largest set size is below `n` or three times the union size is below `2*n`. For the surviving shortlist, retain rows whose set size times eight is at least `3*n`, preserving their order. Compute both query gates from the original shortlist before any passage removal.

**App compilation, launch and generated answers.** Untested in Lane B. The measured floors were selected on the listed evals and checked for fixture preservation. Risk 3 describes the opportunity to misuse adjacent evidence.
