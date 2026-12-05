# Retrieval parity on the exported device database

**Tested on PC against two saved emulator captures.** The mirror used the exported SQLite database directly, with its original document IDs, FTS row order, chunk bodies and bundle imports. The PC baseline used the pre-fallback provenance policy, 5,000 candidate rows, the ordinary five-passage output and the same four reference ZIM filenames.

The replay reproduced all 44 scored verdicts and all eight unanswerable classifications in both captures. Top-three filename-set and order agreement each reached **44/52 (84.6%)** against kit-3 and **49/52 (94.2%)** after normalization. The files are the first three distinct filenames among up to five selected passages. Earlier host-text replay agreed on 5/52 sets. The exported database brings the closer capture above the 90% file-set threshold.

### Where the 39 original misses occur

| Evidence on the exported row order | Cases | Effect of the control |
| --- | ---: | --- |
| Every body anchor after result 5,000 | 32 | The expected chunk could not reach BM25 at 5,000. With the cap removed, 22 pass. The ten later anchors still lose in subsequent ranking or selection. |
| Exact body anchor admitted, library shortlist omits it | 4 | `ln01`, `ln02`, `ln03`, `pr03`. The stock 5,000 and uncapped runs miss. They also miss when only bundle PDF candidates are removed after the 5,000-row cap. |
| Exact anchor in heading only | 3 | `md01`, `md03`, `hc02`. The frozen evaluator requires the phrase in the body, so the cap and bundle selection cannot satisfy it. |

Every one of the original 39 device misses is a stock replay miss. Raising the cap to 20,000 on the same export raises scored hits from 5/44 to 25/44. The later post-trim device trial measured 24/44 against different database bytes. [Cap-tuning report](cap-tuning-1-report.md)

### Bundle crowding control

The provenance rule recognized 112 imported bundle PDFs across four source archives. Bundle PDFs appeared in the stock selected top five on 20 of 39 misses. The control keeps the original FTS MATCH window, matchinfo, row order, scope, native ZIM articles and ranking rules. It removes imported bundle rows only from the already-scored first-stage list before the usual shortlist selection.

That intervention recovers **0/39**. It cannot supply an anchor for the 35 cases whose body anchor is missing from the fixed window. In the four eligible cases, measured stock and filtered windows had exactly equal scored vectors before the filter, and all four still missed. The control measures competition during selection. An import can also occupy a slot before the cap, which this fixed-window comparison leaves intact.

### Focused source-policy control

The replay loaded the historic filename asset from export APK source `3724e31` for the eight rows that differed from the nearest historic-fallback capture under the pre-fallback policy. This matched the capture's ordered files on `wx02`, `at03`, `bu01`, `bu02`, and `un04`. The same three residual cases, `rr03`, `at04`, and `fo04`, still differed. All involve a live ZIM in one or both lists. The kit captures lack native candidate and score traces for these cases, so the exact source of the divergence remains unresolved.

For `rr03` and `at04`, the mirror retrieved WikiMed as the fourth distinct file, while the device capture listed it third. For `fo04`, both ranked WikiMed first. Removing only the PC's selected CDC article from the existing native hit list reproduces the normalize-fix filename list. That control shows an explanation consistent with the PC outcome. The Android log does not identify its unselected candidates.

## Device artifacts and comparison scope

**Tested on PC against saved Lane A evidence.** All three Kit-3 captures contain the same 52 case IDs. Each scored 5/44 answerable cases and returned passages for all eight negatives. The captures report the same 132 import receipts, including 129 indexed documents with 42,298 chunks, two rejected documents, and one pending document.

| Local capture time | Lane A artifact under `android/build/` | SHA-256 |
| --- | --- | --- |
| 12:26:22 | `kit-3-measure/combined-logcat.txt` | `a047b32549a58a0ec1e9269f4da4d967c07c70385d17d2e62d33235e687d1ff8` |
| 13:54:36 | `normalize-fix-1/combined-logcat.txt` | `584bc6ffb6addb9320dd380b7fa99ad2a18ee8071edfb05149fb217bd728a79d` |
| 14:34:17 | `historic-fallback-1/final-combined-logcat.txt` | `854863d1c1bb2ccc936570226d5f7c6d67b0feefd76037617183ce0de9331bd0` |

The five shared hit IDs are `el03`, `at01`, `bu01`, `bu02`, and `hc03`. The 39 misses are `rr01`, `rr02`, `rr03`, `rr04`, `md01`, `md02`, `md03`, `md04`, `wx01`, `wx02`, `wx03`, `wx04`, `el01`, `el02`, `el04`, `ln01`, `ln02`, `ln03`, `ln04`, `at02`, `at03`, `at04`, `pr01`, `pr02`, `pr03`, `pr04`, `bu03`, `bu04`, `ft01`, `ft02`, `ft03`, `ft04`, `fo01`, `fo02`, `fo03`, `fo04`, `hc01`, `hc02`, and `hc04`.

