# PDF text parity for the BASTION kit

Lane C completed `pdftext-parity-1` against `2ffacc1`. The queue lists this as the only Lane C task.

## Four-document verdict

The pinned PdfBox-Android host run recovered the rabbit manual's dotted leaders. Poultry retained replacement characters in its contents leaders, and Basic Emergency Care retained them in blank workbook response lines. Canning retained replacement characters where the rendered source has spaces between words. The canning artifact prevents ordinary FTS4 prefix queries from reaching those words in the affected token.

| Source and physical PDF page | Old PC cache | PdfBox-Android host cache | Rendered source |
| --- | --- | --- | --- |
| Peace Corps rabbit manual, p5 | `Introduction [U+0008] [U+FFFD × 157] 7` | `Introduction [. × 157] 7` | Dotted contents leader |
| Peace Corps poultry manual, p5 | `Introduction [U+0008] [U+FFFD × 149] 9` | `Introduction [U+FFFD × 149] 9` | Dotted contents leader |
| USDA home canning, p35 | `Recommended�process�time�for�Peaches�in�a�weighted-gauge�pressure�canner` | `Recommended�process�time�for�Peaches�in�a�weighted-gauge�pressure�canner` | Spaces between words in the Example C caption |

All 616 remaining Basic Emergency Care replacements are in seven 48-character runs on p51 and seven 40-character runs on p98. The rendered pages show blank response lines. Poultry's 16,742 replacements are long runs on pp5–8. For both files the estimate finds zero word occurrences whose normal search prefix is hidden by a replacement character.

Canning's 3,651 remaining replacements span 113 pages. Of these, 2,424 lie between Unicode letter groups. An estimated **3,469 word occurrences** immediately after a U+FFFD-bearing separator cannot be found by their full spelling as a prefix of the containing token. The same words can still match at other occurrences. The old cache estimate was 3,152. In host SQLite 3.49.1 with one row containing the isolated p35 caption, `"recommended*"` returned one match, `"process*"` and `"time*"` each returned zero, and the conjunction returned zero. The phrase `"recommended process time"` also returned zero. A literal prefix with the replacement characters returned one. These were the results for both cache versions.

Three tuning anchors occur verbatim in the old cache and fail against the pinned output. Text from adjacent columns interrupts all three phrases at their cited PDF pages. Their exact expected phrases and nearest extracted text appear below.

The 12 available legacy plain-text cache files (11 Markdown and one TXT) are byte-identical to their source files. Fifteen Markdown files have no old cache. The audit reads all plain-text anchors directly from the originals.

## Reproduce

Run from the Lane C worktree with the local cached PdfBox-Android AAR and Android SDK platform JAR. The extractor uses the sibling BASTION kit by default. Use `--kit` for a different kit, `--output` for a different destination, and repeat `--pdf` with the source basename to isolate documents.

```powershell
$kit = 'C:\Users\ccie5\StudioProjects\Bastion\tools\kit'
$sdk = 'C:\Users\ccie5\AppData\Local\Android\Sdk\platforms\android-35\android.jar'
python -B tools/pdftext/extract.py --kit $kit --android-jar $sdk
python -B tools/pdftext/audit.py --kit $kit --output "$env:TEMP\bastion-pdftext-audit.md" --page-output "$env:TEMP\bastion-pdftext-pages.tsv"
```

- `extract.py` reuses the existing staging helpers to load all assets and classes from `com.tom-roush:pdfbox-android:2.0.27.0`. The cached Apache-2.0 AAR used here has SHA-256 `30277f879cfd571db2a137582c95516a0d4ea6778e945519bc58ca93d57d88c7`. The explicitly requested Git fetch was the only network step. Dependencies came from local caches.
- `KitPdfText.java` loads each PDF as bytes and extracts the complete document with the three settings in `LibraryStore.kt:147–151`. Each page slice is captured in that same pass, and rejoining all raw slices must reproduce the complete stripper output. `extract.py` then ports `DocExtract.kt:143–149` and normalizes each page separately for the cache. The phone normalizes the complete stream. The cache framing uses UTF-8 and one form feed per physical page, including empty pages, in `<source.pdf>.txt`.
- `audit.py` checks the two caches and the three committed eval corpora. The optional TSV records the normalized character counts and similarity for every page position. An old-cache record after p228 in `Army-ATP-3-50.21-Survival-2018.pdf` is unmatched and unscored. Poppler reports 228 physical pages for that source.

