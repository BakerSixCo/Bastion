# Known source conflicts in the top five passages

**Zero of the 275 questions returned both sides of a listed conflict.** Twenty-five shortlists included a source pair. Five included a source pair tagged CONFLICT, and the affected chunks contained neither listed statement. The separate medical control `m34` reproduced only one of Lane A's three captured citations.

## Scope and test

**PC retrieval tested.** Lane B replayed the 156 questions-v2, 52 kit-3 and 67 kit-coverage tuning cases at the ordinary 20,000 library candidate cap, with up to five returned passages per question. The run used the 253-document, 93,848-chunk exported device SQLite database in read-only immutable mode, digest `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`, and the four lean-kit ZIM archives in place. The 15-name historic policy came from integration `5920563`, asset digest `8d74366c6d6368675db0e6ba4358271e0215d12a64c300ce3529d822e7feca11`. This replays an older device snapshot with that explicit policy.

The candidate registry is the NPU job's `C:/Users/ccie5/StudioProjects/Bastion/tools/npu/out/conflicts.jsonl`, SHA-256 `222bff17d6a29c828c92f4b259c3dd0583791a0043b20895cfe773fbf2cd79d6`. It contains 855 proposed numeric pairs and 781 distinct side records, including 41 candidates tagged CONFLICT, 546 UNSURE and 268 DIFFERENT. The tags guide review. Two passages must show the specific competing claims and concern the same fact under comparable conditions relevant to the question before counting a confirmed conflict.

The registry names 61 distinct local source files. Fifty-seven match uniquely by filename and original SHA-256 in the export. The four absent originals are the Army tactical-radio and map-reading manuals, CISA AUXFOG and CISA NIFOG. The registry has 791 pairs with both named sources exported, 42 with one and 22 with neither. Of the 41 rows labeled CONFLICT, the corresponding counts are 29, two and ten. The FAS bundle copy of the HHS ship manual is an additional passage-level source candidate because the earlier bundle audit verified all 410 physical pages in sequence. Distinct text at the selected chunk still needs its own match. For other files and live ZIMs, a sufficiently long exact sentence can also identify replicated content under an alternate filename.

| Eval input | SHA-256 |
| --- | --- |
| `questions-v2.json` | `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635` |
| `kit-questions.json` | `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` |
| `kit-coverage-v1.json` tuning | `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` |

## Medical control `m34`

The Lane A checked-answer review captured two different local-care passages and an emergency warning. These statements fall outside the supplied numeric registry. The saved Lane A excerpt records cited ranks 1, 2, and 4. The mirror returned four passages and matched the cited bodies as follows.

| Captured rank | Passage | Mirror |
| ---: | --- | --- |
| 1 | WikiMed `Bee_sting`, Treatment, chunk 10. Local-care claim. | Same body and source at rank 3 |
| 2 | WikiMed `Bee_sting`, Treatment, chunk 12. Separate emergency warning. | Absent |
| 4 | `irp.fas.org/doddir/milmed/soldiers.pdf`, doc 89, FTS row 50,078, chunk 314. Different local-care claim. | Absent |

The two first-ranked mirror passages are other chunks from `Bee_sting`, ordinals 11 and 9. Rank 4 is `Schmidt_sting_pain_index`, ordinal 25. This exact-body comparison covers the saved citations. The device's uncited ranks were unavailable.

## Results

| Corpus | Questions | Passages returned | Question–pair source co-occurrences | Co-occurrences tagged CONFLICT | Exactly one side located | Both sides located |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Questions v2 | 156 | 637 | 73 | 7 | 2 | 0 |
| Kit-3 | 52 | 226 | 47 | 2 | 14 | 0 |
| Tuning | 67 | 213 | 113 | 2 | 82 | 0 |

The replay returned 1,076 passages, of which 1,024 were distinct by file, article path, ordinal and body. There were 231 source co-occurrences by exact filename and two additional co-occurrences after allowing the HHS page-equivalent bundle copy. The 233 occurrences span 25 questions and 162 registry rows. One exact side was located in 98 question–pair comparisons spanning ten questions. Those comparisons all have an UNSURE or DIFFERENT registry tag. No comparison had a locator on each side, even with near and split signals included.

### Source-only co-occurrences tagged CONFLICT

These are the five questions whose shortlist included files on both sides of a registry CONFLICT row. Each locator below is a selected passage rank followed by its zero-based chunk ordinal. The listed registry statements were absent from those passages.

| Question | 1-based JSONL rows | Side A source, selected rank/chunk | Side B source, selected rank/chunk |
| --- | --- | --- | --- |
| Questions v2 `m06` | 475, 476, 483 | `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf` · 2/428 | `Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf` · 1/186, 3/187 |
| Tuning `kc051` | 43, 62 | `FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf` · 3/288, 5/166 | `FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf` · 1/81, 2/132, 4/82 |
| Kit-3 `md03` | 43, 62 | `FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf` · 3/64 | `FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf` · 4/649 |
| Questions v2 `h02` | 762, 763 | `Idaho-Big-Game-Seasons-Rules-2026.pdf` · 2/37, 4/629 | `Idaho-Moose-Sheep-Goat-2025-2026.pdf` · 3/198 |
| Questions v2 `h05` | 762, 763 | `Idaho-Big-Game-Seasons-Rules-2026.pdf` · 1/255, 2/160, 3/0 | `Idaho-Moose-Sheep-Goat-2025-2026.pdf` · 5/160 |

The independent literal chunk audit also finds zero paired witnesses in the selected lists. Before ranking, 1,398 of the 1,624 sides with their direct file present have an exact single-chunk witness in the export. Allowing the HHS alternate, 589 registry pairs have both exact single-chunk witnesses somewhere in the library, including 23 of the 41 registry CONFLICT rows.

## Matching and verification

The scan locates complete sentences after Unicode NFKC, case folding, dash and whitespace normalization, and conservative letter-wrap repair. A source-matched near signal requires at least 0.88 ordered-token similarity with preserved numeric and qualifier signatures. A split signal requires at least 55% ordered overlap touching a passage boundary. Both signals require manual review before any conflict can be counted. An unlisted filename is checked for a complete normalized sentence only when that sentence has at least eight words and 50 characters. This alternate-source pass found no witnesses. Twenty-eight registry side records have a value that starts inside a comma-grouped number. Exact text can locate these records, while their captured numeric values require a source check.

**Python execution and correctness tested.** The mirror passed 67 tests. The scratch matcher passed eight tests and located all 1,710 registry side texts against their own sentences. The independent locator audit verified each source cache page or section and joined known export chunk row IDs back to the actual returned passages.

**App compilation, launch, and generated answers.** Untested in Lane B. This replay measures the supplied registry on the specified retrieval snapshot. It covers full sentences, bounded in-source variants and long exact copies. Broader paraphrases, nonnumeric disputes outside the registry, and any differences in current device inventory remain outside those results.
