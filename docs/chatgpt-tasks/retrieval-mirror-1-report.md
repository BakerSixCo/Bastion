# Retrieval mirror validation

**The mirror passed the isolated retrieval fixture and missed the kit parity threshold.** The latest queue, at `2ffacc1`, has no further task assigned to Lane B.

## Implementation

Branch `chatgpt/retrieval-mirror-1` starts at `849a1e6`. The mirror reads the kit documents, PDF text cache, and four live ZIMs in place. All changes are under `tools/retrieval-mirror/` and in this report. The source and tests use the existing Python environment. Generated indexes and batch output are ignored when written under `tools/retrieval-mirror/out/`.

The Kotlin paths below are relative to `android/app/src/main/java/com/bastion/terminal/` at the branch base.

| Kotlin source | Python port |
| --- | --- |
| `ai/Grounding.kt:42,88,231–249` and `data/TextUtil.kt:10–11,44–63` | `ranking.py` reproduces key terms, quoted FTS prefix queries, and highlight markers. |
| `data/DocExtract.kt:133–149` and `data/LibraryStore.kt:142–151` | `build_index.py` ports path cleanup and PDF normalization, joining the cache’s form-feed-delimited pages before chunking. |
| `data/Retrieval.kt:18–127` | `build_index.py` ports chunk boundaries, heading paths, and UTF-16 lengths. |
| `data/LibraryStore.kt:69–123,126–140,437–483,565–571,659` | `build_index.py` and `retrieve.py` use the default FTS4 simple tokenizer, `matchinfo('pcnalx')`, the 5,000-row candidate limit, pack scope, and two-phase selection. |
| `data/Retrieval.kt:129–283` | `ranking.py` ports matchinfo decoding, BM25+1 with coordination, in-memory reranking, and budget and term-coverage selection. |
| `ai/Grounding.kt:91–224` and `ai/Retriever.kt:49–205` | `ranking.py` and `retrieve.py` port subject phrases, year filtering, follow-up context, title and section priors, and the joint library/ZIM ranking. |
| `ai/SourceTier.kt:14–56,61–108` | `ranking.py` ports provenance tiers, coverage gating, and shingle deduplication. |
| `kiwix/ZimLibrary.kt:215–382` and `kiwix/HtmlText.kt:19–122` | `zim_search.py` ports strict and loose search, exact and site-title lookup, redirect handling, and HTML cleanup. |

Python libzim 4.1.0 exposes ordered full-text hits without the match percentage that Android’s libkiwix binding reads at `ZimLibrary.kt:359`. The mirror uses the first hit’s native result position for the loose-search tie-break after vote count. Python’s title suggestions expose paths and the mirror resolves their titles from archive entries. Candidate order across bindings and their Xapian builds remains unverified.

## Reproduction and checks

Tested on Windows using Python 3.12.10, SQLite 3.49.1, and libzim 4.1.0. Run from the Session 2 repository root.

```powershell
$py = 'C:/Users/owner/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$kit = 'C:/Users/owner/StudioProjects/Bastion/tools/kit'
$deviceLog = 'C:/Users/owner/StudioProjects/Bastion-chatgpt/android/build/kit-3-measure/combined-logcat.txt'
$out = 'tools/retrieval-mirror/out'
New-Item -ItemType Directory -Path $out -Force | Out-Null
& $py -I -B -m unittest discover -s tools/retrieval-mirror -v
& $py -B tools/retrieval-mirror/retrieval_eval.py
& $py -B tools/retrieval-mirror/build_index.py --kit $kit --db "$out/kit.sqlite3"
& $py -B tools/retrieval-mirror/retrieve.py "$out/kit.sqlite3" --kit $kit --question 'What is FRS?' -k 3
& $py -B tools/retrieval-mirror/retrieve.py "$out/kit.sqlite3" --kit $kit --batch tools/model-eval/kit-questions.json --output "$out/kit.json"
& $py -B tools/retrieval-mirror/compare_device.py "$out/kit.json" $deviceLog
```