## Verification

| Check | Status |
| --- | --- |
| Host Java compilation | Tested with Temurin 21, local Android 35 SDK JAR and pinned AAR. `javac -J-Xmx1g` completed. |
| Host execution | Tested with `java -Xmx1g`. The four priority files ran first and the full run exited 0. There are 118 cache files, covering 16,085 physical pages and 38,410,437 bytes. The set of output basenames equals the source PDF set. Local Poppler `pdfinfo` independently agreed on all 118 page counts. |
| Host correctness | Tested with `python -B tools/pdftext/test_extract.py --android-jar $sdk` (3 tests) and `python -B -m unittest discover -s tools/pdftext -p test_audit.py -v` (8 tests). Tests cover page order and empty-page framing, UTF-8 fixtures, normalization, similarity, SQLite prefix behavior and anchor matching. Rendered source pages checked the priority examples. |
| Text-layer acceptance | Tested against the app's letter-or-digit threshold in the extractor. 116 passed. `NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf` had 126 against a threshold of 139, and `USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf` had 249 against 2,037. Both have cache files for inspection. |
| App compile, launch, and on-device correctness | Not tested. Host extraction uses the pinned classes and resources with small Android shims and the default font-load level. Windows lacks Android system fallback fonts. The anchor and FTS4 checks measure extracted text and local tokenization. Android runtime behavior, indexed chunk retrieval and answer correctness remain unverified. |

The host Java normalization prototype and the delivered Python port produced byte-identical output for all 118 PDFs. The cache manifest digest is `ec0f5810af8d58027c5c5a7e125dcb9e46b84d61e04c7aa56eeb6818c5f5655c`, computed by hashing the sorted sequence of UTF-8 filenames and their 32-byte file SHA-256 digests.

## Cache comparison

Found 118 kit PDFs and 27 Markdown and text files (26 .md, 1 .txt). PdfBox cache available for 118/118 PDFs and old PC cache available for 85/118. The original Markdown and text bytes are shared by both extraction paths. The anchor check reads those original UTF-8 files directly.

Counts are old PC / PdfBox. A glued run joins Unicode letter groups with one or more non-ASCII non-letters. Counts include legitimate typographic punctuation. Ligatures are U+FB01, U+FB02, U+FB00, U+FB03 and U+FB04. Hyphen variants are U+2010, U+2011, U+00AD and U+2212.

Page similarity is twice the code-point longest common subsequence length divided by the combined length after whitespace collapse. Empty pages score 100% against each other. The mean weights every matched page equally, and the table sorts from lowest mean upward. A dash means the input or comparison was unavailable. Page numbers are one-based PDF positions.