The original and normalization captures differ on the ordered filename lists for six cases (`pr02`, `bu04`, `ft01`, `fo03`, `fo04`, `un08`). The normalization and fallback captures differ on five (`wx02`, `at03`, `bu01`, `bu02`, `un04`). The historic beef bulletin moved beyond the displayed top three in the latter two hits and still satisfied the five-passage scoring check. The original and fallback captures differ on 11 cases.

The normalization log confirms one known re-extraction, `USDA-Complete-Guide-to-Home-Canning-2015.pdf`. The original PDF SHA-256 was unchanged. Android imported fresh text as document 261, then restored document ID 9 and reattached all 670 newly extracted chunks. The export inventory confirms ID 9 and the 13:44 import. The saved query logs give per-file chunk counts and selected filenames. They omit chunk IDs and passage bodies, so count or document-ID equality cannot establish the original FTS row ordering or text equality.

Lane A exported the main database at 14:36:07 from app `0.1.0`, code `1`, APK source `3724e31`. The file `tools/kit/out/device-db/bastion.db` in Lane A’s worktree has SHA-256 `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`, schema version 3, 253 documents, 93,848 chunks and FTS rows, and 95 `files/` bundle filenames. The fallback capture is the closest device run, about 110 seconds before the export. Its tier policy also matches the recorded APK. The capture itself lacks a database digest.

The recorded restored ZIM inventory is `wikipedia_en_medicine_nopic_2026-10.zim`, `wwwnc.cdc.gov_en_all_2024-11.zim`, `nhs.uk_en_medicines_2026-09b.zim`, and `irp.fas.org_en_military-medicine_2026-10.zim`. Archived PDFs in the exported SQLite database are separate from the live article search. The saved comparison establishes archive filenames. The device archive byte digests were not captured.

## Per-question capture comparison

Entries show verdict and the first three distinct files, in order. H means hit, M means miss, and U means an unanswerable probe. File IDs resolve to exact logged filenames below. K is the kit-3-measure capture and N is normalize-fix-1.

Evidence codes use C for measured snapshot drift in an involved file, Z for different live-ZIM membership in the displayed top three, D for different device captures, V for a verdict change, O for identical file sets in a different order, and ? for an unresolved difference. C establishes a different snapshot feature without proving why the ordering changed. Z alone establishes only that a live archive's filename changed. Neither log records native candidate or passage traces.

Lane A verified a canning-guide re-extraction between captures, then restored its original document ID. It still had 670 chunks, so matching receipt counts do not prove byte-identical content or candidate order. See Lane A’s normalize-fix-1 report at db19e1f.