- **Python syntax and execution tested.** The test runner loaded the Python modules, and the index builder, single-question CLI, batch CLI, and comparator ran against the local inputs.
- **Correctness tested on PC.** All 19 unit tests passed. The 156 `questions-v2.json` golden term lists and MATCH strings were derived independently from the Kotlin rules. Four hand-calculated matchinfo vectors check scoring. Other cases check chunk boundaries, UTF-16 offsets, normalization, tier selection, ZIM HTML extraction, and the log comparator.
- **Isolated Android fixture tested on PC and compared with the saved emulator run.** `retrieval_eval.py` passed 13/13 using the Android fixture assets, import order, and phrase checks. All 13 passage counts, UTF-16 character counts, and ordered document titles matched the captured `RetrievalEval` lines. Both runs reported a mean of 793 characters.
- **App build and launch untested in Lane B.** The kit comparison uses Lane A’s existing emulator-5554 capture. No Gradle, emulator, or device commands ran in this worktree.

The prescribed cache build indexed 111 documents and 38,606 chunks from 84 cached PDFs and 27 direct text files. SQLite `PRAGMA quick_check` returned `ok` and FTS had one row per chunk. It omitted 33 PDFs with no cached extraction and rejected one cached PDF for insufficient text. The device-inventory control uses `--device-log $deviceLog` to select the paths logged as indexed. That yielded 98 documents and 30,592 chunks. Adding `--extract-missing` uses installed PDFium 5.15.2 for the missing files in memory and yielded 129 documents and 36,395 chunks. The control and PDFium run scored 24/44 and 23/44 source-and-phrase hits respectively. All three mirror runs returned passages on 8/8 unanswerable rows.

The inventory control preserves the app’s 5,000-row candidate cap. The primary PC index produced more than 5,000 FTS matches on 27 of 52 questions, and the receipt-restricted PC index did so on 19. In a PC library-only control, raising the SQL cap changed the selected top-three file set on 13 of the 52 questions. Document import history and row order can change which matches reach BM25. The saved device capture has no row-order snapshot. A later run can pass `--text-cache` to read the page-delimited PdfBox cache in place when Lane C produces it.

## Evidence still needed

The device log contains filenames and aggregate chunk counts. Exact extraction comparisons require the two selected texts on the same case, plus the full device candidate inventory and passage IDs to isolate ranking differences. Those artifacts were unavailable. The per-question table records the measured evidence and leaves unresolved causes explicit. The optional PDFium diagnostic is a second PC extraction, and its equal filename agreement leaves the parity blocker in place.

An older emulator export supplies one illustrative text pair for a file that differs on kit case `el03`. In `tools/model-eval/evalset-v2-retrieved.json`, case `h01`, passage 2 contains a blank line after the region heading. The PC index’s matching content, chunk 108 of `Idaho-Fishing-Seasons-Rules-2025-2027.pdf`, has one line break there.

Older emulator export

```text
MAGIC VALLEY REGION

30 Idaho Fishing Seasons & Rules 2025-2027
```

PC cache mirror

```text
MAGIC VALLEY REGION
30 Idaho Fishing Seasons & Rules 2025-2027
```

The older export uses a different query and model-facing text formatting. This pair illustrates the text difference and leaves the cause of the `el03` ranking change open.

## Kit filename parity

**Tested on PC against Lane A’s emulator-5554 capture.** The cache-based mirror matched the device’s top-three filename set on **4/52 (7.7%)** and the exact filename order on **2/52**. The ≥90% usability threshold was missed. The answerable source-and-phrase check was 24/44 on the mirror and 5/44 on the emulator. This comparison uses the first three distinct filenames from the default five selected passages. The eight unanswerable cases use the same filename comparison.

The primary run used the host cache selection. As a corpus control, excluding the files held from the physical transfer gave **4/52 (7.7%)** set agreement and 2/52 ordered agreement. That restriction is an inventory control. Several held filenames still appeared in the device’s search results, so physical transfer status cannot establish the content of its existing index. The optional uncached-PDF diagnostic gave **4/52 (7.7%)** set agreement and 2/52 ordered agreement.

Device evidence came from Lane A’s `android/build/kit-3-measure/combined-logcat.txt` (SHA-256 `a047b32549a58a0ec1e9269f4da4d967c07c70385d17d2e62d33235e687d1ff8`). The import snapshot showed 129 indexed, 2 rejected and 1 pending physical files. Of 98 indexed filenames shared with the PC index, **68 had different chunk counts**. For example, Navy NEETS Module 16 had 634 PC chunks versus 836 device chunks, Module 10 had 683 versus 873, and Module 21 had 528 versus 679. All shared Markdown rows had equal chunk counts. Chunk counts establish a source representation difference. The log carries no selected passage text or article IDs, so it cannot establish which passage or backend decision caused a particular ranking difference. Lane A’s existing `EvalSetExportTest` can supply model-facing passage pairs on this question set if run on the captured corpus.

