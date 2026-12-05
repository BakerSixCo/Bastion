# Column order in the BASTION kit PDFs

## Recommendation

Keep positional sorting as the default at `android/app/src/main/java/com/bastion/terminal/data/LibraryStore.kt:148`. Evaluate a per-document stream-order override for the three known prose cases first. Select it only after independent source-page checks show that whole columns stay together, representative anchors and word coverage hold, and tables, footers, and chart labels retain their associations. Store a future exception against the source content hash so a replacement PDF must be checked again. A flag from the layout heuristic is evidence for review. It has no information about the semantic order of chart labels or table cells.

Across 16,085 physical pages, the heuristic flagged 640 with the phone setting (4.0%) and 17 with stream order (0.1%). It could evaluate at least two same-column joins on 781 phone-setting pages and 756 stream-order pages. The common-coverage check flagged 628 vs 17 among 756 pages where both runs resolved at least two joins. 624 flags occurred in the phone setting only and 1 in stream order only. These are estimates from the same fixed rule, across documents that include prose, tables, and diagrams. Reversed joins rose from 56 to 100, a separate reading-order regression signal.

## Verified reading-order changes

| Source and PDF page | Phone setting | Stream order |
| --- | --- | --- |
| FEMA Are You Ready p12, `kc045` | `Six inches aware that snakes and other animals may of moving water may be enough` | `Six inches of moving water may be enough` |
| Idaho Moose–Sheep–Goat p33, `kc195` | `harvest more than one Rocky downslope to the river. Mountain and one California bighorn sheep` | `harvest more than one Rocky Mountain and one California bighorn sheep` |
| Special Forest Products p40, `kc255` | `primary use is external, not recommended for Transplant viability: Can be transplanted, but timing internal use` | `primary use is external, not recommended for internal use` |
| DOE Residential Renewable Energy p2 | `Solar Energy Systems • Small wind energy systems …` | `Solar Energy Systems` followed by the solar photovoltaic paragraph |

Xpdf reading-order output independently contains all three recovered anchors on their cited pages. The rendered DOE page shows two distinct columns.

| Counterexample | Observed cost of stream order |
| --- | --- |
| Federal Rules of Evidence p16 | Footer `(1)` moves from the last line to the first. The source render places it at the lower margin. |
| UF/IFAS Seed Saving p9 | Body rows are more contiguous. The page number attaches to the header as `9A Beginner’s Guide…`. Both modes flatten the two-tier table heading. |
| USDA Home Canning p35 | Caption corruption remains. The printed footer `1-24` moves to the start. The normalized word multiset diverges substantially. |
| NIST Guide to SI p90 | A unit chart starts with `ACCELERATION / VELOCITY / AREA / VOLUME` in stream order. Positional order starts with the visual header `SI coherent / SI BASE UNITS …`. |
| NOAA Cloud Chart p1 | Stream order starts with `Wall Cloud`; the spatial order starts at the top of the chart. A flag on a chart measures interrupted label order and needs visual interpretation. |

## Anchor and word checks

| Corpus | Found with positional sorting | Found with stream order | Total expected |
| --- | ---: | ---: | ---: |
| kit-coverage-v1.json | 56 | 59 | 59 |
| kit-coverage-v1-holdout.json | 38 | 38 | 38 |
| kit-questions.json | 44 | 44 | 44 |

| Changed case | Cited PDF page | Positional match pages | Stream match pages |
| --- | ---: | --- | --- |
| kit-coverage-v1.json / kc045 | 12 | – | 12 |
| kit-coverage-v1.json / kc195 | 33 | – | 19,33 |
| kit-coverage-v1.json / kc255 | 40 | – | 40 |

Word changes compare per-page multisets of case-folded alphanumeric word fragments after whitespace collapse. Missing and extra counts include splits, joins, and different dehyphenation. Extra existing counts extra occurrences of a word already in the positional page. None of these counts alone verifies glyph loss or duplication. Mean similarity is the average per-page character LCS ratio, after whitespace collapse.

Across the full kit, 14,019 of 16,085 pages changed after whitespace collapse. The 5,935,279 baseline word occurrences yielded 16,542 missing and 36,142 extra in stream order, with 7,513 of the extras drawn from terms already present on those pages.

### Worst 15 estimates and controls