| Source | Pages | U+FFFD | Glued runs | Ligatures | Hyphen variants | Empty PC only | Empty PdfBox only | Mean similarity | Lowest page |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | --- |
| USGS-Topographic-Map-Symbols.pdf | 4 / 4 | 0 / 0 | 2 / 2 | 19 / 0 | 0 / 0 | 0 | 0 | 64.9% | p3 54.2% |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 34 / 34 | 0 / 0 | 4 / 7 | 0 / 0 | 0 / 0 | 0 | 0 | 74.1% | p33 55.3% |
| Idaho-Migratory-Game-Bird-2026-2027.pdf | 36 / 36 | 0 / 0 | 66 / 72 | 0 / 0 | 0 / 0 | 0 | 0 | 74.7% | p16 49.6% |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 177 / 177 | 0 / 0 | 99 / 99 | 0 / 0 | 0 / 0 | 0 | 0 | 75.5% | p60 52.0% |
| Idaho-Moose-Sheep-Goat-2025-2026.pdf | 52 / 52 | 0 / 0 | 62 / 62 | 1 / 0 | 0 / 0 | 0 | 0 | 76.8% | p30 54.0% |
| Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | 55 / 55 | 0 / 0 | 77 / 78 | 0 / 0 | 0 / 0 | 0 | 0 | 77.0% | p42 55.4% |
| Idaho-Big-Game-Seasons-Rules-2026.pdf | 125 / 125 | 0 / 0 | 110 / 106 | 0 / 0 | 0 / 0 | 0 | 0 | 77.6% | p115 52.4% |
| Idaho-Fishing-Seasons-Rules-2025-2027.pdf | 80 / 80 | 0 / 0 | 74 / 77 | 2 / 0 | 1 / 0 | 0 | 0 | 78.4% | p9 55.9% |
| FEMA-Are-You-Ready-P-2064-2020.pdf | 36 / 36 | 0 / 0 | 39 / 39 | 0 / 0 | 6 / 6 | 0 | 0 | 78.5% | p31 53.4% |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 17 / 17 | 0 / 0 | 4 / 4 | 0 / 0 | 0 / 0 | 0 | 0 | 82.0% | p6 54.7% |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 290 / 290 | 0 / 0 | 170 / 166 | 0 / 0 | 0 / 0 | 0 | 0 | 82.1% | p229 49.1% |
| USGS-US-Topo-Map-Symbols.pdf | 4 / 4 | 0 / 0 | 5 / 5 | 0 / 0 | 0 / 0 | 0 | 0 | 82.4% | p4 58.6% |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 255 / 255 | 0 / 0 | 523 / 520 | 0 / 0 | 4 / 36 | 0 | 0 | 82.9% | p217 46.9% |
| CDC-Make-Water-Safe-During-an-Emergency-2024.pdf | 1 / 1 | 0 / 0 | 1 / 1 | 0 / 0 | 0 / 0 | 0 | 0 | 84.9% | p1 84.9% |
| WHO-Model-List-Essential-Medicines-24th-2025.pdf | 74 / 74 | 0 / 0 | 2 / 2 | 0 / 0 | 392 / 392 | 0 | 0 | 86.0% | p54 66.4% |
| JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | 19 / 19 | 0 / 0 | 12 / 12 | 0 / 0 | 5 / 5 | 0 | 0 | 88.7% | p18 53.4% |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | 21 / 21 | 0 / 0 | 9 / 9 | 94 / 0 | 0 / 0 | 0 | 0 | 91.1% | p18 57.4% |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 154 / 154 | 0 / 0 | 27 / 27 | 0 / 0 | 0 / 0 | 0 | 0 | 91.7% | p87 41.2% |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 240 / 240 | 3521 / 616 | 94 / 96 | 1 / 0 | 0 / 0 | 2 | 0 | 91.8% | p2 0.0% |
| JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | 29 / 29 | 0 / 0 | 13 / 13 | 4 / 0 | 0 / 0 | 0 | 0 | 91.8% | p26 58.2% |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 723 / 723 | 0 / 0 | 774 / 774 | 0 / 0 | 0 / 0 | 0 | 0 | 92.3% | p103 47.4% |
| JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | 32 / 32 | 0 / 0 | 15 / 15 | 159 / 0 | 0 / 0 | 0 | 0 | 93.0% | p28 69.7% |
| JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | 23 / 23 | 0 / 0 | 17 / 17 | 0 / 0 | 3 / 3 | 0 | 0 | 93.1% | p15 59.9% |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 193 / 193 | 3297 / 3651 | 1091 / 1227 | 0 / 0 | 0 / 0 | 0 | 0 | 93.2% | p49 51.2% |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | 136 / 136 | 0 / 0 | 59 / 59 | 313 / 0 | 0 / 0 | 0 | 0 | 93.7% | p20 50.0% |
| JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | 20 / 20 | 0 / 0 | 12 / 12 | 0 / 0 | 0 / 0 | 0 | 0 | 94.0% | p15 80.3% |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 192 / 192 | 0 / 0 | 30 / 30 | 0 / 0 | 0 / 0 | 0 | 0 | 94.2% | p155 48.5% |
| JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | 75 / 75 | 0 / 0 | 32 / 32 | 0 / 0 | 0 / 0 | 0 | 0 | 94.3% | p67 60.2% |
| JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | 13 / 13 | 0 / 0 | 1 / 1 | 0 / 0 | 0 / 0 | 0 | 0 | 94.4% | p10 57.9% |
| JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf | 33 / 33 | 0 / 0 | 30 / 30 | 120 / 0 | 0 / 0 | 0 | 0 | 94.9% | p25 62.1% |
| JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | 20 / 20 | 0 / 0 | 8 / 8 | 0 / 0 | 0 / 0 | 0 | 0 | 95.1% | p15 63.0% |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | 32 / 32 | 0 / 0 | 70 / 70 | 0 / 0 | 0 / 0 | 0 | 0 | 95.2% | p2 65.3% |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 410 / 410 | 0 / 0 | 281 / 278 | 0 / 0 | 0 / 0 | 0 | 0 | 95.4% | p292 56.0% |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 156 / 156 | 0 / 0 | 18 / 18 | 0 / 0 | 0 / 0 | 0 | 0 | 95.5% | p79 51.5% |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | 240 / 240 | 0 / 0 | 502 / 502 | 0 / 0 | 0 / 0 | 0 | 0 | 95.7% | p231 46.1% |
| JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | 26 / 26 | 0 / 0 | 14 / 14 | 0 / 0 | 0 / 0 | 0 | 0 | 95.8% | p13 67.9% |
| Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | 142 / 142 | 0 / 0 | 120 / 120 | 0 / 0 | 0 / 0 | 0 | 0 | 95.9% | p60 49.0% |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 173 / 173 | 16739 / 16742 | 168 / 167 | 0 / 0 | 0 / 0 | 0 | 0 | 95.9% | p163 51.2% |
| ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | 14 / 14 | 0 / 0 | 6 / 6 | 0 / 0 | 0 / 0 | 0 | 0 | 96.0% | p9 89.5% |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 492 / 492 | 1 / 1 | 377 / 377 | 0 / 0 | 4 / 4 | 0 | 0 | 96.0% | p21 45.9% |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 68 / 68 | 6877 / 0 | 62 / 62 | 0 / 0 | 0 / 0 | 0 | 0 | 96.1% | p5 13.4% |
| JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | 25 / 25 | 0 / 0 | 26 / 26 | 0 / 0 | 0 / 0 | 0 | 0 | 96.3% | p19 73.5% |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | 206 / 206 | 0 / 0 | 223 / 223 | 0 / 0 | 23 / 23 | 0 | 0 | 96.6% | p200 46.4% |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | 140 / 140 | 0 / 0 | 55 / 62 | 0 / 0 | 7 / 7 | 0 | 0 | 96.9% | p120 56.9% |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | 268 / 268 | 0 / 0 | 193 / 193 | 0 / 0 | 1 / 1 | 0 | 0 | 97.0% | p197 44.9% |
| Army-ATP-3-50.21-Survival-2018.pdf | 229 / 228 | 0 / 0 | 107 / 107 | 0 / 0 | 0 / 0 | 0 | 227 | 97.0% | p227 0.0% |
| Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | 28 / 28 | 0 / 0 | 3 / 5 | 0 / 0 | 0 / 0 | 0 | 0 | 97.1% | p1 75.6% |
| JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | 29 / 29 | 0 / 0 | 4 / 4 | 0 / 0 | 0 / 0 | 0 | 0 | 97.3% | p25 73.3% |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 174 / 174 | 0 / 0 | 83 / 83 | 0 / 0 | 0 / 0 | 0 | 0 | 97.4% | p98 51.9% |
| JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf | 41 / 41 | 0 / 0 | 13 / 13 | 4 / 0 | 0 / 0 | 0 | 0 | 97.5% | p39 61.0% |
| JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf | 41 / 41 | 0 / 0 | 13 / 13 | 0 / 0 | 0 / 0 | 0 | 0 | 97.5% | p12 82.2% |
| JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf | 24 / 24 | 0 / 0 | 2 / 2 | 0 / 0 | 0 / 0 | 0 | 0 | 97.5% | p1 89.6% |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 380 / 380 | 0 / 0 | 953 / 953 | 0 / 0 | 48 / 48 | 0 | 0 | 97.6% | p373 44.8% |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | 182 / 182 | 0 / 0 | 105 / 105 | 0 / 0 | 0 / 0 | 0 | 0 | 97.7% | p179 51.4% |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 25 / 25 | 0 / 0 | 4 / 4 | 0 / 0 | 0 / 0 | 0 | 0 | 97.9% | p25 61.7% |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | 202 / 202 | 0 / 0 | 57 / 57 | 0 / 0 | 56 / 56 | 0 | 0 | 98.0% | p202 26.7% |
| JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | 29 / 29 | 0 / 0 | 12 / 12 | 0 / 0 | 0 / 0 | 0 | 0 | 98.0% | p13 89.9% |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | 48 / 48 | 0 / 0 | 22 / 22 | 0 / 0 | 0 / 0 | 0 | 0 | 98.3% | p45 55.2% |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf | 58 / 58 | 0 / 0 | 9 / 9 | 0 / 0 | 2 / 2 | 0 | 0 | 98.4% | p44 72.1% |
| NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 98.4% | p2 95.2% |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | 81 / 81 | 0 / 0 | 34 / 34 | 0 / 0 | 0 / 0 | 0 | 0 | 98.6% | p29 79.6% |
| FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf | 258 / 258 | 0 / 0 | 195 / 195 | 0 / 0 | 0 / 0 | 0 | 0 | 98.6% | p216 63.4% |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | 254 / 254 | 0 / 0 | 220 / 220 | 0 / 0 | 0 / 0 | 0 | 0 | 98.6% | p249 47.0% |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | 136 / 136 | 0 / 0 | 59 / 59 | 0 / 0 | 1 / 1 | 0 | 0 | 98.6% | p129 43.9% |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | 144 / 144 | 8 / 8 | 57 / 58 | 0 / 0 | 1 / 1 | 0 | 0 | 98.7% | p57 76.5% |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf | 9 / 9 | 0 / 0 | 1 / 1 | 1 / 0 | 0 / 0 | 0 | 0 | 98.7% | p8 92.7% |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 245 / 245 | 0 / 0 | 48 / 36 | 0 / 0 | 0 / 0 | 0 | 0 | 99.0% | p192 45.2% |
| FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | 105 / 105 | 0 / 0 | 90 / 90 | 0 / 0 | 0 / 0 | 0 | 0 | 99.1% | p77 80.3% |
| Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | 364 / 364 | 0 / 0 | 26 / 26 | 0 / 0 | 6 / 6 | 0 | 0 | 99.4% | p295 46.8% |
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | 172 / 172 | 0 / 0 | 51 / 51 | 0 / 0 | 0 / 0 | 0 | 0 | 99.5% | p171 80.0% |
| Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 349 / 349 | 4 / 4 | 58 / 58 | 0 / 0 | 29 / 29 | 0 | 0 | 99.6% | p149 68.8% |
| CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 99.6% | p1 99.6% |
| Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 338 / 338 | 0 / 0 | 263 / 263 | 0 / 0 | 2 / 2 | 0 | 0 | 99.7% | p288 53.4% |
| Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | 275 / 275 | 0 / 0 | 55 / 55 | 0 / 0 | 8 / 8 | 0 | 0 | 99.7% | p180 43.9% |
| Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | 252 / 252 | 2 / 2 | 55 / 55 | 0 / 0 | 12 / 12 | 0 | 0 | 99.7% | p200 72.2% |
| Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 188 / 188 | 0 / 0 | 5 / 5 | 0 / 0 | 0 / 0 | 0 | 0 | 99.7% | p25 84.0% |
| Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | 317 / 317 | 0 / 0 | 148 / 148 | 0 / 0 | 19 / 19 | 0 | 0 | 99.7% | p177 88.3% |
| Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 356 / 356 | 0 / 0 | 243 / 243 | 0 / 0 | 1 / 1 | 0 | 0 | 99.9% | p82 93.4% |
| Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 259 / 259 | 0 / 0 | 144 / 144 | 0 / 0 | 0 / 0 | 0 | 0 | 99.9% | p5 95.3% |
| FDA-Potassium-Iodide-Guidance-2001.pdf | 15 / 15 | 0 / 0 | 5 / 5 | 0 / 0 | 0 / 0 | 0 | 0 | 99.9% | p9 99.2% |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 92 / 92 | 0 / 0 | 1417 / 1417 | 0 / 0 | 0 / 0 | 0 | 0 | 100.0% | p3 99.7% |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | 64 / 64 | 0 / 0 | 15 / 15 | 0 / 0 | 0 / 0 | 0 | 0 | 100.0% | p41 99.9% |
| ATAK-CIV-User-Guide-v5.5-2025.pdf | 92 / 92 | 0 / 0 | 47 / 47 | 0 / 0 | 0 / 0 | 0 | 0 | 100.0% | p35 99.9% |
| FDA-Potassium-Iodide-QA-2002.pdf | 9 / 9 | 0 / 0 | 3 / 3 | 0 / 0 | 0 / 0 | 0 | 0 | 100.0% | p1 100.0% |
| USCG-Emergency-Radio-Procedures-Placard.pdf | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 100.0% | p1 100.0% |
| DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | — / 2 | — / 0 | — / 5 | — / 0 | — / 0 | — | — | — | — |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | — / 1 | — / 0 | — / 2 | — / 0 | — / 0 | — | — | — | — |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | — / 24 | — / 0 | — / 26 | — / 0 | — / 0 | — | — | — | — |
| FEMA-National-Incident-Management-System-Third-Edition-2017.pdf | — / 133 | — / 0 | — / 127 | — / 0 | — / 0 | — | — | — | — |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | — / 91 | — / 0 | — / 33 | — / 0 | — / 17 | — | — | — | — |
| GPO-Constitution-Annotated-2022.pdf | — / 2780 | — / 0 | — / 15053 | — / 0 | — / 0 | — | — | — | — |
| GPO-Constitution-Annotated-2024-Supplement.pdf | — / 482 | — / 0 | — / 3498 | — / 0 | — / 5 | — | — | — | — |
| NIST-SP-811-Guide-to-SI-2008.pdf | — / 90 | — / 0 | — / 98 | — / 0 | — / 570 | — | — | — | — |
| NOAA-NWS-Cloudwise-Cloud-Chart.pdf | — / 2 | — / 0 | — / 3 | — / 0 | — / 0 | — | — | — | — |
| Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf | — / 106 | — / 0 | — / 67 | — / 0 | — / 0 | — | — | — | — |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | — / 153 | — / 0 | — / 5 | — / 0 | — / 0 | — | — | — | — |
| UF-IFAS-ENH1383-Seed-Saving-2024.pdf | — / 10 | — / 0 | — / 19 | — / 0 | — / 0 | — | — | — | — |
| USCG-Boaters-Guide-Federal-Requirements-2023.pdf | — / 49 | — / 0 | — / 44 | — / 0 | — / 0 | — | — | — | — |
| USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | — / 142 | — / 0 | — / 616 | — / 0 | — / 0 | — | — | — | — |
| USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | — / 95 | — / 0 | — / 444 | — / 0 | — / 0 | — | — | — | — |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | — / 44 | — / 0 | — / 229 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Chapter-11a.pdf | — / 28 | — / 0 | — / 20 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf | — / 3 | — / 0 | — / 3 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | — / 2 | — / 0 | — / 3 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | — / 2 | — / 0 | — / 3 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part04_Anatomy.pdf | — / 2 | — / 0 | — / 1 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part05_Types.pdf | — / 24 | — / 0 | — / 32 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | — / 18 | — / 0 | — / 13 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part07_Files.pdf | — / 10 | — / 0 | — / 6 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | — / 24 | — / 0 | — / 7 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | — / 12 | — / 0 | — / 4 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | — / 14 | — / 0 | — / 4 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | — / 6 | — / 0 | — / 2 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | — / 14 | — / 0 | — / 51 | — / 0 | — / 0 | — | — | — | — |
| USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | — / 22 | — / 0 | — / 10 | — / 0 | — / 0 | — | — | — | — |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | — / 8 | — / 0 | — / 0 | — / 0 | — / 0 | — | — | — | — |
| army-tm-3-34-46-electrical-systems.pdf | — / 268 | — / 0 | — / 43 | — / 0 | — / 0 | — | — | — | — |
| cpsc-5123-portable-generator-hazards.pdf | — / 1 | — / 0 | — / 1 | — / 0 | — / 0 | — | — | — | — |

