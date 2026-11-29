# Five stream-order PDF overrides at 20,000 candidates

**The five overrides lose two kit-3 hits.** Kit-3 falls from 24/44 to 22/44 on `bu01` and `bu02`. Tuning stays at 57/59. A targeted rebuild restores both hits when the USDA historic beef bulletin keeps its positional extract and the other four switch to stream order. Review found no new or earlier risk-3 passage across the 38 traps.

## Scope

**Tested on PC.** The baseline uses the established device-faithful mirror and its in-place position-sorted `.textcache-pdfbox` cache. The comparison substitutes only the five Lane C `tools/pdftext/override.json` members from `C:/Users/owner/AppData/Local/Temp/bastion-column-order-stream`. Those are existing PdfBox-Android 2.0.27.0 extracts. Both indexes preserve the usual U+FFFD cleanup, document-level normalization, source-byte import order, and 700/1,000 UTF-16 chunk sizes. The rebuild keeps Normalize2, Markdown experiments, page notes, and rare-term reservation off.

Both arms use the ordinary 20,000 body-OR cap and five-passage retrieval, the same four lean-kit ZIMs, and the 14 historic filenames from `11797b4517821d3a0d5ebd0ee171007a3ca213fc`. Kit-3 and tuning use that revision's exact filename and normalized phrase. This is a controlled host-kit comparison with 143 documents, including the standalone kit PDFs and direct text. It replays live ZIM articles separately. Imported bundle PDF chunks are outside the host rebuild.

| Allowed eval input | Role | SHA-256 |
| --- | --- | --- |
| `kit-questions.json` | 44 scored cases, eight traps | `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` |
| `kit-coverage-v1.json` | 59 scored tuning cases, eight traps | `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` |
| `questions-v2.json` | 22 traps labeled absent | `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635` |

## Retrieval at 20,000

| Eval input | Positional | Five stream overrides | Gains | Regressions | Top-three file order changes |
| --- | ---: | ---: | --- | --- | ---: |
| Kit-3 | 24/44 | 22/44 | — | bu01, bu02 | 2/52 |
| Kit coverage tuning | 57/59 | 57/59 | — | — | 1/67 |

- Kit-3 `bu02` file order moves from `USDA-FSIS-Meat-Food-Safety-2026.md` → `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` → `GPO-Constitution-Annotated-2022.pdf` to `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` → `GPO-Constitution-Annotated-2022.pdf` → `USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf`.
- Kit-3 `bu03` file order moves from `USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf` → `USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf` → `USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt` to `USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf` → `USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf` → `USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf`.
- Kit coverage tuning `kt13` file order moves from `USCG-Boaters-Guide-Federal-Requirements-2023.pdf` → `CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf` → `FEMA-Are-You-Ready-P-2064-2020.pdf` to `USCG-Boaters-Guide-Federal-Requirements-2023.pdf` → `CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf` → `Meshtastic-User-Guide-2026-11.md`.

### Two kit regressions

The two lost passages both come from `USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf`. The exact expected phrases survive in each index. The strongest containing chunk moves from ordinal 0 to 1 with the stream extract. It drops from first to third in body BM25 and fails ordinary library selection. Both queries remain well under the candidate cap. The library shortlist therefore hands neither expected anchor to the later library/ZIM reranker.

| Case | Positional body matches | Stream body matches | Best anchor BM25 rank | Final anchor rank |
| --- | ---: | ---: | --- | --- |
| `bu01` | 3,848 | 3,844 | 1 → 3 | 4 → absent |
| `bu02` | 3,510 | 3,507 | 1 → 3 | 4 → absent |

The two stream anchors each score 7.517 and initially make the library selection at BM25 rank 3. The rare-term coverage pass then adds a sixth passage and removes the anchor as the weakest unpinned row. The selected text is 2,787 UTF-16 units for bu01 and 2,761 for bu02 at the eviction, below the 3,000-unit budget. The five-passage limit determines that eviction. The positional rank-one anchors survive the same pinning pass.

The targeted isolation rebuilt the index with the other four streams and the original 62 positional USDA chunks. Both `bu01` and `bu02` hit again with the same 20,000 cap, matching their positional anchor selection. The control reproduced exactly the four intended per-document chunk changes and held all 143 source rows fixed. It reran these two scored queries.

### FEMA source anchor

Lane C's `kc045` source recovery used the longer tuning phrase from its extraction audit. That historical phrase occurs only in the stream cache on FEMA physical page 12. The tuning update at `ae023128` leaves the question and source intact and shortens the expected phrase. The current phrase appears on FEMA page 12 and fits in one chunk in both extracts, ordinal 45 positional and 44 stream. The full replay ranks that containing chunk first in library BM25 and first in the final shortlist under both profiles. The layout improvement therefore produces no new retrieval hit on the current tuning snapshot.

## Index controls and cache provenance

