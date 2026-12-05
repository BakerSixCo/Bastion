# Kit document import and low-text pages

The host audit projects **143 successful bulk imports out of 145 eligible files** on a clean library. All 27 Markdown and text files pass. The PDF gate passes 116 of 118. The two historical scans already excluded during kit-4 also fail a new pinned PdfBox-Android run.

| Source outside or below the PDF gate | Bytes | PDF pages | Letters/digits | Required |
| --- | ---: | ---: | ---: | ---: |
| Active kit, NCVEC Technician Question Pool diagrams | 278,003 | 3 | 126 | 139 |
| Active kit, USFS One Moving Part rear covers | 4,074,983 | 3 | 249 | 2,037 |
| Validation staging, EPA 1991 Manual of Individual and Non-Public Water Supply Systems | 8,717,968 | 196 | 0 | 4,358 |
| Validation staging, USDA AH335 Beekeeping in the United States | 664,143 | 10 | 0 | 332 |

The historical copies match the SHA-256 values in `kit-4-report.md`. They remain in Lane A's `.validation/household/` staging outside active `docs/`. I extracted temporary copies with the pinned AAR and confirmed that the caches contain only the physical page separators.

## Accepted documents with low-text pages

The passing PDFs contain 16,079 physical pages. **351 pages across 40 PDFs** have fewer than 20 letters or digits (2.18% of pages). Of those, 190 have a whitespace-only or empty extract, six have other extracted symbols without letters or digits, and 155 have 1–19 letters or digits. Every passing PDF has at least half its pages above our low-text threshold.

The 20-character cutoff is an audit convention for these page lists. The app's gate counts text at document level. Local Poppler renders confirmed several different reasons for low counts.

| Source and PDF page | Extracted letters/digits | Visual confirmation |
| --- | ---: | --- |
| GPO Constitution Annotated 2022 p2 | 0 | Blank page |
| Same PDF p43 | 12 | Introduction divider |
| CISA AUXFOG p58 | 9 | Sideways form with headings absent from the captured footer text |
| USFS One Moving Part, Part 15 Appendixes p11 | 0 | Labeled ax-sheath diagram with dimensions |
| Special Operations Forces Medical Handbook p345 | 10 | Rotated graph with labels beyond the extracted caption |
| Peace Corps Improved Food Drying p149 | 10 | Labeled compass diagram beyond the extracted step markers |

The rejected NCVEC diagram PDF visibly contains labeled circuit drawings. Its pages captured 39, 47, and 40 letters or digits. The rejected USFS rear-covers PDF begins with a photograph and credits. Its pages captured 37, 175, and 37. These are PDF gate outcomes. The companion images remain available in the original files.

## Method and reproduction

Code-reviewed `LibraryStore.kt:295–315,346–365,374–376,651–652` and `DocExtract.kt:26–59`. Bulk scanning reads eligible extensions directly under `docs/` and `docs/reference/`. The projection uses the 200 MiB bulk limit, PDF magic, the text binary check, and fresh content and memo state. The original cache passed PDF parsing for each active file. The PDF rule compares UTF-16 BMP letters and decimal digits to `max(20, bytes // 2000)`. The existing page normalization preserves these counts. Prior on-device records and external library contents can change what a specific rescan attempts. A newly processed rejection is memoized by filename and length and may appear in the bulk status summary.

Six Python tests and the complete 145-file scan passed. The pinned historical-scan run compiled with `javac -J-Xmx1g` and executed with `java -Xmx1g`. The current kit counts independently match the host extraction gate results from `pdftext-parity-1`. App compilation, launch, on-device imports, and reference retrieval remain untested.

```powershell
$kit = 'C:\Users\ccie5\StudioProjects\Bastion\tools\kit'
$out = Join-Path $env:TEMP bastion-import-reject-audit
python -B tools/pdftext/import_audit.py --kit $kit --output $out
python -B -m unittest discover -s tools/pdftext -p test_import_audit.py -v
```

The audit emits a per-file TSV and a per-page TSV with the exact character count and low-text classification.

### All low-text pages in accepted PDFs

Page numbers are one-based physical pages. Ranges are inclusive.