## Four documents with the most replacement characters in the old cache

FTS4 simple stores each glued run in one token. The prefix-loss estimate counts post-separator letter-group occurrences that cannot match their containing token by the prefix search in TextUtil. Distinct terms with no matching token prefix anywhere in that extraction appear in the last column. This estimate uses document text and does not model device chunk boundaries.

| Source | Old PC U+FFFD | PdfBox U+FFFD | Old PC hidden occurrences / distinct | PdfBox hidden occurrences / distinct | Distinct absent even as document token prefixes (PC / PdfBox) |
| --- | ---: | ---: | ---: | ---: | ---: |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 16739 | 16742 | 166 / 39 | 165 / 38 | 1 / 1 |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 6877 | 0 | 62 / 14 | 62 / 14 | 0 / 0 |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 3521 | 616 | 94 / 4 | 96 / 5 | 1 / 1 |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 3297 | 3651 | 2410 / 399 | 2633 / 393 | 181 / 131 |

A replacement-run count covers U+FFFD characters in consecutive groups of four or more. The U+FFFD-only prefix-loss estimate also counts a letter group after leading U+FFFD when its full spelling cannot match the token containing it.

| Source | U+FFFD in long runs (PC / PdfBox) | Hidden word occurrences after U+FFFD (PC / PdfBox) |
| --- | ---: | ---: |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 3521 / 616 | 0 / 0 |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 0 / 0 | 3152 / 3469 |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 16739 / 16742 | 0 / 0 |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 6877 / 0 | 0 / 0 |

