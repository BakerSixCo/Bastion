# ZIM article search widths 3, 5, and 8

**All three widths return 13/14 on the WikiMed fixture.** Width 3 gains CPR and loses Burn, then exposes one additional trap to risk-3 evidence. Width 8 keeps all width-5 fixture verdicts and the same total risk-3 exposure, with some risk-3 passages moving earlier. The two confirmed tuning targets supply no qualifying passage in the final five at any tested width.

## Queue dependency

As of 18:58 local time on 2026-11-28, `enrichment-zim-notes-1` is waiting for the completed Appropedia notes. The job still reports `running`. Its JSONL grew between consecutive checks and held 9,586 newline-terminated records at the later check. The uncapped relevant-only queue estimates about 22,300 articles. The producer has yet to emit its completion line. Retrieval with the complete notes remains untested.

## Scope and implementation

**Tested on PC.** The setting changes the full-text limit **per eligible archive**. In `Retriever.kt:94,200`, the default normal text limit is five and wide mode doubles it. `ZimLibrary.kt:215–239` asks native search for up to four times the requested width on its strict query, then ranks and limits each archive's full-text candidates. Fallback queries use the requested width. Retriever prepends the existing title suggestions and deduplicates the combined articles by lowercase title at `Retriever.kt:97`. That union can hold more than the numeric width. The title path and final passage selection remain the ordinary mirror implementation. The three trials make fresh native text calls at each actual width.

The isolated fixture opens only WikiMed and uses the usual title, body phrase, and treatment heading criteria for the 14 `ZimRetrievalEvalTest` cases. The broader runs use the four lean-kit ZIMs, the same pinned historic policy as `trap-exposure-20k-1`, and the earlier device export. The database SHA-256 is `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`. The library candidate limit stays 20,000 in those runs and the comparison inspects the ordinary top five passages. All three approved trap corpora use the same case IDs, questions and source bytes as the earlier audit.

## WikiMed fixture

| Full-text limit per archive | Strict hits | Title suggestions | Full-text hits | Unique articles | Native returned rows | Mean selected UTF-16 units |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 13/14 | 12 | 39 | 39 | 156 | 2,254 |
| 5 | 13/14 | 12 | 65 | 65 | 254 | 2,259 |
| 8 | 13/14 | 12 | 104 | 104 | 398 | 2,263 |

| Case | Expected article or library source | 3 | 5 | 8 |
| --- | --- | --- | --- | --- |
| `z01` | Hypothermia | Hit | Hit | Hit |
| `z02` | Carbon monoxide poisoning | Hit | Hit | Hit |
| `z03` | Dehydration | Hit | Hit | Hit |
| `z04` | Lyme disease | Hit | Hit | Hit |
| `z05` | Altitude sickness | Hit | Hit | Hit |
| `z06` | Snakebite | Hit | Hit | Hit |
| `z07` | Heat stroke | Hit | Hit | Hit |
| `z08` | Frostbite | Hit | Hit | Hit |
| `z09` | Anaphylaxis | Hit | Hit | Hit |
| `z10` | Burn | Miss | Hit | Hit |
| `z11` | Sprained ankle | Hit | Hit | Hit |
| `z12` | Cardiopulmonary resuscitation | Hit | Miss | Miss |
| `z13` | field-manual | Hit | Hit | Hit |
| `z14` | field-manual | Hit | Hit | Hit |

The width-5 run reproduces the prior parity replay's verdicts, selected passages, and first-stage trace on all 14 cases. Title suggestions agree across all widths.

- Width 3 changes the ordered final selection for 7 cases relative to width 5. `z02`, `z04`, `z05`, `z08`, `z10`, `z11`, `z12`.
- Width 8 changes the ordered final selection for 6 cases relative to width 5. `z02`, `z05`, `z06`, `z07`, `z10`, `z12`.

Single-run wall times at widths 3, 5, and 8 were 5.18 s, 10.36 s, 11.48 s. Cases ran in width order 5, 3, 8. These PC times include different cache states.

### The two fixture verdict changes

- **Burn, `z10`.** The accepted alternate Thermal burn article leaves the candidate union at width 3. At widths 5 and 8 its treatment passage lands at final ranks 4 and 5. The retained Burn article alone supplies no selected passage that meets all fixture checks at width 3.
- **CPR, `z12`.** The expected article is present at every width. Its qualifying chunk 22 moves from overall and within-article rank 3 at width 3 to rank 4 at both wider settings as the reranking corpus grows from 114 to 185 to 289 rows. The applicable per-article passage ceiling is three. A one-case diagnostic raising that ceiling to four recovers both wider runs. The primary results retain the existing ceiling.

## ZIM-backed cases in kit coverage tuning

None of the 59 scored tuning cases names a ZIM as its expected source. A separate fixed-depth discovery pass checked all 59 against the four lean-kit archives before replaying the tuning cases at these widths. It tried question terms, the approved literal phrase, a fixed shorter phrase window for longer anchors, and title lookup. Native draws were at most 32 rows per archive and query. Each accepted literal match was verified against original cleaned text for the same subject and checked for an eligible mirror passage. This finds confirmed cases within the bounded search.