| PDF | Empty or whitespace | Symbols only | 1–19 letters/digits |
| --- | --- | --- | --- |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | – | – | 35–36, 38, 61, 63 |
| Army-ATP-3-50.21-Survival-2018.pdf | 227 | – | 228 |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | 253 | – | 254 |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | – | – | 182 |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 173 | – | 174 |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | 205 | – | 206 |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | – | – | 240 |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | – | – | 81 |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | – | – | 144 |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | 2, 4, 201 | – | 202 |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | 135 | – | 136 |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 379 | – | 380 |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | – | – | 48 |
| army-tm-3-34-46-electrical-systems.pdf | – | – | 268 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | – | – | 7, 28, 42, 58–59, 62, 66, 68–75, 81, 102, 106, 108, 116, 118, 138, 140, 144, 149–154, 156 |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | – | – | 181–187 |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | 22–24 | – | – |
| FDA-Potassium-Iodide-QA-2002.pdf | 4 | – | – |
| FEMA-Are-You-Ready-P-2064-2020.pdf | – | – | 2, 35 |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | 5, 13, 15, 19, 21, 31 | – | 3, 11, 67 |
| GPO-Constitution-Annotated-2022.pdf | 2, 10, 12, 30, 42, 44, 124, 126, 128, 138, 140, 152, 634, 878, 880, 1194, 1252, 1254, 1256, 1278, 1280, 1302, 1304, 1306, 1308, 1310, 1316, 1586, 1588, 1608, 1610, 1616, 1698, 1700, 1812, 1910, 1912, 1926, 1928, 1968, 1970, 1972, 1978, 1980, 1998, 2000, 2002, 2028, 2030, 2034, 2036, 2056, 2062, 2334, 2336, 2346, 2348, 2350, 2362, 2364, 2368, 2370, 2374, 2376, 2378, 2380, 2382, 2386, 2388, 2390, 2400, 2402, 2404, 2408, 2410, 2412, 2414, 2416, 2418, 2420, 2422, 2426, 2428, 2430, 2432, 2434, 2436, 2438, 2440, 2622, 2634, 2736 | – | 43, 125, 1277 |
| GPO-Constitution-Annotated-2024-Supplement.pdf | 2, 12, 16, 28, 30, 38, 40, 422, 482 | – | 39 |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 2, 8, 12, 18, 24, 68, 84, 130, 154, 168, 268, 304, 346 | – | 70, 86, 101, 118, 132, 156, 170, 200, 214, 226, 240, 256, 270, 288, 306, 326, 400 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 150, 154 | – | – |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 92 | – | – |
| NIST-SP-811-Guide-to-SI-2008.pdf | 2 | – | – |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 6, 20, 28, 64, 80, 87, 102, 120, 162, 204, 206, 216, 220, 224, 226, 230, 236, 244, 246, 248, 252, 272 | 4, 70, 218, 228, 232 | 8, 10, 36, 106, 112, 136, 144, 153, 167–168, 174, 180, 202, 208, 210, 212, 214, 222, 234, 238, 240, 242, 250, 254, 280 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | – | – | 149 |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 6 | – | 48, 86, 128 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 1, 723 | – | 49, 55, 91, 175, 345, 391, 445, 537, 633–634, 650–651, 722 |
| USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | 5, 19, 123 | – | – |
| USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | 5, 17 | – | – |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | 5, 13 | – | – |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | – | – | 13, 15, 53, 55, 85, 87, 111, 113, 132, 134, 147, 182, 184 |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 2 | – | – |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 2 | – | – |
| USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | – | – | 6 |
| USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | 11–17 | 18 | 20 |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 150, 224, 239 | – | 8, 18, 44, 82, 126, 148, 210 |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 2, 24, 144, 332, 466, 470, 489–491 | – | 12, 16, 20, 143, 331, 384, 422, 465, 469 |

## Per-file bulk import projection