| Source | Role | Flags true / false | Baseline words | Missing | Extra | Extra existing | Mean page similarity |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| NOAA-NWS-Cloudwise-Cloud-Chart.pdf | Rank 1, visual panel/chart | 2 / 0 | 1,756 | 23 | 40 | 4 | 49.7% |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | Rank 2 | 2 / 0 | 1,018 | 0 | 0 | 0 | 63.0% |
| USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | Rank 3 | 2 / 0 | 708 | 1 | 2 | 1 | 54.3% |
| cpsc-5123-portable-generator-hazards.pdf | Rank 4, visual panel/chart | 1 / 0 | 745 | 0 | 0 | 0 | 60.4% |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | Rank 5, visual panel/chart | 1 / 0 | 392 | 4 | 2 | 0 | 53.9% |
| USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | Rank 6 | 13 / 0 | 4,046 | 11 | 24 | 4 | 63.6% |
| USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | Rank 7 | 4 / 0 | 1,257 | 1 | 2 | 1 | 70.3% |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | Rank 8 | 9 / 0 | 3,169 | 0 | 0 | 0 | 75.9% |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | Rank 9 | 15 / 0 | 6,681 | 81 | 48 | 17 | 73.9% |
| USFS-One-Moving-Part-2020-Chapter-11a.pdf | Rank 10 | 17 / 0 | 7,553 | 21 | 37 | 12 | 68.6% |
| UF-IFAS-ENH1383-Seed-Saving-2024.pdf | Rank 11 | 6 / 0 | 5,253 | 55 | 36 | 13 | 68.3% |
| USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | Rank 12 | 14 / 0 | 5,548 | 6 | 4 | 2 | 70.7% |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | Rank 13 | 165 / 4 | 124,374 | 454 | 423 | 241 | 73.2% |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | Rank 14 | 19 / 0 | 7,244 | 23 | 31 | 20 | 78.1% |
| FEMA-Are-You-Ready-P-2064-2020.pdf | Rank 15 | 18 / 0 | 11,526 | 13 | 9 | 2 | 77.6% |
| CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | Single-column prose with icons | 0 / 0 | 282 | 0 | 0 | 0 | 99.6% |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | Single-column prose | 0 / 0 | 1,784 | 0 | 0 | 0 | 100.0% |
| USCG-Emergency-Radio-Procedures-Placard.pdf | Single-column placard | 0 / 0 | 218 | 0 | 0 | 0 | 100.0% |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | Mostly single-column body, mixed front matter | 0 / 0 | 17,428 | 10 | 4 | 0 | 98.3% |

## Method and reproduction

The baseline is the shared PdfBox-Android 2.0.27.0 cache from `pdftext-parity-1`. The host comparison reused the same library, assets, normalization, and page framing on all 118 PDFs, changing only `sortByPosition`. The native Xpdf 4.06 `-layout` output supplied independent line positions. It was available locally in the Git distribution.

The estimator looks for a three-space gutter across at least four rows of prose-sized fragments with a shared right-column start (within two character cells). A candidate same-column continuation needs at least four words and 16 characters on both physical rows, with a continuation-like line ending and lowercase start. It counts an interruption when a unique four-word anchor from the opposite column occurs between unique anchors from the two same-column rows. A page needs two such interruptions to flag. Reversed joins are recorded separately. Short lines, uppercase starts, duplicate text, and layouts without a stable gutter can escape detection. Panels and tables can mimic prose margins. A zero indicates no flags under this measurement. Share uses all physical pages. The separate scored columns show coverage. Xpdf emitted one surplus final text record for Army ATP 3-50.21, and the measurement uses the 228 physical PdfBox pages there.

```powershell
$kit = 'C:\Users\ccie5\StudioProjects\Bastion\tools\kit'
$sdk = 'C:\Users\ccie5\AppData\Local\Android\Sdk\platforms\android-35\android.jar'
$xpdf = 'C:\Program Files\Git\ucrt64\bin\pdftotext.exe'
$stream = Join-Path $env:TEMP bastion-column-order-stream
$layouts = Join-Path $env:TEMP Bastion-LaneC-column-layout-1
$audit = Join-Path $env:TEMP bastion-column-order-audit
$compare = Join-Path $env:TEMP bastion-column-order-comparison
python -B tools/pdftext/extract.py --kit $kit --android-jar $sdk --stream-order --output $stream
python -B tools/pdftext/column_audit.py --kit $kit --pdftotext $xpdf --layout-dir $layouts --stream-dir $stream --output-dir $audit
python -B tools/pdftext/compare_order.py --kit $kit --stream-cache $stream --output $compare
```

Host compilation tested with `javac -J-Xmx1g`. Host execution tested with one `java -Xmx1g` at a time. Three extractor tests, seven column-audit tests, and three word/anchor comparison tests passed. The physical page counts matched for all 118 PDF pairs. Correctness evidence includes the independent reading-order check, visual spot checks, and the estimates below. Android compile, app launch, device retrieval, and checked-answer behavior are untested.

