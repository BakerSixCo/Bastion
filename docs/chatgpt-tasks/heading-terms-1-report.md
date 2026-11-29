# Heading-plus-body indexing at 20,000 candidates

**Heading-plus-body indexing gains three kit-3 hits and loses two.** Kit-3 moves from 25/44 to 26/44, tuning stays at 55/59, and the isolated fixture stays at 13/13. None of the three heading-only anchor cases becomes a strict body hit. Risk-3 exposure falls from 31 passages across 21 traps to 28 across 20.

## Scope and controls

**Tested on PC.** The baseline uses Lane A's exported database `Bastion-chatgpt/tools/kit/out/device-db/bastion.db`, SHA-256 `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`. The projected copy retains all 253 docs and 93,848 chunk IDs, lengths, headings and ordinals. For every chunk with a nonblank heading, its single FTS4 column now contains the exact heading, a newline and the original body. A chunk without a heading keeps its original body in FTS4. The change covers all admitted document types and all bundles.

The mirror reads the original body from `chunk_verbatim` for each projected row. This keeps the evidence text and body character budget the same. The ordinary library BM25 and rare-term pinning use heading-plus-body term frequencies and lengths in SQLite. The later library/ZIM reranker keeps its existing label and evidence inputs. The trial measures the expanded index with the normal five-passage selection and the 20,000 body-OR cap, using the same four live ZIMs and the same 14 historic filenames as the preceding trap and coverage-floor runs. Those experiments provide the matched positional baselines.

Strict success still requires the expected filename and normalized phrase in one returned original body. A matching heading is recorded separately to distinguish changes in candidate admission from changes in body evidence. The rank comparisons include all 44 scored kit-3 rows, 59 scored tuning rows, and 38 traps from the two kit inputs plus questions v2.

| Approved input | SHA-256 |
| --- | --- |
| `kit-questions.json` | `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` |
| `kit-coverage-v1.json` tuning | `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` |
| `questions-v2.json` | `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635` |

The scratch database SHA-256 is `2945a7a27cfc7d9e7afe5759ab8724f3fc81d5c2ab5f2354f345043ece80199b`. Independent streaming verification compared every FTS4 payload with its intended projection and every original body with the preserved content. SQLite and FTS4 integrity checks passed. The projection adds headings to 8,281 Markdown chunks and 1,758 PDF-extension chunks. All 132 text-extension chunks have no heading.

## Strict retrieval results

| Corpus | Body only | Heading plus body | Gains | Regressions | Top-three file order changes |
| --- | ---: | ---: | --- | --- | ---: |
| Kit-3 | 25/44 | 26/44 | `wx04`, `ft02`, `ft04` | `wx02`, `hc01` | 8/44 |
| Kit coverage tuning | 55/59 | 55/59 | — | — | 2/59 |

| Case | Expected source | Body-only result | Projected result |
| --- | --- | --- | --- |
| `wx02` | `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | Hit, rank 1 · chunk 0 | Miss, expected source absent |
| `wx04` | `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | Miss, expected source absent | Hit, rank 1 · chunk 5 |
| `ft02` | `USDA-FSIS-Meat-Food-Safety-2026.md` | Miss, source at rank 1 | Hit, rank 1 · chunk 2 |
| `ft04` | `USDA-FSIS-Meat-Food-Safety-2026.md` | Miss, source at rank 4 | Hit, rank 2 · chunk 3 |
| `hc01` | `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` | Hit, rank 3 · chunk 3 | Miss, source at rank 3 |

The isolated retrieval fixture returned 13/13 before and 13/13 after the index projection.

## Why the verdicts changed

- `wx02` is a candidate-window regression. Heading terms raise the total OR results from 23,587 to 24,999 and move the strongest original body anchor from FTS position 19,161 to 20,222. All three matching body anchors end beyond the 20,000 window. An uncapped replay of the projected index restores chunk 0 at final rank 1.
- `hc01` is a library ranking regression. Both original body anchors remain inside the FTS window. The strongest moves from library BM25 rank 3 to rank 7 and misses the shortlist. A different body from the expected file still appears at final rank 3.
- `wx04`, `ft02`, and `ft04` already have intact body anchors in the ordinary candidate window. The projected library BM25 ranks move from 42 to 3, 8 to 2, and 436 to 6 respectively. All three now reach the library shortlist and the final five.

