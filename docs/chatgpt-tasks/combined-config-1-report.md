# Combining candidate reservation, subject coverage and heading indexing

**Use two-rarest reservation plus the subject floor.** It preserves every stock hit, recovers three more, and leaves risk-3 passages in 10 rather than 21 traps. Kit-3 improves from 25/44 to 27/44 and tuning from 55/59 to 56/59. Every setting preserves the isolated 13/13 fixture.

## Scope and tested settings

**PC retrieval tested.** All eight profiles use a 20,000 candidate cap, the same four lean-kit ZIMs, at most five final passages and the 15-name historic asset at integration `5920563`. Stock reads Lane A's 253-document, 93,848-chunk export, SHA-256 `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`. The heading profiles read the previously validated projection, SHA-256 `2945a7a27cfc7d9e7afe5759ab8724f3fc81d5c2ab5f2354f345043ece80199b`. Both database files are read-only during the replay.

- **Reservation** activates only when the current index has more than 20,000 matches to the ordinary OR query. It reserves up to 2,000 rows for the two least frequent nonzero query prefixes, deduplicates and fills in original OR-cursor order. It scores all retained rows with the original query's matchinfo. Each index determines its own qualifying query and prefix counts.
- **Subject floor** applies the previously fixture-preserving rule to the final shortlist. It requires at least half of subject terms in one original body and at least two-thirds across the original shortlist. It then keeps individual original bodies covering at least three-eighths. It preserves order and never refills the list.
- **Heading indexing** adds the exact heading to the FTS body when present. It keeps all IDs and the original passage bodies, including for the strict scorer and subject floor.

The control is from the immediately preceding same-policy replay. The three unfiltered variants use that same 15-name policy and the same normal library/ZIM selection. The earlier separate experiments used a 14-name asset. Evidence grades can carry forward when the question, source, heading, article path, chunk ordinal and complete body all match.

The scored inputs are all 44 answerable kit-3 and 59 answerable tuning rows. A hit requires the approved file and normalized phrase in the same returned body. Trap exposure uses the same eight kit, eight tuning and 22 questions-v2 cases as the prior audit. For the zero-loss decision, losing any stock hit disqualifies the setting even when it gains another.

| Eval input | SHA-256 |
| --- | --- |
| `kit-questions.json` | `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` |
| `kit-coverage-v1.json` tuning | `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` |
| `questions-v2.json` | `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635` |

## Eight configurations

| Configuration | Kit-3 | Tuning | Gains vs stock | Regressions vs stock | Traps with passages | Total trap passages | Risk-3 traps | Risk-3 passages | Isolated fixture |
| --- | ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Stock | 25/44 | 55/59 | — | — | 38 | 174 | 21 | 31 | 13/13 |
| Stock + subject floor | 25/44 | 55/59 | — | — | 21 | 84 | 11 | 16 | 13/13 |
| Reservation | 27/44 | 56/59 | `kc242`, `fo04`, `ln04` | — | 38 | 174 | 21 | 31 | 13/13 |
| Reservation + subject floor | 27/44 | 56/59 | `kc242`, `fo04`, `ln04` | — | 21 | 83 | 10 | 15 | 13/13 |
| Headings | 26/44 | 55/59 | `ft02`, `ft04`, `wx04` | `hc01`, `wx02` | 38 | 174 | 20 | 28 | 13/13 |
| Headings + subject floor | 24/44 | 55/59 | `ft02` | `hc01`, `wx02` | 21 | 83 | 11 | 16 | 13/13 |
| Reservation + headings | 28/44 | 56/59 | `kc242`, `fo04`, `ft02`, `ft04`, `ln04`, `wx04` | `hc01`, `wx02` | 38 | 174 | 20 | 28 | 13/13 |
| Reservation + headings + subject floor | 26/44 | 56/59 | `kc242`, `fo04`, `ft02`, `ln04` | `hc01`, `wx02` | 21 | 82 | 10 | 15 | 13/13 |

## Reservation eligibility

| Input | Stock-index activation | Stock queries keeping late rows | Heading-index activation | Heading queries keeping late rows |
| --- | ---: | ---: | ---: | ---: |
| answerable | 12 | 12 | 13 | 13 |
| traps | 4 | 4 | 4 | 4 |

## Decision and checks

Reservation plus the floor is the best measured zero-loss setting. It preserves the 80 stock hit IDs and adds kit-3 `fo04` and `ln04` plus tuning `kc242`. It leaves passages for 21 of 38 traps and cuts risk-3 passages from 31 to 15. With the floor already on, adding reservation removes the remaining risk-3 exposure for `w11`. The five selected `o05` passages still include the same two risk-3 passages.

All four settings with heading indexing lose stock hits `hc01` and `wx02`, including the three-way combination. The floor also removes `ft04` and `wx04` from the gains obtained by heading indexing. The proposed policy uses the same floor values as the earlier fixture-preserving experiment.

All 188 distinct case-passage identities across the raw trap variants match prior review grades exactly. The stock and reservation trap lists reproduce their respective previous ordered evidence for all 38 cases. The floor keeps an ordered subset of each original list. Body-only grading is the same for all eight settings.

**Python execution and correctness tested.** The mirror passed 67 tests. The floor passed seven focused tests, and the two reservation tests passed. The isolated fixture was rerun with plain and heading-indexed FTS, with and without the floor. Reservation is inactive in this small fixture. A targeted saturated-query check on both full indexes confirmed a 20,000-row reservation window, original order and byte-identical matchinfo on shared rows within that index.

To reproduce the profiles, wrap the active read-only database in `AlternativeCandidates(db, "rare", key_terms(question))` from `cap_reservation.py` when its raw OR query exceeds 20,000 matches. Two active terms each get at most 1,000 initial postings, with original term order breaking frequency ties. Use `Retriever(..., candidate_cap=20000)` with the same titles, text candidates, and historic policy. Score only returned original bodies. The floor run filters those bodies in place without another retrieval pass.

**App compilation, launch and generated answers.** Untested in Lane B.