| Source | PdfBox characters between letter groups |
| --- | --- |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | U+2019 RIGHT SINGLE QUOTATION MARK (107), U+2014 EM DASH (61) |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | U+2019 RIGHT SINGLE QUOTATION MARK (49), U+2014 EM DASH (13) |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | U+2019 RIGHT SINGLE QUOTATION MARK (93), U+00A0 NO-BREAK SPACE (2), U+2013 EN DASH (1) |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | U+FFFD REPLACEMENT CHARACTER (2424), U+2014 EM DASH (176), U+2013 EN DASH (30), U+2019 RIGHT SINGLE QUOTATION MARK (21) |

## Anchor parity

Exact matching uses the case-insensitive, whitespace-collapsed comparison in KitRetrievalEvalTest. A document-level match can span page breaks. Nearest excerpts are approximate alignments within the expected source. Anchor presence measures extraction coverage.

| Corpus | Present / expected | Cross-page matches | Cases without an anchor |
| --- | ---: | ---: | ---: |
| kit-coverage-v1.json | 56 / 59 | 0 | 8 |
| kit-coverage-v1-holdout.json | 38 / 38 | 0 | 6 |
| kit-questions.json | 44 / 44 | 0 | 8 |

| Corpus | Case | Source | Expected phrase | Nearest extracted text |
| --- | --- | --- | --- | --- |
| kit-coverage-v1.json | kc045 | FEMA-Are-You-Ready-P-2064-2020.pdf | Six inches of moving water may be enough | p12, 67%: Six inches aware that snakes and other animals may of moving water may be enough |
| kit-coverage-v1.json | kc195 | Idaho-Moose-Sheep-Goat-2025-2026.pdf | harvest more than one Rocky Mountain and one California bighorn sheep | p33, 85%: harvest more than one Rocky downslope to the river. Mountain and one California bighorn sheep |
| kit-coverage-v1.json | kc255 | Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | primary use is external, not recommended for internal use | p40, 68%: primary use is external, not recommended for Transplant viability: Can be transplanted, but timing internal use |

## Open questions

The canning result warrants a device check of any proposed normalization change. The open question is where replacement characters can be treated as word boundaries without changing how table entries are associated. The three tuning anchors need corpus review against the extracted reading order.