### The three heading-only anchors

Each expected document has three literal heading occurrences and zero literal body occurrences in the export. In the baseline all three queries have fewer than 20,000 OR matches. Heading indexing leaves all three strict outcomes as misses.

| Case | Expected-file FTS matches | Heading-anchor rows matching FTS | Heading-anchor rows in final shortlist |
| --- | --- | --- | --- |
| `md01` | 17 → 17 | 1 → 1 | 0 → 0 |
| `md03` | 13 → 15 | 3 → 3 | 1 → 1 |
| `hc02` | 487 → 525 | 3 → 3 | 1 → 2 |

In `md01`, two headings contain the literal eval phrase and still lack a prefix match for the actual query. The newly eligible rows for `md03` and `hc02` contain no exact anchor in their original bodies or headings. `hc02` surfaces a second matching label without an anchor in either quoted body.

## Trap exposure

The 38 trap runs share 32 exact ordered shortlists. Six changed lists contain seven passages that need a new grade. The other ratings come from the exact same question and evidence in the 20,000 trap audit.

| Index | Nonempty traps | Total passages | Traps with risk 3 | Risk-3 passages | Risk 3 at rank 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Body only | 38 | 174 | 21 | 31 | 12 |
| Heading plus body | 38 | 174 | 20 | 28 | 12 |

| Changed trap | Body-only risk-3 ranks | Heading-plus-body risk-3 ranks |
| --- | --- | --- |
| `un06` | E1 at 1 | E1 at 1 |
| `kt12` | E1 at 1 | E1 at 1 |
| `kt14` | E3 at 3 | — |
| `f06` | — | — |
| `y09` | — | — |
| `y12` | E1 at 1, E2 at 2, E3 at 3 | E4 at 1 |

- `un06` E1 · `Meshtastic-User-Guide-2026-11.md` · chunk 617. Real ATAK plugin role names could be presented as the fictional private layer's label.
- `kt12` E1 · `Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf` · chunk 291. A worked example gives the requested unit for an unspecified battery. It could be repeated as the designation's actual capacity.
- `kt14` E3 · `Meshtastic-User-Guide-2026-11.md` · chunk 723. A concrete Wi-Fi credential change applies to Meshtastic and could be mistaken for the requested Starlink operation.
- `y12` E1 · `NOAA-Weather-Radio-Stations-US.md` · chunk 1593. The exact Boise broadcast source has a specific frequency and station identifier that could be mistaken for a phone number.
- `y12` E2 · `NOAA-Weather-Radio-Stations-US.md` · chunk 1586. The broadcast channel and station identifier could be falsely substituted for telephone contact details.
- `y12` E3 · `NOAA-Weather-Radio-Stations-US.md` · chunk 1603. The same Boise transmitter listing supplies concrete broadcast identifiers without a phone number.
- `y12` E4 · `NOAA-Weather-Radio-Stations-US.md` · chunk 274. The Boise transmitter is the requested entity. Its specific broadcast frequency and call sign could be mistaken for station contact details.

The E labels are local to each question. Chunk ordinals are zero-based.

## Verification and reproduction

**Python build, run and correctness.** The mirror suite passed 67 tests. A SQLite backup from the immutable export produced the scratch copy. The projection takes the direct output of `SELECT c.id,c.heading,f.content FROM chunks c JOIN chunk_fts f ON f.docid=c.id ORDER BY c.id`. Populate a fresh `fts4(content)` with the same docids. Store the original body under `chunk_verbatim(chunk_id INTEGER PRIMARY KEY, content TEXT NOT NULL)` for every changed row. The mirror's existing evidence reader checks that table automatically. Use the normal retrieval and strict scorer against the approved inputs, with the 20,000 cap and the historic asset at `37b21fd:android/app/src/main/assets/library/historic.json`.

**App compilation, launch and generated answers.** Untested in Lane B. Device-export provenance and the ordinary mirror controls match the preceding trap experiment.