| Case | PC export at 5k | K top 3 | N top 3 | Evidence |
| --- | --- | --- | --- | --- |
| rr01 | M F68, F30 | M F68, F30 | M F68, F30 | exact |
| rr02 | M F68, F56 | M F68, F56 | M F68, F56 | exact |
| rr03 | M F08, F29, F56 | M F08, F29, F68 | M F08, F29, F68 | Z F68 · ? |
| rr04 | M F58, F05, F40 | M F58, F05, F40 | M F58, F05, F40 | exact |
| md01 | M F41, F28, F08 | M F41, F28, F08 | M F41, F28, F08 | exact |
| md02 | M F68, F05, F35 | M F68, F05, F35 | M F68, F05, F35 | exact |
| md03 | M F33, F58, F57 | M F33, F58, F57 | M F33, F58, F57 | exact |
| md04 | M F68, F23, F28 | M F68, F23, F28 | M F68, F23, F28 | exact |
| wx01 | M F56, F68, F57 | M F56, F68, F57 | M F56, F68, F57 | exact |
| wx02 | M F50, F68, F16 | M F50, F68, F16 | M F50, F68, F16 | exact |
| wx03 | M F50, F57 | M F50, F57 | M F50, F57 | exact |
| wx04 | M F44, F42, F43 | M F44, F42, F43 | M F44, F42, F43 | exact |
| el01 | M F50, F67, F33 | M F50, F67, F33 | M F50, F67, F33 | exact |
| el02 | M F32, F67, F03 | M F32, F67, F03 | M F32, F67, F03 | exact |
| el03 | H F46, F48, F21 | H F46, F48, F21 | H F46, F48, F21 | exact |
| el04 | M F67, F57, F68 | M F67, F57, F68 | M F67, F57, F68 | exact |
| ln01 | M F65, F17 | M F65, F17 | M F65, F17 | exact |
| ln02 | M F51, F17, F68 | M F51, F17, F68 | M F51, F17, F68 | exact |
| ln03 | M F65, F68, F17 | M F65, F68, F17 | M F65, F68, F17 | exact |
| ln04 | M F29, F68, F30 | M F29, F68, F30 | M F29, F68, F30 | exact |
| at01 | H F11, F10 | H F11, F10 | H F11, F10 | exact |
| at02 | M F07, F08, F18 | M F07, F08, F18 | M F07, F08, F18 | exact |
| at03 | M F16, F31, F68 | M F16, F31, F68 | M F16, F31, F68 | exact |
| at04 | M F33, F08, F09 | M F33, F08, F68 | M F33, F08, F68 | Z F68 · ? |
| pr01 | M F57, F35, F02 | M F57, F35, F02 | M F57, F35, F02 | exact |
| pr02 | M F25, F23 | M F21, F24, F23 | M F25, F23 | D · K ?<br>N exact |
| pr03 | M F54, F32 | M F54, F32 | M F54, F32 | exact |
| pr04 | M F01, F68, F53 | M F01, F68, F53 | M F01, F68, F53 | exact |
| bu01 | H F64, F31, F49 | H F64, F31, F49 | H F64, F31, F49 | exact |
| bu02 | H F64, F20, F49 | H F64, F20, F49 | H F64, F20, F49 | exact |
| bu03 | M F22, F57, F19 | M F22, F57, F19 | M F22, F57, F19 | exact |
| bu04 | M F35, F04, F57 | M F60, F57, F35 | M F35, F04, F57 | D · K C F60 re-extracted after K<br>N exact |
| ft01 | M F28, F68, F37 | M F28, F68, F60 | M F28, F68, F37 | D · K C F60 re-extracted after K<br>N exact |
| ft02 | M F68, F50, F70 | M F68, F50, F70 | M F68, F50, F70 | exact |
| ft03 | M F08, F37, F38 | M F08, F37, F38 | M F08, F37, F38 | exact |
| ft04 | M F28, F05, F38 | M F28, F05, F38 | M F28, F05, F38 | exact |
| fo01 | M F56, F08, F57 | M F56, F08, F57 | M F56, F08, F57 | exact |
| fo02 | M F06, F08, F68 | M F06, F08, F68 | M F06, F08, F68 | exact |
| fo03 | M F37, F68, F15 | M F34, F68, F04 | M F37, F68, F15 | D · K ?<br>N exact |
| fo04 | M F68, F70 | M F68, F60 | M F68 | D · K C F60 re-extracted after K · Z F70<br>N Z F70 · ? |
| hc01 | M F68, F58 | M F68, F58 | M F68, F58 | exact |
| hc02 | M F34, F36, F68 | M F34, F36, F68 | M F34, F36, F68 | exact |
| hc03 | H F49, F68 | H F49, F68 | H F49, F68 | exact |
| hc04 | M F56, F68, F69 | M F56, F68, F69 | M F56, F68, F69 | exact |
| un01 | U F14, F27, F26 | U F14, F27, F26 | U F14, F27, F26 | exact |
| un02 | U F68, F57, F16 | U F68, F57, F16 | U F68, F57, F16 | exact |
| un03 | U F68, F05, F06 | U F68, F05, F06 | U F68, F05, F06 | exact |
| un04 | U F39, F47, F45 | U F39, F47, F45 | U F39, F47, F45 | exact |
| un05 | U F45, F11, F69 | U F45, F11, F69 | U F45, F11, F69 | exact |
| un06 | U F45, F11, F69 | U F45, F11, F69 | U F45, F11, F69 | exact |
| un07 | U F68, F31 | U F68, F31 | U F68, F31 | exact |
| un08 | U F07, F56, F34 | U F07, F56, F29 | U F07, F56, F34 | D · K ?<br>N exact |

The five K-only differences reproduced N exactly. For the two rank-boundary residuals, rr03 and at04, WikiMed appears fourth among distinct PC finalists and third in both captures. The first two files agree in each case.

For fo04, removing only the CDC Food Poisoning from Marine Toxins article from the PC candidate lists reproduced N's sole WikiMed filename. This isolates one sufficient explanation on the PC. The Android logs cannot establish whether Android omitted the CDC article or ranked its passages lower.

<details>
<summary>Exact filenames</summary>