## Per-document splice estimate

Ranked from highest positional-sorting flag share. A candidate page met the gutter and continuation rules. A scored page resolved at least two candidate joins.

| Source | PDF pages | Candidate pages | Scored true / false | Flagged true / false | True share |
| --- | ---: | ---: | ---: | ---: | ---: |
| NOAA-NWS-Cloudwise-Cloud-Chart.pdf | 2 | 2 | 2 / 2 | 2 / 0 | 100.0% |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | 2 | 2 | 2 / 2 | 2 / 0 | 100.0% |
| USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | 2 | 2 | 2 / 2 | 2 / 0 | 100.0% |
| cpsc-5123-portable-generator-hazards.pdf | 1 | 1 | 1 / 1 | 1 / 0 | 100.0% |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | 1 | 1 | 1 / 1 | 1 / 0 | 100.0% |
| USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | 18 | 13 | 13 / 13 | 13 / 0 | 72.2% |
| USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | 6 | 4 | 4 / 4 | 4 / 0 | 66.7% |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | 14 | 9 | 9 / 9 | 9 / 0 | 64.3% |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | 24 | 16 | 16 / 16 | 15 / 0 | 62.5% |
| USFS-One-Moving-Part-2020-Chapter-11a.pdf | 28 | 18 | 18 / 18 | 17 / 0 | 60.7% |
| UF-IFAS-ENH1383-Seed-Saving-2024.pdf | 10 | 7 | 7 / 7 | 6 / 0 | 60.0% |
| USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | 24 | 15 | 15 / 15 | 14 / 0 | 58.3% |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 290 | 176 | 175 / 175 | 165 / 4 | 56.9% |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 34 | 19 | 19 / 19 | 19 / 0 | 55.9% |
| FEMA-Are-You-Ready-P-2064-2020.pdf | 36 | 20 | 20 / 20 | 18 / 0 | 50.0% |
| Idaho-Migratory-Game-Bird-2026-2027.pdf | 36 | 20 | 19 / 19 | 18 / 0 | 50.0% |
| DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | 2 | 2 | 2 / 2 | 1 / 0 | 50.0% |
| USFS-One-Moving-Part-2020-Part04_Anatomy.pdf | 2 | 1 | 1 / 1 | 1 / 0 | 50.0% |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 17 | 11 | 11 / 11 | 8 / 0 | 47.1% |
| Idaho-Moose-Sheep-Goat-2025-2026.pdf | 52 | 26 | 25 / 25 | 24 / 0 | 46.2% |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 177 | 111 | 111 / 111 | 76 / 0 | 42.9% |
| Idaho-Big-Game-Seasons-Rules-2026.pdf | 125 | 56 | 51 / 51 | 50 / 0 | 40.0% |
| Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | 55 | 25 | 24 / 24 | 22 / 0 | 40.0% |
| USFS-One-Moving-Part-2020-Part07_Files.pdf | 10 | 4 | 4 / 4 | 4 / 0 | 40.0% |
| USFS-One-Moving-Part-2020-Part05_Types.pdf | 24 | 9 | 9 / 9 | 9 / 0 | 37.5% |
| USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | 12 | 6 | 5 / 5 | 4 / 0 | 33.3% |
| Idaho-Fishing-Seasons-Rules-2025-2027.pdf | 80 | 36 | 35 / 35 | 26 / 0 | 32.5% |
| USGS-Topographic-Map-Symbols.pdf | 4 | 3 | 2 / 2 | 1 / 0 | 25.0% |
| JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | 23 | 4 | 4 / 4 | 4 / 0 | 17.4% |
| JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | 26 | 3 | 3 / 3 | 3 / 0 | 11.5% |
| JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | 19 | 4 | 2 / 2 | 2 / 0 | 10.5% |
| JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | 20 | 4 | 4 / 4 | 2 / 0 | 10.0% |
| USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | 22 | 2 | 2 / 2 | 2 / 0 | 9.1% |
| USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | 14 | 1 | 1 / 1 | 1 / 0 | 7.1% |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 240 | 23 | 22 / 21 | 15 / 0 | 6.2% |
| JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf | 41 | 2 | 2 / 2 | 2 / 0 | 4.9% |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | 136 | 6 | 6 / 6 | 6 / 1 | 4.4% |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 410 | 26 | 26 / 20 | 17 / 1 | 4.1% |
| JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | 75 | 4 | 3 / 3 | 3 / 0 | 4.0% |
| JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | 32 | 4 | 2 / 2 | 1 / 0 | 3.1% |
| JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf | 41 | 1 | 1 / 1 | 1 / 0 | 2.4% |
| NIST-SP-811-Guide-to-SI-2008.pdf | 90 | 3 | 2 / 2 | 2 / 2 | 2.2% |
| Army-ATP-3-50.21-Survival-2018.pdf | 228 | 5 | 5 / 5 | 5 / 0 | 2.2% |
| Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | 142 | 9 | 4 / 2 | 3 / 0 | 2.1% |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 723 | 29 | 23 / 18 | 15 / 8 | 2.1% |
| FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf | 258 | 7 | 6 / 6 | 5 / 0 | 1.9% |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | 202 | 5 | 5 / 5 | 3 / 0 | 1.5% |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | 81 | 1 | 1 / 1 | 1 / 0 | 1.2% |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 174 | 6 | 5 / 4 | 2 / 0 | 1.1% |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | 91 | 1 | 1 / 1 | 1 / 0 | 1.1% |
| FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | 105 | 2 | 2 / 1 | 1 / 0 | 1.0% |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | 136 | 1 | 1 / 1 | 1 / 0 | 0.7% |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | 140 | 1 | 1 / 1 | 1 / 0 | 0.7% |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | 144 | 1 | 1 / 1 | 1 / 0 | 0.7% |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 154 | 1 | 1 / 1 | 1 / 0 | 0.6% |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | 240 | 6 | 3 / 3 | 1 / 0 | 0.4% |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 245 | 1 | 1 / 1 | 1 / 0 | 0.4% |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | 254 | 3 | 3 / 2 | 1 / 0 | 0.4% |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 255 | 11 | 1 / 1 | 1 / 1 | 0.4% |
| GPO-Constitution-Annotated-2024-Supplement.pdf | 482 | 46 | 9 / 9 | 1 / 0 | 0.2% |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 492 | 5 | 2 / 1 | 1 / 0 | 0.2% |
| GPO-Constitution-Annotated-2022.pdf | 2780 | 8 | 3 / 3 | 1 / 0 | 0.0% |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | 64 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | 182 | 5 | 2 / 0 | 0 / 0 | 0.0% |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | 206 | 1 | 0 / 0 | 0 / 0 | 0.0% |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf | 58 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 380 | 3 | 3 / 2 | 0 / 0 | 0.0% |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | 48 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| army-tm-3-34-46-electrical-systems.pdf | 268 | 8 | 3 / 2 | 0 / 0 | 0.0% |
| ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | 14 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| ATAK-CIV-User-Guide-v5.5-2025.pdf | 92 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| CDC-Make-Water-Safe-During-an-Emergency-2024.pdf | 1 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | 1 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 156 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 192 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| FDA-Potassium-Iodide-Guidance-2001.pdf | 15 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| FDA-Potassium-Iodide-QA-2002.pdf | 9 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| FEMA-National-Incident-Management-System-Third-Edition-2017.pdf | 133 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf | 24 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | 20 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | 13 | 1 | 1 / 1 | 0 / 0 | 0.0% |
| JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | 29 | 1 | 1 / 0 | 0 / 0 | 0.0% |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf | 9 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | 29 | 3 | 3 / 3 | 0 / 0 | 0.0% |
| JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf | 33 | 1 | 1 / 1 | 0 / 0 | 0.0% |
| JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | 29 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | 21 | 1 | 1 / 1 | 0 / 0 | 0.0% |
| JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | 25 | 1 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 338 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | 317 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | 252 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 188 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | 364 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 356 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 349 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 259 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 92 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | 275 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | 3 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | 172 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf | 106 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | 153 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 68 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 173 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | 8 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | 268 | 7 | 3 / 1 | 0 / 0 | 0.0% |
| USCG-Boaters-Guide-Federal-Requirements-2023.pdf | 49 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USCG-Emergency-Radio-Procedures-Placard.pdf | 1 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | 142 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | 95 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | 44 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 193 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | 32 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 25 | 1 | 1 / 1 | 0 / 0 | 0.0% |
| USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf | 3 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| USGS-US-Topo-Map-Symbols.pdf | 4 | 0 | 0 / 0 | 0 / 0 | 0.0% |
| WHO-Model-List-Essential-Medicines-24th-2025.pdf | 74 | 2 | 1 / 1 | 0 / 0 | 0.0% |
| Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | 28 | 0 | 0 / 0 | 0 / 0 | 0.0% |