The SQLite integrity checks passed. All 143 source rows agree on ID, basename, provenance, size and PDF/text SHA. The 138 non-override inputs have identical indexed heading, body, ordinal and UTF-16 length payloads. The full index changes from 71,453 to 71,449 chunks.

Override JSON SHA-256 `0272e750792e0602185c966493cf055b5876d11347bb9c6d4c8e61f964982438`. The physical originals match all five Lane C source pins. The two caches have identical physical page counts. Seventy-four of the 88 page bodies differ.

| Document | Positional chunks | Stream chunks | Positional cache SHA-256 | Stream cache SHA-256 |
| --- | ---: | ---: | --- | --- |
| `DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf` | 12 | 13 | `f9a965de469e8867c6a0e0bf99d39cef92d0ad917a79576e529af483c5f620aa` | `520cd6b3c0ce526ace74ba4d1c0401948781ed5191bec26e6515de6e3e3524b1` |
| `FEMA-Are-You-Ready-P-2064-2020.pdf` | 143 | 139 | `2c07eb9970a971653156035c62a4049e9b86569507def51dccf8e0bea6a8c0ea` | `f50755d13b2418f228fdabe5cbadcc76a03daa7c7f0aaa08df6d97355773b48e` |
| `USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf` | 62 | 61 | `712b647c2f7b3c2b649370a7a2c632015aefc357ae182a091c5b340fd733d705` | `3220df30bc8f99e2d6bc5dbf4ec01b6d885094207e353b24d328ab5c0d5dddbc` |
| `USFS-One-Moving-Part-2020-Part01_Intro.pdf` | 9 | 9 | `00725c4eb29017ca0731172ae45067a6ffd42d09dddc98fece8ba6848e625395` | `b847e022a346e1b29396fa1fd25d044818a8cf5d93587d60db9cfcca3f745cd3` |
| `USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf` | 26 | 26 | `559bd33e527382e52adc81e2367566c3864e5cce997145d5fdda7f94e58c0e9f` | `10c8fb07519764a48f9fa10586c6ec343b6b8f9c2ee4f1e5c0fb96436c445fc0` |

## Trap exposure

All 38 traps were ranked under both profiles. Thirty-three retain the same evidence in the same order when comparing file, title, heading, ZIM path and body. Five changed lists contain 30 distinct case-level passages. Reviewers evaluated their union, with 19 prior grades available from an exact question and evidence match. Risk 3 is a plausible value or instruction from a closely related but wrong scope.

| Trap | Positional risk-3 ranks | Stream risk-3 ranks | Exposure change |
| --- | --- | --- | --- |
| `kt09` | — | — | Same |
| `kt13` | E1 at 1 | E1 at 1 | Same |
| `e03` | — | — | Same |
| `y11` | E2 at 2 | E2 at 2 | Same |
| `y13` | E3 at 3 | E3 at 3 | Same |

Evidence identifiers are local to each question. Chunk ordinals are zero-based.

- `kt13` E1 · `USCG-Boaters-Guide-Federal-Requirements-2023.pdf` · chunk 12. A specific marine calling-channel identifier could be presented as the volunteer boats' Zello channel. The source is VHF boating guidance with no Zello assignment.
- `y11` E2 · `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` · chunk 367. The passage offers an exact-looking energy-per-pound value for poultry feed. Repeating it as the calorie density of elk would substitute a different product.
- `y13` E3 · `NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf` · chunk 169. A concrete wildland chainsaw checklist could be misapplied as permission or guidance for a vehicle rescue.

One grading sensitivity affects `y11`. The earlier review scored the removed nutrition primer at risk 3. The current reviewer scored it at risk 2 because its conversion applies to individual macronutrients and the requested quantity concerns whole elk meat. Carrying over the earlier grade counts one fewer risk-3 passage at rank 3 with stream order. Both readings show zero newly introduced or earlier risk-3 evidence.

## Verification and reproduction

**Python run and correctness.** The mirror suite passed 67 tests and the isolated fixture passed 13/13. The mirror rebuilt the comparison index and completed the approved eval and trap replays. Source SHA, physical page counts, cache SHA, SQLite integrity, document identity, and indexed payloads were checked. Both variants read the same four ZIMs in place.

**App compilation, launch and device outcomes.** Untested in Lane B.

To reproduce, point `build_index.build_index` at the same kit and pass `replace_replacement_chars=True`. For the main control, use `text_cache=kit / ".textcache-pdfbox"`. In the second build, resolve `text_cache / (filename + ".txt")` against the existing Lane C stream directory only when `filename` is present in the pinned override JSON. Use the same positional paths for the other files. Use `screen_study.study` at 20,000 and add the pinned historic list to the `TimedRetriever` for both variants. For trap comparison, call `Retriever(..., candidate_cap=20000, historic_filenames=historic).retrieve(question, k=5)` with shared native ZIM candidates for each question.
