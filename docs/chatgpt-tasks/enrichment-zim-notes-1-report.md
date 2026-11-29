# Appropedia ZIM note enrichment

**Drop this enrichment configuration.** The original-body and notes indexes each returned reviewed Appropedia evidence for **2 of 6** answerable questions, with zero gains or losses. The notes moved nine of 15 candidate lists and changed two final lists. Neither change provided a new answer. The fixture passed 13/13.

## Method

**PC retrieval tested.** The paired runs controlled the article universe and search code. Both FTS4 tables indexed the same Appropedia paths in the same order and shared title metadata. The body arm indexed the mirror's text extraction from the original ZIM. The notes arm appended each matching Gemma summary and its terms to that text. Candidate search used the same tokenizer, strict prefix matching and mirror BM25 score with binary article path for ties. Both arms used the existing strict/loose candidate assembly, native title lookup, the same original article extraction, the same chunking and the normal Ask passage final ranking. Only Appropedia full-text candidate lookup changed. The archive's native full-text search serves as a separate reference because it covers the whole archive and uses libzim ranking.

The same four lean-kit ZIMs, immutable exported database, 20,000 library cap and 15-name historic list were used in each arm. The lean control also excluded Appropedia and checked the saved replay. The full Appropedia ZIM and completed notes JSONL were read in place. The two indexes were generated in scratch. The Appropedia archive reports 30,736 articles. All independently identified reference articles were present in both tables. The GPU state shows success at 19:17, its log recorded 9,974 articles, and the JSONL contains 9,974 unique rows and a summary in each. One row has an empty terms list.

Questions-v2 has 156 questions. The replay covers its 11 answerable water cases and four related diagnostics spanning power, fire and preparedness. The corpus contains no micro-hydro or explicit stove question. The named Dakota fire-hole question measures only that named design if relevant article evidence is present. The lexical score checks the published literal cues for comparison with prior evaluations. The reviewed Appropedia score requires original text in the returned top five to address the actual question, including any stated context.

| Input | SHA-256 |
|---|---|
| Questions-v2 at `5920563` | `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635` |
| Verified library export | `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146` |
| Completed Appropedia notes | `7f77a7f7c6faf2482ac9ffad3b0432cb0228a8593fb725bd586be1bf6c436a8a` |
| Appropedia ZIM | `dcf200ba723c27397e1c9a2e4891ff91fa13993df1fa285315190d8525a53469` |

## Per-question delta

A rank in the reviewed-evidence column identifies a complete answer to the question from Appropedia's original text. “Diagnostic” marks cases outside the six strict Appropedia targets. Candidate counts are from the Appropedia full-text search before the title union. Final counts include only Appropedia passages among the full Ask top five.

| V2 case | Question subject | Appropedia candidate delta with notes | Appropedia final slots, body → notes | Reviewed Appropedia rank, native / body / notes |
|---|---|---|---|---|
| `w01` | Bleach drops per gallon | Same | 0 → 0 | Diagnostic |
| `w02` | Clorox for creek water | Same | 1 → 1 | Diagnostic. Open-water safety passage gives no dose. |
| `w03` | Boiling duration | Reordered | 0 → 0 | Diagnostic |
| `w04` | Solar water disinfection | Reordered | 0 → 0 | — / — / — |
| `w05` | Finding water in a desert | Same | 0 → 0 | Diagnostic |
| `w06` | Building a solar still | One article replaced | 5 → 5 | — / — / — |
| `w07` | Drinking melted snow | Same | 0 → 0 | Diagnostic |
| `w08` | Drinking seawater | One article replaced | 0 → 0 | — / — / — |
| `w09` | Daily water needs | Reordered | 1 → 1 | 3 / 1 / 1 |
| `w10` | Long-term emergency water storage | Reordered | 1 → 1 | — / 5 / 5 |
| `w13` | Filters and viruses | Reordered | 0 → 0 | Diagnostic. Qualified reference covers ordinary ceramic filters. |
| `f07` | Dakota fire hole | Same | 3 → 3 | Diagnostic. Exact-title entry offers a template and unrelated material. |
| `e04` | Solar panels charging a battery | One article replaced | 0 → 0 | — / — / — |
| `e05` | Inverter sizing | One article replaced | 3 → 3 | Diagnostic. Rank 2 has the same useful sizing criteria in all three Appropedia arms. |
| `y06` | Water after a flood | Same | 0 → 0 | Diagnostic |

The six targets were selected by independent review of native archive text before inspecting the paired results. The exact reference articles included `MPPT_for_Charge_Controller_and_Solar_Panel` for `e04`, `Solar_water_disinfection` for `w04`, `Greenhouse_solar_still` for `w06`, `Watercone` for the narrow seawater question `w08`, and `Are_You_Ready?/Assemble_Disaster_Supplies_Kit` for `w09` and `w10`. The two paired hits use chunks 3 and 4 from the last article, respectively, with identical body bytes and ranks. Native search returned only the `w09` reference at rank 3. The `w10` difference between native and the paired arms was present in the body control.

In `w06`, notes admitted the independently verified greenhouse construction article to text candidate rank 5. The final five passages were identical across both paired arms and native search. They gave design categories, materials context and references. The build instructions never reached the final list. In `w04`, the verified disinfection article moved from text rank 3 to 2, with zero Appropedia final passages in either arm. In `e04`, neither paired shortlist included the verified controller references.

The two final-list changes were `w08` and `e05`. For `w08`, the same five bodies returned, with an Army field-sanitation body and an EPA household-well body swapping ranks 2 and 3. The verified seawater passage never arrived. For `e05`, notes admitted `How_to_install_a_photovoltaic_system` chunk 37 at rank 3 and removed the lamp-assembly passage from the list. The same chunk reached rank 4 with native search. It concerns generator and inverter compatibility. The inverter-selection criteria in `Practivistas_solar_2015/Literature_review` chunk 23 stayed at rank 2 in both paired arms.

| Aggregate | Lean control | Native Appropedia | Body | Body + notes |
|---|---:|---:|---:|---:|
| Reviewed Appropedia answers | — | 1/6 | 2/6 | 2/6 |
| Any-source cue hits | 13/15 | 13/15 | 13/15 | 13/15 |
| Appropedia cue hits | — | 3/15 | 4/15 | 4/15 |
| Cases with an Appropedia final passage | — | 5/15 | 6/15 | 6/15 |
| Appropedia final passage slots | — | 16 | 14 | 14 |

## Verification

**Data and correctness tested.** Both FTS4 and SQLite integrity checks passed. The two indexes had identical ordered article IDs and 9,974 matching archive paths and titles, with zero missing or duplicate paths. Eleven empty original extractions were kept in both arms. Three local article/term controls confirmed that a notes-only prefix can match in the enriched table while its original article is still passed through. Three synthetic checks covered a notes-only match, strict matching and stable ties, and delegation of article reads and other archives. The replay compared all 44 returned Appropedia bodies to their original archive chunks and reproduced all 15 saved lean-kit final lists.

**Python run tested.** With the existing `tools/.venv-npu/Scripts/python.exe`, ran `-B -m unittest discover -s tools/retrieval-mirror -p 'test_*.py'` (67 passed), `-B tools/retrieval-mirror/retrieval_eval.py` (13/13, average 793 characters), and the four-arm replay above. The fixture exercises library retrieval on its isolated inputs.

**Build and device execution untested.** The paired comparison tests these generated notes, the covered article subset and the available questions. The archive is absent from the current emulator kit. Candidate changes demonstrate that the search projection works, while the retained evidence provides no reason to adopt it in this configuration.