| File | Kind | Bytes | Projected result | Letters/digits | Required | Pages | Empty | Symbols only | 1–19 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | PDF | 1,166,336 | Indexed | 79904 | 583 | 64 | 0 | 0 | 5 |
| Army-ATP-3-50.21-Survival-2018.pdf | PDF | 23,772,309 | Indexed | 377398 | 11886 | 228 | 1 | 0 | 1 |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | PDF | 12,665,561 | Indexed | 521416 | 6332 | 254 | 1 | 0 | 1 |
| Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | PDF | 1,880,347 | Indexed | 335790 | 940 | 142 | 0 | 0 | 0 |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | PDF | 3,688,306 | Indexed | 391044 | 1844 | 182 | 0 | 0 | 1 |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | PDF | 5,049,825 | Indexed | 329006 | 2524 | 174 | 1 | 0 | 1 |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | PDF | 6,063,028 | Indexed | 398412 | 3031 | 206 | 1 | 0 | 1 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | PDF | 23,583,528 | Indexed | 299434 | 11791 | 245 | 0 | 0 | 0 |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | PDF | 4,282,557 | Indexed | 507682 | 2141 | 240 | 0 | 0 | 1 |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | PDF | 2,596,231 | Indexed | 182579 | 1298 | 81 | 0 | 0 | 1 |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | PDF | 7,202,752 | Indexed | 224068 | 3601 | 144 | 0 | 0 | 1 |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | PDF | 1,890,594 | Indexed | 373947 | 945 | 202 | 3 | 0 | 1 |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf | PDF | 996,456 | Indexed | 77300 | 498 | 58 | 0 | 0 | 0 |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | PDF | 8,355,749 | Indexed | 179728 | 4177 | 136 | 1 | 0 | 1 |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | PDF | 37,297,223 | Indexed | 468708 | 18648 | 380 | 1 | 0 | 1 |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | PDF | 362,339 | Indexed | 73992 | 181 | 48 | 0 | 0 | 1 |
| army-tm-3-34-46-electrical-systems.pdf | PDF | 9,615,844 | Indexed | 360133 | 4807 | 268 | 0 | 0 | 1 |
| ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | PDF | 829,652 | Indexed | 11959 | 414 | 14 | 0 | 0 | 0 |
| ATAK-CIV-User-Guide-v5.5-2025.pdf | PDF | 4,198,740 | Indexed | 91127 | 2099 | 92 | 0 | 0 | 0 |
| CDC-Make-Water-Safe-During-an-Emergency-2024.pdf | PDF | 730,926 | Indexed | 1176 | 365 | 1 | 0 | 0 | 0 |
| CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | PDF | 141,092 | Indexed | 1270 | 70 | 1 | 0 | 0 | 0 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | PDF | 3,427,518 | Indexed | 76642 | 1713 | 156 | 0 | 0 | 31 |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | PDF | 6,735,362 | Indexed | 160811 | 3367 | 192 | 0 | 0 | 7 |
| cpsc-5123-portable-generator-hazards.pdf | PDF | 111,498 | Indexed | 3580 | 55 | 1 | 0 | 0 | 0 |
| DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | PDF | 1,220,875 | Indexed | 5034 | 610 | 2 | 0 | 0 | 0 |
| EPA-Burn-Wise-Best-Wood-Burning-Practices-Historic.md | TEXT | 4,221 | Indexed | – | – | – | – | – | – |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | PDF | 65,282 | Indexed | 1759 | 32 | 1 | 0 | 0 | 0 |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | PDF | 1,684,285 | Indexed | 33159 | 842 | 24 | 3 | 0 | 0 |
| EPA-Emergency-Disinfection-of-Drinking-Water-2026.md | TEXT | 6,789 | Indexed | – | – | – | – | – | – |
| FCC-47-CFR-Part-95-Personal-Radio-Services-2026.md | TEXT | 107,670 | Indexed | – | – | – | – | – | – |
| FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md | TEXT | 131,293 | Indexed | – | – | – | – | – | – |
| FCC-Consumer-Guide-Personal-Radio-Services.md | TEXT | 6,307 | Indexed | – | – | – | – | – | – |
| FCC-Personal-Radio-Services-Channels-2026.md | TEXT | 18,000 | Indexed | – | – | – | – | – | – |
| FDA-Insulin-Storage-Switching-Emergency.md | TEXT | 11,190 | Indexed | – | – | – | – | – | – |
| FDA-Potassium-Iodide-Guidance-2001.pdf | PDF | 40,894 | Indexed | 28015 | 20 | 15 | 0 | 0 | 0 |
| FDA-Potassium-Iodide-QA-2002.pdf | PDF | 164,973 | Indexed | 9498 | 82 | 9 | 1 | 0 | 0 |
| FDA-Safe-Drug-Use-After-Natural-Disaster.md | TEXT | 4,293 | Indexed | – | – | – | – | – | – |
| FEMA-Are-You-Ready-P-2064-2020.pdf | PDF | 4,233,522 | Indexed | 56713 | 2116 | 36 | 0 | 0 | 2 |
| FEMA-National-Incident-Management-System-Third-Edition-2017.pdf | PDF | 3,476,202 | Indexed | 231490 | 1738 | 133 | 0 | 0 | 0 |
| FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | PDF | 5,894,390 | Indexed | 159301 | 2947 | 105 | 0 | 0 | 0 |
| FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf | PDF | 16,470,095 | Indexed | 403671 | 8235 | 258 | 0 | 0 | 0 |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | PDF | 13,775,773 | Indexed | 82859 | 6887 | 91 | 6 | 0 | 3 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | PDF | 60,461,757 | Indexed | 225139 | 30230 | 255 | 0 | 0 | 0 |
| GPO-Constitution-Annotated-2022.pdf | PDF | 14,034,445 | Indexed | 8619694 | 7017 | 2780 | 92 | 0 | 3 |
| GPO-Constitution-Annotated-2024-Supplement.pdf | PDF | 5,642,051 | Indexed | 1416063 | 2821 | 482 | 9 | 0 | 1 |
| HHS-CHEMM-SALT-Triage-2026.md | TEXT | 5,485 | Indexed | – | – | – | – | – | – |
| HHS-CHEMM-START-Triage-2026.md | TEXT | 3,346 | Indexed | – | – | – | – | – | – |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | PDF | 2,999,399 | Indexed | 648707 | 1499 | 410 | 13 | 0 | 17 |
| Idaho-Big-Game-Seasons-Rules-2026.pdf | PDF | 5,936,258 | Indexed | 317189 | 2968 | 125 | 0 | 0 | 0 |
| Idaho-Fishing-Seasons-Rules-2025-2027.pdf | PDF | 7,727,536 | Indexed | 146093 | 3863 | 80 | 0 | 0 | 0 |
| Idaho-Legislature-Constitution.md | TEXT | 188,224 | Indexed | – | – | – | – | – | – |
| Idaho-Migratory-Game-Bird-2026-2027.pdf | PDF | 4,868,296 | Indexed | 79339 | 2434 | 36 | 0 | 0 | 0 |
| Idaho-Moose-Sheep-Goat-2025-2026.pdf | PDF | 4,471,647 | Indexed | 115013 | 2235 | 52 | 0 | 0 | 0 |
| Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | PDF | 8,460,526 | Indexed | 121111 | 4230 | 55 | 0 | 0 | 0 |
| JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | PDF | 2,006,311 | Indexed | 58863 | 1003 | 32 | 0 | 0 | 0 |
| JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf | PDF | 3,337,681 | Indexed | 45666 | 1668 | 24 | 0 | 0 | 0 |
| JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | PDF | 2,627,536 | Indexed | 37837 | 1313 | 19 | 0 | 0 | 0 |
| JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | PDF | 3,236,201 | Indexed | 29147 | 1618 | 20 | 0 | 0 | 0 |
| JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | PDF | 1,395,939 | Indexed | 22356 | 697 | 13 | 0 | 0 | 0 |
| JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | PDF | 2,042,139 | Indexed | 54114 | 1021 | 29 | 0 | 0 | 0 |
| JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf | PDF | 2,878,235 | Indexed | 50323 | 1439 | 41 | 0 | 0 | 0 |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf | PDF | 293,219 | Indexed | 18434 | 146 | 9 | 0 | 0 | 0 |
| JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | PDF | 1,355,521 | Indexed | 35724 | 677 | 20 | 0 | 0 | 0 |
| JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | PDF | 1,980,132 | Indexed | 49332 | 990 | 29 | 0 | 0 | 0 |
| JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf | PDF | 2,559,079 | Indexed | 58694 | 1279 | 33 | 0 | 0 | 0 |
| JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | PDF | 4,915,674 | Indexed | 51439 | 2457 | 29 | 0 | 0 | 0 |
| JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf | PDF | 3,948,349 | Indexed | 69464 | 1974 | 41 | 0 | 0 | 0 |
| JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | PDF | 1,642,638 | Indexed | 132807 | 821 | 75 | 0 | 0 | 0 |
| JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | PDF | 1,202,904 | Indexed | 49268 | 601 | 26 | 0 | 0 | 0 |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | PDF | 14,141,242 | Indexed | 220233 | 7070 | 136 | 0 | 0 | 0 |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | PDF | 1,222,524 | Indexed | 40653 | 611 | 21 | 0 | 0 | 0 |
| JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | PDF | 1,297,380 | Indexed | 53015 | 648 | 23 | 0 | 0 | 0 |
| JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | PDF | 2,681,476 | Indexed | 52022 | 1340 | 25 | 0 | 0 | 0 |
| NARA-Articles-of-Confederation-1777.md | TEXT | 21,233 | Indexed | – | – | – | – | – | – |
| NARA-Bill-of-Rights-1791.md | TEXT | 3,450 | Indexed | – | – | – | – | – | – |
| NARA-Declaration-of-Independence-1776.md | TEXT | 9,610 | Indexed | – | – | – | – | – | – |
| NARA-US-Constitution-1787.md | TEXT | 27,744 | Indexed | – | – | – | – | – | – |
| NARA-US-Constitution-Amendments-11-27.md | TEXT | 18,255 | Indexed | – | – | – | – | – | – |
| Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | PDF | 6,988,744 | Indexed | 287699 | 3494 | 338 | 0 | 0 | 0 |
| Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | PDF | 7,730,192 | Indexed | 267868 | 3865 | 317 | 0 | 0 | 0 |
| Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | PDF | 6,302,168 | Indexed | 224999 | 3151 | 252 | 0 | 0 | 0 |
| Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | PDF | 3,989,839 | Indexed | 193006 | 1994 | 188 | 0 | 0 | 0 |
| Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | PDF | 6,938,505 | Indexed | 372811 | 3469 | 364 | 0 | 0 | 0 |
| Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | PDF | 7,138,987 | Indexed | 398655 | 3569 | 356 | 0 | 0 | 0 |
| Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | PDF | 7,844,341 | Indexed | 368638 | 3922 | 349 | 0 | 0 | 0 |
| Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | PDF | 5,272,853 | Indexed | 299945 | 2636 | 259 | 0 | 0 | 0 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | PDF | 3,725,275 | Indexed | 151217 | 1862 | 154 | 2 | 0 | 0 |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | PDF | 558,651 | Indexed | 180371 | 279 | 92 | 1 | 0 | 0 |
| Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | PDF | 5,703,152 | Indexed | 313942 | 2851 | 275 | 0 | 0 | 0 |
| NCHFP-Drying.md | TEXT | 1,264 | Indexed | – | – | – | – | – | – |
| NCHFP-Fermenting.md | TEXT | 1,195 | Indexed | – | – | – | – | – | – |
| NCVEC-Technician-Question-Pool-2026-2030-Answers.md | TEXT | 63,066 | Indexed | – | – | – | – | – | – |
| NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | PDF | 278,003 | Rejected, sparse PDF text layer | 126 | 139 | 3 | 0 | 0 | 0 |
| NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | TEXT | 526,545 | Indexed | – | – | – | – | – | – |
| NIST-SP-811-Guide-to-SI-2008.pdf | PDF | 2,027,518 | Indexed | 169598 | 1013 | 90 | 1 | 0 | 0 |
| NOAA-NWS-Cloudwise-Cloud-Chart.pdf | PDF | 9,051,873 | Indexed | 8861 | 4525 | 2 | 0 | 0 | 0 |
| NOAA-Weather-Radio-Stations-US.md | TEXT | 862,692 | Indexed | – | – | – | – | – | – |
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | PDF | 30,650,584 | Indexed | 106737 | 15325 | 172 | 0 | 0 | 0 |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | PDF | 3,045,707 | Indexed | 105666 | 1522 | 140 | 0 | 0 | 0 |
| NWS-NOAA-Weather-Radio-SAME-Codes-2026.md | TEXT | 97,924 | Indexed | – | – | – | – | – | – |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | PDF | 34,721,298 | Indexed | 560643 | 17360 | 290 | 22 | 5 | 25 |
| Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf | PDF | 4,629,096 | Indexed | 145931 | 2314 | 106 | 0 | 0 | 0 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | PDF | 1,071,888 | Indexed | 216819 | 535 | 153 | 0 | 0 | 1 |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | PDF | 10,273,187 | Indexed | 87834 | 5136 | 68 | 0 | 0 | 0 |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | PDF | 8,053,695 | Indexed | 220974 | 4026 | 173 | 0 | 0 | 0 |
| PNNL-PV-Battery-Storage-for-Power-Outages-2021.md | TEXT | 10,697 | Indexed | – | – | – | – | – | – |
| reference/Meshtastic-User-Guide-2026-11.md | TEXT | 636,115 | Indexed | – | – | – | – | – | – |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | PDF | 19,128,907 | Indexed | 274365 | 9564 | 177 | 1 | 0 | 3 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | PDF | 39,435,808 | Indexed | 1528692 | 19717 | 723 | 2 | 0 | 13 |
| UF-IFAS-ENH1383-Seed-Saving-2024.pdf | PDF | 4,876,494 | Indexed | 25013 | 2438 | 10 | 0 | 0 | 0 |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | PDF | 98,029 | Indexed | 8758 | 49 | 8 | 0 | 0 | 0 |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | PDF | 4,482,834 | Indexed | 586925 | 2241 | 268 | 0 | 0 | 0 |
| USCG-Boaters-Guide-Federal-Requirements-2023.pdf | PDF | 2,545,583 | Indexed | 64908 | 1272 | 49 | 0 | 0 | 0 |
| USCG-Emergency-Radio-Procedures-Placard.pdf | PDF | 28,063 | Indexed | 971 | 20 | 1 | 0 | 0 | 0 |
| USCG-NAVCEN-Marine-VHF-Channels-2026.md | TEXT | 15,138 | Indexed | – | – | – | – | – | – |
| USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | PDF | 415,707 | Indexed | 291582 | 207 | 142 | 3 | 0 | 0 |
| USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | PDF | 281,843 | Indexed | 191493 | 140 | 95 | 2 | 0 | 0 |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | PDF | 165,892 | Indexed | 79308 | 82 | 44 | 2 | 0 | 0 |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | PDF | 17,320,124 | Indexed | 276503 | 8660 | 193 | 0 | 0 | 13 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | TEXT | 73,709 | Indexed | – | – | – | – | – | – |
| USDA-FSIS-Meat-Food-Safety-2026.md | TEXT | 28,796 | Indexed | – | – | – | – | – | – |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | PDF | 1,444,192 | Indexed | 73959 | 722 | 32 | 0 | 0 | 0 |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | PDF | 11,767,869 | Indexed | 20108 | 5883 | 17 | 0 | 0 | 0 |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | PDF | 1,024,811 | Indexed | 35544 | 512 | 25 | 1 | 0 | 0 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | PDF | 3,763,475 | Indexed | 31412 | 1881 | 34 | 1 | 0 | 0 |
| USFS-One-Moving-Part-2020-Chapter-11a.pdf | PDF | 8,493,128 | Indexed | 32233 | 4246 | 28 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf | PDF | 4,074,983 | Rejected, sparse PDF text layer | 249 | 2037 | 3 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | PDF | 348,245 | Indexed | 4632 | 174 | 2 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | PDF | 357,655 | Indexed | 3185 | 178 | 2 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part04_Anatomy.pdf | PDF | 664,643 | Indexed | 753 | 332 | 2 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part05_Types.pdf | PDF | 6,357,893 | Indexed | 23820 | 3178 | 24 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | PDF | 4,365,589 | Indexed | 18069 | 2182 | 18 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part07_Files.pdf | PDF | 2,439,015 | Indexed | 9566 | 1219 | 10 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | PDF | 6,309,243 | Indexed | 23589 | 3154 | 24 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | PDF | 2,837,148 | Indexed | 10214 | 1418 | 12 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | PDF | 3,846,589 | Indexed | 12885 | 1923 | 14 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | PDF | 1,767,432 | Indexed | 5155 | 883 | 6 | 0 | 0 | 0 |
| USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | PDF | 1,677,330 | Indexed | 12538 | 838 | 14 | 0 | 0 | 1 |
| USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | PDF | 3,815,317 | Indexed | 4202 | 1907 | 22 | 7 | 1 | 1 |
| USGS-Topographic-Map-Symbols.pdf | PDF | 2,197,818 | Indexed | 9170 | 1098 | 4 | 0 | 0 | 0 |
| USGS-US-Topo-Map-Symbols.pdf | PDF | 936,022 | Indexed | 6513 | 468 | 4 | 0 | 0 | 0 |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | PDF | 4,257,552 | Indexed | 327975 | 2128 | 240 | 3 | 0 | 7 |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | PDF | 5,110,597 | Indexed | 486208 | 2555 | 492 | 9 | 0 | 9 |
| WHO-Model-List-Essential-Medicines-24th-2025.pdf | PDF | 1,364,687 | Indexed | 111614 | 682 | 74 | 0 | 0 | 0 |
| Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | PDF | 977,504 | Indexed | 44797 | 488 | 28 | 0 | 0 | 0 |