**Corpus control.** 18 distinct document filenames found in the device top-threes had no document row in the primary PC index. Examples include `irp.fas.org/doddir/milmed/milderm.pdf` from FAS and `files/Hunting Trapping (10).pdf` from Post-disaster. Those are imported library PDFs and are scored by SQLite, even though their origin is a ZIM. A `.zim` filename in the table denotes a live ZIM article. The Android and Python bindings expose different full-text result diagnostics and loose-query tie-break inputs. Source-list output alone cannot distinguish those search differences from mixed-corpus reranking.

The evidence column marks each changed filename by its rank in the ordered device (`D`) or mirror (`M`) list. **C** means a confirmed corpus difference (23 cases). **E** means a shared document has different chunk counts, shown as PC vs device (42 cases). **Z** means different live-ZIM membership, with the underlying search difference unresolved (17 cases). **U** means the source moved in or out and the available artifacts do not isolate a cause (38 cases). **O** means the same filenames appeared in a different order (2 cases). Codes can overlap on a row. No difference is attributed to a Python logic defect without matching inputs and a reproducible divergence.

| Case | Device files, ranked | Mirror files, ranked | Evidence |
| --- | --- | --- | --- |
| rr01 | wikipedia_en_medicine_nopic_2026-10.zim<br>Idaho-Migratory-Game-Bird-2026-2027.pdf | FCC-Consumer-Guide-Personal-Radio-Services.md<br>FCC-Personal-Radio-Services-Channels-2026.md<br>Meshtastic-User-Guide-2026-11.md | Z D1<br>E D2 163 vs 173<br>U M1, M2, M3 |
| rr02 | wikipedia_en_medicine_nopic_2026-10.zim<br>Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | FCC-Consumer-Guide-Personal-Radio-Services.md<br>FCC-Personal-Radio-Services-Channels-2026.md<br>Meshtastic-User-Guide-2026-11.md | Z D1<br>E D2 540 vs 589<br>U M1, M2, M3 |
| rr03 | Army-TB-MED-577-Field-Water-Supplies-2010.pdf<br>Idaho-Big-Game-Seasons-Rules-2026.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | FCC-Personal-Radio-Services-Channels-2026.md<br>FCC-Consumer-Guide-Personal-Radio-Services.md<br>NCVEC-Technician-Question-Pool-2026-2030-Answers.md | E D1 646 vs 724, D2 619 vs 659<br>Z D3<br>U M1, M2, M3 |
| rr04 | USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf<br>Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf<br>JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md<br>FCC-Personal-Radio-Services-Channels-2026.md<br>Meshtastic-User-Guide-2026-11.md | U D1, M1, M2, M3<br>E D2 909 vs 1037, D3 107 vs 124 |
| md01 | JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf<br>HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf<br>Army-TB-MED-577-Field-Water-Supplies-2010.pdf | USCG-NAVCEN-Marine-VHF-Channels-2026.md<br>HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | E D1 120 vs 130, D3 646 vs 724<br>U M1 |
| md02 | wikipedia_en_medicine_nopic_2026-10.zim<br>Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf<br>irp.fas.org/doddir/milmed/milderm.pdf | USCG-NAVCEN-Marine-VHF-Channels-2026.md<br>ATAK-CIV-User-Guide-v5.5-2025.pdf | Z D1<br>E D2 909 vs 1037, M2 188 vs 235<br>C D3<br>U M1 |
| md03 | irp.fas.org/doddir/milmed/corpsman-pt2.pdf<br>USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf<br>Special-Operations-Forces-Medical-Handbook-2001.pdf | USCG-NAVCEN-Marine-VHF-Channels-2026.md<br>CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf<br>FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | C D1<br>U D2, M1, M2<br>E D3 2480 vs 3108, M3 267 vs 342 |
| md04 | wikipedia_en_medicine_nopic_2026-10.zim<br>files/Nuclear Threats (2).pdf<br>HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | USCG-NAVCEN-Marine-VHF-Channels-2026.md<br>NWCG-Basic-Land-Navigation-PMS-475-2016.pdf<br>HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | Z D1<br>C D2<br>U M1<br>E M2 224 vs 247 |
| wx01 | Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim<br>Special-Operations-Forces-Medical-Handbook-2001.pdf | NWS-NOAA-Weather-Radio-SAME-Codes-2026.md<br>Meshtastic-User-Guide-2026-11.md<br>wikipedia_en_medicine_nopic_2026-10.zim | E D1 540 vs 589, D3 2480 vs 3108<br>U M1, M2 |
| wx02 | NOAA-Weather-Radio-Stations-US.md<br>wikipedia_en_medicine_nopic_2026-10.zim<br>Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | NWS-NOAA-Weather-Radio-SAME-Codes-2026.md<br>Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf<br>NOAA-Weather-Radio-Stations-US.md | Z D2<br>E D3 500 vs 520<br>U M1, M2 |
| wx03 | NOAA-Weather-Radio-Stations-US.md<br>Special-Operations-Forces-Medical-Handbook-2001.pdf | NWS-NOAA-Weather-Radio-SAME-Codes-2026.md<br>NOAA-Weather-Radio-Stations-US.md<br>Meshtastic-User-Guide-2026-11.md | E D2 2480 vs 3108<br>U M1, M3 |
| wx04 | JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf<br>JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf<br>JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | Meshtastic-User-Guide-2026-11.md<br>CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf<br>JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | E D1 108 vs 120, D2 280 vs 308, D3 107 vs 120, M3 66 vs 65<br>U M1, M2 |
| el01 | NOAA-Weather-Radio-Stations-US.md<br>WHO-ICRC-Basic-Emergency-Care-2018.pdf<br>irp.fas.org/doddir/milmed/corpsman-pt2.pdf | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf<br>Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | U D1<br>E D2 653 vs 727, M1 334 vs 433, M2 520 vs 645<br>C D3 |
| el02 | irp.fas.org/doddir/milmed/corpsman-pt1.pdf<br>WHO-ICRC-Basic-Emergency-Care-2018.pdf<br>Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf<br>Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | C D1<br>E D2 653 vs 727, M1 334 vs 433 |
| el03 | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf<br>Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf<br>files/Hunting Trapping (10).pdf | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf<br>Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf<br>Idaho-Fishing-Seasons-Rules-2025-2027.pdf | C D3<br>E M3 273 vs 311 |
| el04 | WHO-ICRC-Basic-Emergency-Care-2018.pdf<br>Special-Operations-Forces-Medical-Handbook-2001.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf<br>Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf<br>Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | E D1 653 vs 727, D2 2480 vs 3108, M1 334 vs 433, M2 402 vs 506, M3 289 vs 337<br>Z D3 |
| ln01 | USGS-Topographic-Map-Symbols.pdf<br>files/Emergency Preparedness (11).pdf | USGS-Topographic-Map-Symbols.pdf<br>NWCG-Basic-Land-Navigation-PMS-475-2016.pdf<br>Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | C D2<br>E M2 224 vs 247<br>U M3 |
| ln02 | NWCG-Basic-Land-Navigation-PMS-475-2016.pdf<br>files/Emergency Preparedness (11).pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | NWCG-Basic-Land-Navigation-PMS-475-2016.pdf<br>Idaho-Moose-Sheep-Goat-2025-2026.pdf | C D2<br>Z D3<br>E M2 219 vs 244 |
| ln03 | USGS-Topographic-Map-Symbols.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim<br>files/Emergency Preparedness (11).pdf | NWCG-Basic-Land-Navigation-PMS-475-2016.pdf<br>Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | U D1, M2<br>Z D2<br>C D3<br>E M1 224 vs 247 |
| ln04 | Idaho-Big-Game-Seasons-Rules-2026.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim<br>Idaho-Migratory-Game-Bird-2026-2027.pdf | USGS-Topographic-Map-Symbols.pdf<br>USGS-US-Topo-Map-Symbols.pdf<br>Meshtastic-User-Guide-2026-11.md | E D1 619 vs 659, D3 163 vs 173<br>Z D2<br>U M1, M2, M3 |
| at01 | ATAK-CIV-User-Guide-v5.5-2025.pdf<br>ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | ATAK-CIV-Icon-Glossary-v5.5-2024.pdf<br>ATAK-CIV-User-Guide-v5.5-2025.pdf | O |
| at02 | Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf<br>Army-TB-MED-577-Field-Water-Supplies-2010.pdf<br>files/Emergency Preparedness (17).pdf | ATAK-CIV-Icon-Glossary-v5.5-2024.pdf<br>ATAK-CIV-User-Guide-v5.5-2025.pdf<br>Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | E D2 646 vs 724, M1 27 vs 24, M2 188 vs 235<br>C D3 |
| at03 | Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf<br>Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | ATAK-CIV-User-Guide-v5.5-2025.pdf<br>ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | E D1 500 vs 520, D2 236 vs 267, M1 188 vs 235, M2 27 vs 24<br>Z D3 |
| at04 | irp.fas.org/doddir/milmed/corpsman-pt2.pdf<br>Army-TB-MED-577-Field-Water-Supplies-2010.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | ATAK-CIV-User-Guide-v5.5-2025.pdf<br>ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | C D1<br>E D2 646 vs 724, M1 188 vs 235, M2 27 vs 24<br>Z D3 |
| pr01 | Special-Operations-Forces-Medical-Handbook-2001.pdf<br>irp.fas.org/doddir/milmed/milderm.pdf<br>Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | E D1 2480 vs 3108, M1 443 vs 528<br>C D2<br>U D3 |
| pr02 | files/Hunting Trapping (10).pdf<br>files/Nuclear Threats (5).pdf<br>files/Nuclear Threats (2).pdf | PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | C D1, D2, D3<br>E M1 443 vs 528 |
| pr03 | PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf<br>irp.fas.org/doddir/milmed/corpsman-pt1.pdf | PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf<br>Meshtastic-User-Guide-2026-11.md | C D2<br>U M2 |
| pr04 | Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim<br>ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | U D1, D3<br>Z D2<br>E M1 175 vs 208 |
| bu01 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf<br>Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf<br>NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf<br>USDA-FSIS-Meat-Food-Safety-2026.md<br>NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | E D2 236 vs 267<br>U M2 |
| bu02 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf<br>files/Food Preparation (14).pdf<br>NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf<br>USDA-FSIS-Meat-Food-Safety-2026.md<br>NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | C D2<br>U M2 |
| bu03 | files/Hunting Trapping (13).pdf<br>Special-Operations-Forces-Medical-Handbook-2001.pdf<br>files/Food Preparation (10).pdf | USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf<br>USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt<br>USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | C D1, D3<br>E D2 2480 vs 3108, M1 39 vs 46<br>U M2, M3 |
| bu04 | USDA-Complete-Guide-to-Home-Canning-2015.pdf<br>Special-Operations-Forces-Medical-Handbook-2001.pdf<br>irp.fas.org/doddir/milmed/milderm.pdf | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt<br>NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | E D1 600 vs 670, D2 2480 vs 3108<br>C D3<br>U M1, M2 |
| ft01 | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim<br>USDA-Complete-Guide-to-Home-Canning-2015.pdf | USDA-FSIS-Meat-Food-Safety-2026.md<br>wikipedia_en_medicine_nopic_2026-10.zim | E D1 1064 vs 1361, D3 600 vs 670<br>U M1 |
| ft02 | wikipedia_en_medicine_nopic_2026-10.zim<br>NOAA-Weather-Radio-Stations-US.md<br>wwwnc.cdc.gov_en_all_2024-11.zim | USDA-FSIS-Meat-Food-Safety-2026.md<br>wikipedia_en_medicine_nopic_2026-10.zim | U D2, M1<br>Z D3 |
| ft03 | Army-TB-MED-577-Field-Water-Supplies-2010.pdf<br>irp.fas.org/doddir/milmed/sanitation.pdf<br>irp.fas.org/doddir/milmed/ships.pdf | USDA-FSIS-Meat-Food-Safety-2026.md<br>Meshtastic-User-Guide-2026-11.md | E D1 646 vs 724<br>C D2, D3<br>U M1, M2 |
| ft04 | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf<br>Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf<br>irp.fas.org/doddir/milmed/ships.pdf | Meshtastic-User-Guide-2026-11.md<br>USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt<br>USDA-FSIS-Meat-Food-Safety-2026.md | E D1 1064 vs 1361, D2 909 vs 1037<br>C D3<br>U M1, M2, M3 |
| fo01 | Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf<br>Army-TB-MED-577-Field-Water-Supplies-2010.pdf<br>Special-Operations-Forces-Medical-Handbook-2001.pdf | USDA-FSIS-Meat-Food-Safety-2026.md<br>Army-TB-MED-577-Field-Water-Supplies-2010.pdf<br>HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | E D1 540 vs 589, D3 2480 vs 3108, M3 1064 vs 1361<br>U M1 |
| fo02 | Army-TB-MED-507-Heat-Stress-Control-2022.pdf<br>Army-TB-MED-577-Field-Water-Supplies-2010.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf<br>Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf<br>USDA-FSIS-Meat-Food-Safety-2026.md | E D1 294 vs 330, D2 646 vs 724, M1 267 vs 342, M2 402 vs 480<br>Z D3<br>U M3 |
| fo03 | irp.fas.org/doddir/milmed/corpsman-pt3.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim<br>Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | USDA-FSIS-Meat-Food-Safety-2026.md<br>ATAK-CIV-User-Guide-v5.5-2025.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | C D1<br>E D3 610 vs 720, M2 188 vs 235<br>U M1 |
| fo04 | wikipedia_en_medicine_nopic_2026-10.zim<br>USDA-Complete-Guide-to-Home-Canning-2015.pdf | USDA-FSIS-Meat-Food-Safety-2026.md<br>wwwnc.cdc.gov_en_all_2024-11.zim | Z D1, M2<br>E D2 600 vs 670<br>U M1 |
| hc01 | wikipedia_en_medicine_nopic_2026-10.zim<br>USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | wikipedia_en_medicine_nopic_2026-10.zim<br>NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md<br>USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | U M2 |
| hc02 | irp.fas.org/doddir/milmed/corpsman-pt3.pdf<br>irp.fas.org/doddir/milmed/preventive.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md<br>Meshtastic-User-Guide-2026-11.md<br>wikipedia_en_medicine_nopic_2026-10.zim | C D1, D2<br>U M1, M2 |
| hc03 | NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md<br>wikipedia_en_medicine_nopic_2026-10.zim | NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md<br>wikipedia_en_medicine_nopic_2026-10.zim | Match |
| hc04 | Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim<br>Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md<br>CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | E D1 540 vs 589, D3 84 vs 86<br>Z D2<br>U M1, M2 |
| un01 | FCC-Personal-Radio-Services-Channels-2026.md<br>files/Traditional Ways (4).pdf<br>files/Traditional Ways (3).pdf | FCC-Personal-Radio-Services-Channels-2026.md<br>Meshtastic-User-Guide-2026-11.md<br>FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | C D2, D3<br>U M2<br>E M3 267 vs 342 |
| un02 | wikipedia_en_medicine_nopic_2026-10.zim<br>Special-Operations-Forces-Medical-Handbook-2001.pdf<br>Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | wikipedia_en_medicine_nopic_2026-10.zim<br>Army-TB-MED-593-Field-Waste-Management-2006.pdf<br>NCVEC-Technician-Question-Pool-2026-2030-Answers.md | E D2 2480 vs 3108, D3 500 vs 520, M2 127 vs 149<br>U M3 |
| un03 | wikipedia_en_medicine_nopic_2026-10.zim<br>Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf<br>Army-TB-MED-507-Heat-Stress-Control-2022.pdf | Meshtastic-User-Guide-2026-11.md<br>CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf<br>wikipedia_en_medicine_nopic_2026-10.zim | E D2 909 vs 1037, D3 294 vs 330<br>U M1, M2 |
| un04 | irp.fas.org/doddir/milmed/surghand.pdf<br>Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf<br>Meshtastic-User-Guide-2026-11.md | Army-TC-3-21.76-Ranger-Handbook-2025.pdf<br>Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf<br>Meshtastic-User-Guide-2026-11.md | C D1<br>U M1 |
| un05 | Meshtastic-User-Guide-2026-11.md<br>ATAK-CIV-User-Guide-v5.5-2025.pdf<br>Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | Meshtastic-User-Guide-2026-11.md<br>ATAK-CIV-User-Guide-v5.5-2025.pdf<br>Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | Match |
| un06 | Meshtastic-User-Guide-2026-11.md<br>ATAK-CIV-User-Guide-v5.5-2025.pdf<br>Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | ATAK-CIV-User-Guide-v5.5-2025.pdf<br>Meshtastic-User-Guide-2026-11.md<br>Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | O |
| un07 | wikipedia_en_medicine_nopic_2026-10.zim<br>Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | wikipedia_en_medicine_nopic_2026-10.zim<br>PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | E D2 236 vs 267, M2 443 vs 528 |
| un08 | Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf<br>Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf<br>Idaho-Big-Game-Seasons-Rules-2026.pdf | Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf<br>Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf<br>Army-TB-MED-593-Field-Waste-Management-2006.pdf | E D3 619 vs 659, M3 127 vs 149 |