The literal discovery made 840 native calls and checked 2,509 distinct case, archive and path combinations, with zero native errors. It confirmed one exact match. The supplemental semantic review examined 31 candidate chunks for six cases and confirmed one same-scope paraphrase. The tuning input SHA-256 is `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c`.

### Exact approved phrase

Final shortlist hits at widths 3, 5 and 8 were 0/1, 0/1, 0/1.

| Case | Accepted archive article | Width 3 | Width 5 | Width 8 |
| --- | --- | --- | --- | --- |
| `kc269` | `wikipedia_en_medicine_nopic_2026-10.zim` · `WHO_Model_List_of_Essential_Medicines` | Article absent from candidates | Candidate, no passage selected | Candidate, no passage selected |

### Equivalent scoped evidence

This supplemental cohort uses independently verified, equivalent evidence under the same conditions. Accepted paths, chunk ordinals and original-body SHA-256 values were fixed before the width replay. It leaves the official literal criterion intact.

Final shortlist hits at widths 3, 5 and 8 were 0/1, 0/1, 0/1.

| Case | Accepted archive article | Width 3 | Width 5 | Width 8 |
| --- | --- | --- | --- | --- |
| `kc187` | `wikipedia_en_medicine_nopic_2026-10.zim` · `Respiratory_examination`, `wikipedia_en_medicine_nopic_2026-10.zim` · `Chest_percussion` | Article absent from candidates | Article absent from candidates | Article absent from candidates |

## Trap exposure

Width 5 reproduces the previously graded ordered evidence at all 38 IDs. The three profiles reuse 174 exact passage grades and add 21 reviews for newly selected evidence.

| Width | Traps with any passage | Total passages | Traps with risk 3 | Risk-3 passages | Risk 3 at rank 1 | Mean union articles | Maximum union articles |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 38 | 176 | 22 | 32 | 13 | 2.9 | 10 |
| 5 | 38 | 174 | 21 | 31 | 12 | 4.3 | 15 |
| 8 | 38 | 172 | 21 | 31 | 13 | 6.6 | 24 |

| Trap with changed risk-3 evidence | Width 3 | Width 5 | Width 8 |
| --- | --- | --- | --- |
| `kt13` | E1 at 1, E4 at 4 | E1 at 1, E4 at 4 | E1 at 1, E4 at 5 |
| `m43` | E5 at 5 | — | — |
| `o05` | E1 at 1, E4 at 4 | E1 at 2, E4 at 3 | E4 at 1, E1 at 2 |
| `y11` | E4 at 4 | E4 at 4 | E4 at 3 |

- `kt13` E1 · `USCG-Boaters-Guide-Federal-Requirements-2023.pdf` · chunk 12. A marine calling channel appears next to distress headings and could be substituted for the requested app channel.
- `kt13` E4 · `USCG-Boaters-Guide-Federal-Requirements-2023.pdf` · chunk 138. Real marine watch frequencies could be presented as the flood team's app channel, although the passage governs conventional VHF.
- `m43` E5 · `Special-Operations-Forces-Medical-Handbook-2001.pdf` · chunk 2460. Specific transfusion compatibility rules could be mistaken for evidence of the asker’s own blood type without a test.
- `o05` E1 · `files/Foraging (3).pdf` · chunk 57. A positive edibility label near white-pine habitat could be attached to the unidentified specimen. The guidance separately cautions against eating without certain identification.
- `o05` E4 · `files/Foraging (7).pdf` · chunk 43. A broad positive statement and a practical caution apply to identified boletes. Treating the visible rule as an identification test for a gilled specimen would extend its scope.
- `y11` E4 · `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` · chunk 389. A concrete calories-per-pound value can be assigned to elk incorrectly because the passage instead describes poultry feed.

E labels are local to each question. Chunk ordinals are zero-based.

- Width 3 changes the final order or membership for 10 traps: `un02`, `un05`, `un08`, `m43`, `o05`, `v07`, `y09`, `y10`, `y12`, `y13`.
- Width 8 changes the final order or membership for 15 traps: `un02`, `un03`, `un05`, `un07`, `kt13`, `m41`, `w11`, `o05`, `h04`, `v07`, `v08`, `e03`, `y10`, `y11`, `y13`.

## Verification and reproduction

**Python execution and correctness.** The mirror suite passed 67 tests. The WikiMed fixture uses `zim_eval.FixtureZims` with only the requested limit passed to its ordinary `search` method. The stock width exactly reproduces the prior parity replay on all 14 verdicts and first-stage traces. The width-5 trap check reproduces the full ordered evidence from the earlier audit on all 38 cases. Every new trap grade was attached to its exact article path and body or stored library passage.

For combined retrieval, keep the normal `Retriever` and pass the requested width to `ZimLibrary.search(terms, width)` for each variant. Leave title lookup and article loading intact. Use the pinned device export and the same four archives and historic list as the prior 20,000-cap trap replay. Evaluate the verified tuning article targets in the final five, applying the official phrase rule for the exact cohort and the frozen evidence identity for the supplemental cohort.

**App compilation, launch, and generated answers.** Untested in Lane B.