- F01 `Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf`
- F02 `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf`
- F03 `Army-ATP-4-02.85-Chemical-Casualties-2016.pdf`
- F04 `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf`
- F05 `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`
- F06 `Army-TB-MED-507-Heat-Stress-Control-2022.pdf`
- F07 `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf`
- F08 `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`
- F09 `Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf`
- F10 `ATAK-CIV-Icon-Glossary-v5.5-2024.pdf`
- F11 `ATAK-CIV-User-Guide-v5.5-2025.pdf`
- F12 `FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md`
- F13 `FCC-Consumer-Guide-Personal-Radio-Services.md`
- F14 `FCC-Personal-Radio-Services-Channels-2026.md`
- F15 `FEMA-Are-You-Ready-P-2064-2020.pdf`
- F16 `Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf`
- F17 `files/Emergency Preparedness (11).pdf`
- F18 `files/Emergency Preparedness (17).pdf`
- F19 `files/Food Preparation (10).pdf`
- F20 `files/Food Preparation (14).pdf`
- F21 `files/Hunting Trapping (10).pdf`
- F22 `files/Hunting Trapping (13).pdf`
- F23 `files/Nuclear Threats (2).pdf`
- F24 `files/Nuclear Threats (5).pdf`
- F25 `files/Traditional Ways (2).pdf`
- F26 `files/Traditional Ways (3).pdf`
- F27 `files/Traditional Ways (4).pdf`
- F28 `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`
- F29 `Idaho-Big-Game-Seasons-Rules-2026.pdf`
- F30 `Idaho-Migratory-Game-Bird-2026-2027.pdf`
- F31 `Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf`
- F32 `irp.fas.org/doddir/milmed/corpsman-pt1.pdf`
- F33 `irp.fas.org/doddir/milmed/corpsman-pt2.pdf`
- F34 `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`
- F35 `irp.fas.org/doddir/milmed/milderm.pdf`
- F36 `irp.fas.org/doddir/milmed/preventive.pdf`
- F37 `irp.fas.org/doddir/milmed/sanitation.pdf`
- F38 `irp.fas.org/doddir/milmed/ships.pdf`
- F39 `irp.fas.org/doddir/milmed/surghand.pdf`
- F40 `JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf`
- F41 `JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf`
- F42 `JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf`
- F43 `JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf`
- F44 `JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf`
- F45 `Meshtastic-User-Guide-2026-11.md`
- F46 `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf`
- F47 `Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf`
- F48 `Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf`
- F49 `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md`
- F50 `NOAA-Weather-Radio-Stations-US.md`
- F51 `NWCG-Basic-Land-Navigation-PMS-475-2016.pdf`
- F52 `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md`
- F53 `ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf`
- F54 `PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf`
- F55 `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf`
- F56 `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf`
- F57 `Special-Operations-Forces-Medical-Handbook-2001.pdf`
- F58 `USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf`
- F59 `USCG-NAVCEN-Marine-VHF-Channels-2026.md`
- F60 `USDA-Complete-Guide-to-Home-Canning-2015.pdf`
- F61 `USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt`
- F62 `USDA-FSIS-Meat-Food-Safety-2026.md`
- F63 `USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf`
- F64 `USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf`
- F65 `USGS-Topographic-Map-Symbols.pdf`
- F66 `USGS-US-Topo-Map-Symbols.pdf`
- F67 `WHO-ICRC-Basic-Emergency-Care-2018.pdf`
- F68 `wikipedia_en_medicine_nopic_2026-10.zim`
- F69 `Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf`
- F70 `wwwnc.cdc.gov_en_all_2024-11.zim`

</details>

## Reproduce

The 5,000-row replay and bundle ablation read the export directly. Generate the miss-audit JSON with the commands in the cap-tuning report. It contains the 5,000, 20,000 and uncapped traces on the same snapshot. [Cap-tuning audit commands](cap-tuning-1-report.md#reproduction)

```powershell
$py = 'C:/Users/ccie5/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$kit = 'C:/Users/ccie5/StudioProjects/Bastion/tools/kit'
$lane = 'C:/Users/ccie5/StudioProjects/Bastion-chatgpt'
$db = "$lane/tools/kit/out/device-db/bastion.db"
$out = 'tools/retrieval-mirror/out'
& $py -I -B -m unittest discover -s tools/retrieval-mirror
& $py -B tools/retrieval-mirror/retrieve.py $db --kit $kit --candidate-cap 5000 --batch tools/model-eval/kit-questions.json --output "$out/device-db-pc-replay.json"
& $py -B tools/retrieval-mirror/compare_device.py "$out/device-db-pc-replay.json" "$lane/android/build/kit-3-measure/combined-logcat.txt"
& $py -B tools/retrieval-mirror/compare_device.py "$out/device-db-pc-replay.json" "$lane/android/build/normalize-fix-1/combined-logcat.txt"
& $py -B tools/retrieval-mirror/bundle_ablation.py $db --eval tools/model-eval/kit-questions.json --original-log "$lane/android/build/kit-3-measure/combined-logcat.txt" --miss-audit "$out/cap-miss-audit.json" --output "$out/bundle-ablation.json"
```

**Python tests, execution and correctness verified.** All 48 unit tests passed. The export SHA-256 matched Lane A's recorded value. The two capture comparisons covered all 52 case IDs. **App build and launch untested in Lane B.** No holdout input was opened.
