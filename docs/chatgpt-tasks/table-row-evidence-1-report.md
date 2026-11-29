# Printed table row and cell evidence

The evidence directory contains 77 CSVs, 3,364 records and 120 distinct physical source pages. The eight priority CSVs cover the JTS Analgesia appendices, WHO/ICRC medication tables, JTS PCC Table 10, WHO obstetrics S-11 and S-13, and ATP 4-02.83 Table A-1. The index below maps each CSV to its source pages.

## Records and coordinates

Each CSV holds one identified table or image panel. The schema is pdf_file, physical_page, table, row_id, row_label, column_header, cell_text, x_min_pt, y_min_pt, x_max_pt, y_max_pt, box_kind, status. Pages are one-based physical PDF pages. Coordinates are PDF points from the upper-left corner of the displayed source page, including when the cell text runs sideways. They refer to the original editions pinned below.

A glyph box encloses the visible source glyphs in a cell. A cell box uses the printed cell's frame or the measured limits of a bounded visual cell. An image box indicates an embedded image or the verified region of a printed image panel. Empty cells without a discrete source box have blank coordinates. Read the text columns as text when importing the CSVs into a spreadsheet, including number ranges and line breaks.

Body rows have verified, blank or ambiguous status. Captions, printed headers and table context have header status when text and attribution are clear. A cross-page row can share an ID across pages. Intersecting partial rules and merged cells determine ownership before text is attributed. A numeric line can share a row ID with text that starts or ends on another physical page. Some tables have printed blank headings or use color bars without a text heading.

## Source details that affect curation

- JTS Analgesia p13 puts five drug labels together under the extracted footer. The source geometry recovers their separate rows. JTS Airway and TBI likewise retain the printed row and column ownership where the phone text joins adjacent phrases.
- The FDA KI table has individually scoped vertical merges. The 130 mg and 65 mg cells are each recorded once with their actual scope. The source raster resolves the equality bar in the thresholds. WHO obstetrics S-21's first regimen visibly straddles printed headings without a clear route association. Both visible cells retain ambiguous status.
- All 56 high/low dose badges in JTS Snakebite p106–112 were read separately from the source images and matched again to the full-page renders. Three reference-only rows remain text. The image-only i-STAT table, Lund & Browder worksheet, and AFRRI Tables 1–8 were transcribed using the rendered grids. Diagonal bands, adjacency diagrams and uncertain glyphs have review flags.
- USDA p93 retains the printed process-time character in its weighted-gauge grid. The seven tomato schedules keep the merged jar/style label in the original group. The p57 Apple Butter export follows the visible table on that page.
- The regional-anesthesia image CSVs cover the dose-bearing fields. Adjacent graphic areas, the p16 ultrasound labels outside the volume cells, and the unclearly bounded parts of the image panels remain partial. The SOF depth/time profiles and identified algorithm diagrams use graphical relationships outside the row/column schema. No separate CSV reconstructs those.
- The USAMRIID p229 export covers the generic oseltamivir example. The named Army TCCC p215 nerve-agent workflow and the operational wording in the JTS PCC triage key were omitted. The latter has an ambiguous record with an empty cell. That flag requires source review before any use.
- The HHS evidence covers the original assessment grid on pp245, 246 and 248, including its historical source wording. The trim verification establishes which page appears in the derivative. Boundary-spanning tables include their examined pages, and the inventory identifies examples that represent only one part of a longer source section.

## Verification

- **Tested on the host.** Xpdf 4.06 table/layout text provided an independent reading check. Local PDFium through pypdfium2 supplied native character coordinates and image-object bounds. Poppler and PDFium renders corroborated rulings, row ownership, clipping, superscripts, and visible positions where fonts have faulty Unicode maps. Wrapped source text and printed spelling were preserved where the source layout resolved them. Printed symbols such as inequality signs, customary bullets and discretionary hyphens used the visible raster where glyph mappings disagreed.
- **Tested across all artifacts.** The CSV parser verified the schema, page validity, bounds, finite coordinates, one table per file, valid status, blank-vs-text consistency and absence of duplicate boxes within a row and page. Twenty-one content checks covered specific table value owners, the FDA comparator glyph, Snakebite badge presence and all seven canning tables. Primary source cells were also checked for glyph allocation against the rendered grids. The independent Snakebite pass assigned every one of the 56 numeric badges once.
- **Verification limit.** This is an evidence extraction from the printed editions. There are 30 ambiguous records for review. Independent visual transcription was used for raster-only or suspect fields. The whole-export automated checks verify structure and the tested anchors, with clinical adjudication outside this task. Android compile and runtime were outside scope.

## CSV index

Ambiguous counts include mixed-media records and cells with unresolved text, boundaries or attribution.

| Evidence CSV | Physical source pages | Records | Ambiguous |
| --- | --- | ---: | ---: |
| [afrri-1.csv](table-row-evidence-1/afrri-1.csv) | 3 | 18 | 6 |
| [afrri-2.csv](table-row-evidence-1/afrri-2.csv) | 12, 13 | 23 | 6 |
| [afrri-3.csv](table-row-evidence-1/afrri-3.csv) | 20 | 48 | 0 |
| [afrri-4.csv](table-row-evidence-1/afrri-4.csv) | 24 | 18 | 0 |
| [afrri-5.csv](table-row-evidence-1/afrri-5.csv) | 34, 35, 36 | 122 | 0 |
| [afrri-6.csv](table-row-evidence-1/afrri-6.csv) | 37, 38 | 32 | 0 |
| [afrri-7.csv](table-row-evidence-1/afrri-7.csv) | 39 | 12 | 0 |
| [afrri-8.csv](table-row-evidence-1/afrri-8.csv) | 60, 61 | 40 | 0 |
| [army-atp-4-25-12-3-2.csv](table-row-evidence-1/army-atp-4-25-12-3-2.csv) | 52 | 35 | 1 |
| [army-fm-7-22-11-2.csv](table-row-evidence-1/army-fm-7-22-11-2.csv) | 125 | 9 | 0 |
| [army-tb-507-5-2.csv](table-row-evidence-1/army-tb-507-5-2.csv) | 55 | 7 | 3 |
| [army-tb-507-5-3.csv](table-row-evidence-1/army-tb-507-5-3.csv) | 61 | 28 | 0 |
| [army-tb-508-4-1.csv](table-row-evidence-1/army-tb-508-4-1.csv) | 39 | 11 | 2 |
| [army-tb-508-5-1.csv](table-row-evidence-1/army-tb-508-5-1.csv) | 56, 57 | 20 | 0 |
| [army-tb-577-2-6.csv](table-row-evidence-1/army-tb-577-2-6.csv) | 29 | 42 | 0 |
| [army-tc-4-02-3-a-1.csv](table-row-evidence-1/army-tc-4-02-3-a-1.csv) | 35 | 24 | 0 |
| [army-tccc-7-1.csv](table-row-evidence-1/army-tccc-7-1.csv) | 98 | 25 | 0 |
| [atp-4-02-83-3-10.csv](table-row-evidence-1/atp-4-02-83-3-10.csv) | 60 | 46 | 0 |
| [atp-4-02-83-a-1.csv](table-row-evidence-1/atp-4-02-83-a-1.csv) | 93, 94, 95, 96, 97 | 353 | 0 |
| [fda-ki-risk-groups.csv](table-row-evidence-1/fda-ki-risk-groups.csv) | 9 | 29 | 0 |
| [fema-east-11.csv](table-row-evidence-1/fema-east-11.csv) | 96 | 40 | 0 |
| [hhs-app-b-assessment.csv](table-row-evidence-1/hhs-app-b-assessment.csv) | 245, 246, 248 | 47 | 0 |
| [jts-airway-app-i.csv](table-row-evidence-1/jts-airway-app-i.csv) | 28 | 14 | 0 |
| [jts-analgesia-app-a.csv](table-row-evidence-1/jts-analgesia-app-a.csv) | 8 | 35 | 0 |
| [jts-analgesia-app-c.csv](table-row-evidence-1/jts-analgesia-app-c.csv) | 10 | 33 | 0 |
| [jts-analgesia-app-d.csv](table-row-evidence-1/jts-analgesia-app-d.csv) | 11, 12, 13 | 67 | 0 |
| [jts-analgesia-app-e-recommendations.csv](table-row-evidence-1/jts-analgesia-app-e-recommendations.csv) | 14 | 2 | 0 |
| [jts-analgesia-app-e-ultrasound.csv](table-row-evidence-1/jts-analgesia-app-e-ultrasound.csv) | 16 | 6 | 1 |
| [jts-analgesia-app-e-worksheet.csv](table-row-evidence-1/jts-analgesia-app-e-worksheet.csv) | 15 | 5 | 0 |
| [jts-burn-lund-browder.csv](table-row-evidence-1/jts-burn-lund-browder.csv) | 13 | 205 | 1 |
| [jts-crush-app-b.csv](table-row-evidence-1/jts-crush-app-b.csv) | 10, 11 | 188 | 0 |
| [jts-drowning-2.csv](table-row-evidence-1/jts-drowning-2.csv) | 9 | 9 | 0 |
| [jts-hypothermia-2.csv](table-row-evidence-1/jts-hypothermia-2.csv) | 14 | 62 | 0 |
| [jts-infection-agent-selection.csv](table-row-evidence-1/jts-infection-agent-selection.csv) | 19, 20 | 57 | 0 |
| [jts-infection-role-1.csv](table-row-evidence-1/jts-infection-role-1.csv) | 16 | 9 | 0 |
| [jts-infection-roles-2-and-3.csv](table-row-evidence-1/jts-infection-roles-2-and-3.csv) | 17 | 10 | 0 |
| [jts-ocular-app-e.csv](table-row-evidence-1/jts-ocular-app-e.csv) | 26 | 27 | 0 |
| [jts-pcc-14.csv](table-row-evidence-1/jts-pcc-14.csv) | 40 | 13 | 0 |
| [jts-pcc-19.csv](table-row-evidence-1/jts-pcc-19.csv) | 47, 48, 49, 50 | 41 | 1 |
| [jts-pcc-21.csv](table-row-evidence-1/jts-pcc-21.csv) | 60 | 11 | 1 |
| [jts-pcc-9.csv](table-row-evidence-1/jts-pcc-9.csv) | 29 | 4 | 0 |
| [jts-pcc-table-10.csv](table-row-evidence-1/jts-pcc-table-10.csv) | 33, 34, 35, 36 | 117 | 0 |
| [jts-sepsis-istat.csv](table-row-evidence-1/jts-sepsis-istat.csv) | 18 | 116 | 2 |
| [jts-snakebite-antivenom-by-product.csv](table-row-evidence-1/jts-snakebite-antivenom-by-product.csv) | 106, 107, 108, 109, 110, 111, 112 | 291 | 0 |
| [jts-spider-app-c.csv](table-row-evidence-1/jts-spider-app-c.csv) | 17 | 53 | 0 |
| [jts-tbi-app-e.csv](table-row-evidence-1/jts-tbi-app-e.csv) | 20, 21 | 75 | 0 |
| [jts-wound-app-g.csv](table-row-evidence-1/jts-wound-app-g.csv) | 23 | 27 | 0 |
| [jts-wound-rabies.csv](table-row-evidence-1/jts-wound-rabies.csv) | 21 | 33 | 2 |
| [sof-3-4.csv](table-row-evidence-1/sof-3-4.csv) | 103 | 20 | 0 |
| [sof-5-8.csv](table-row-evidence-1/sof-5-8.csv) | 406, 407, 408 | 92 | 0 |
| [sof-5-9.csv](table-row-evidence-1/sof-5-9.csv) | 419, 420 | 19 | 0 |
| [sof-wind-chill.csv](table-row-evidence-1/sof-wind-chill.csv) | 637 | 138 | 0 |
| [usamriid-l-1-oseltamivir.csv](table-row-evidence-1/usamriid-l-1-oseltamivir.csv) | 229 | 10 | 0 |
| [usda-canning-89.csv](table-row-evidence-1/usda-canning-89.csv) | 89 | 17 | 0 |
| [usda-canning-90.csv](table-row-evidence-1/usda-canning-90.csv) | 90 | 17 | 0 |
| [usda-canning-91.csv](table-row-evidence-1/usda-canning-91.csv) | 91 | 17 | 0 |
| [usda-canning-92.csv](table-row-evidence-1/usda-canning-92.csv) | 92 | 17 | 0 |
| [usda-canning-93.csv](table-row-evidence-1/usda-canning-93.csv) | 93 | 17 | 0 |
| [usda-canning-94.csv](table-row-evidence-1/usda-canning-94.csv) | 94 | 17 | 0 |
| [usda-canning-95.csv](table-row-evidence-1/usda-canning-95.csv) | 95 | 17 | 0 |
| [usda-canning-apple-butter.csv](table-row-evidence-1/usda-canning-apple-butter.csv) | 57 | 16 | 2 |
| [who-bec-medications-quick-cards.csv](table-row-evidence-1/who-bec-medications-quick-cards.csv) | 235, 236 | 36 | 0 |
| [who-bec-medications.csv](table-row-evidence-1/who-bec-medications.csv) | 202, 203, 204, 205, 206 | 48 | 0 |
| [who-bec-shock-critical-actions.csv](table-row-evidence-1/who-bec-shock-critical-actions.csv) | 231 | 20 | 0 |
| [who-bec-weight-fluid.csv](table-row-evidence-1/who-bec-weight-fluid.csv) | 232 | 15 | 0 |
| [who-obstetrics-c-1.csv](table-row-evidence-1/who-obstetrics-c-1.csv) | 25, 26 | 25 | 0 |
| [who-obstetrics-c-8.csv](table-row-evidence-1/who-obstetrics-c-8.csv) | 102 | 19 | 0 |
| [who-obstetrics-s-11.csv](table-row-evidence-1/who-obstetrics-s-11.csv) | 176, 177 | 42 | 0 |
| [who-obstetrics-s-12.csv](table-row-evidence-1/who-obstetrics-s-12.csv) | 196, 197, 198 | 46 | 0 |
| [who-obstetrics-s-13.csv](table-row-evidence-1/who-obstetrics-s-13.csv) | 205 | 11 | 0 |
| [who-obstetrics-s-20.csv](table-row-evidence-1/who-obstetrics-s-20.csv) | 286, 287 | 43 | 0 |
| [who-obstetrics-s-21.csv](table-row-evidence-1/who-obstetrics-s-21.csv) | 291 | 12 | 2 |
| [who-obstetrics-s-22.csv](table-row-evidence-1/who-obstetrics-s-22.csv) | 294 | 22 | 0 |
| [who-obstetrics-s-23.csv](table-row-evidence-1/who-obstetrics-s-23.csv) | 299, 300 | 18 | 0 |
| [who-obstetrics-s-24.csv](table-row-evidence-1/who-obstetrics-s-24.csv) | 305 | 22 | 0 |
| [who-obstetrics-s-4.csv](table-row-evidence-1/who-obstetrics-s-4.csv) | 157 | 20 | 0 |
| [who-obstetrics-s-6.csv](table-row-evidence-1/who-obstetrics-s-6.csv) | 159 | 12 | 0 |

## Pinned source PDFs

| Original PDF | SHA-256 |
| --- | --- |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | de93b19854fa2213c1a193edd1e3d24e6b9a618cfe18619da7d755f87c217b94 |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | a4a0650f5bb14c1c7163b9b1e9f08bcc012fb3fe49ea4432f0ccaffb9af86542 |
| Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | 2e7c1ed711a7fc6a372e8992fc3852a10335d693aeadf3e0fd6324d9f3d3b2fc |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 2f51ec9f16984bd9a780cf14abd4d304d3e7f220f1f8e2a148eb360dff0b3f04 |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | fa298e5287117a0ca7080b950d1d8236b7e34b2a4a3435ce8058cdd4fa98b0b6 |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | 4324016869827d39034a4acf705ccdb8209822a9bce7629226db5b2b50e2342e |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | 7135b4e4824e4c0bd7da2eb5b5dc86586d09e744ddf1982b14f50d2d140e2b05 |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | c6545d275891af9b1204bcc4c6e924250e03579578fd29acc847bd0a66986df7 |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | e024b79ca8c638355eb70f33bb62bccc8070ab2d669bcfa9ad9e5c1ad9e43732 |
| FDA-Potassium-Iodide-Guidance-2001.pdf | fe764cea401b612c0c5d7e0274f8f7ad1cde5eaeede52b4286a93ed3ae653f59 |
| FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | e312a9e0c64b8e4cda0c12677695744abd254cfbdc45c10b14d290a7e7c1ee1f |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | c3395c1c01b93705d7b06c965c64b9d7c33fa99fd6161f0025a561bd115289cf |
| JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | a1e8ae0c8f538dfdd3e536828c2cc0a9f39c7d48e6b1220606b687b1e9c78524 |
| JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | e0fd67fba597ed7c86c3ec53b8b0e6ffa596e2381384600cb937d7362703249e |
| JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | 1d5d671c3550189af6037e75d624f7ffdd521113a2d898ed6f074c6478c3f768 |
| JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | 3b937201510e4a61d3acf30a5eaf77b752595c34136cd384c114d194342ebec4 |
| JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | 59801674365622ca48e16b307a89e3bac077e797d0879c8e6eaefa68e46e5c4d |
| JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | 8602150aa26f4e33e572e686883224596ccc58935f4af5d256d232a07dbe88f0 |
| JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | bf15cc798e3d91354db1ced0f91192d186a6f2327eff0d5cfb460a54f110833d |
| JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | c7ce80d075b166668baff85eb070e0049cec8e77d2ab4f3f6af126f083e57b7b |
| JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | f6f0c30b18e5697f8d1d3fc4ec7682272e2774e0393a6f7a7ff899f014f371a7 |
| JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | fad7aa643cf6f8ae739c532f546a1618280c1c92c335451475fac0095b9b40b8 |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | a4b8be2d4d7b558d3ccc544e9eb61f8c3897bffd3658c3ac503e7772895fd1a7 |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | 4b99fc9c76a7dd60f39434f51817c0d421edf5acb1f73ba035b7b79792771d14 |
| JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | 9ee64ac4a05d071cb9fae6dcae5a63528a6d1e8f93e47b407920f648edda453c |
| JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | aceed85cc5f53616ff181508e4778dcf27f0c257310cd510478b6d2e9c67686f |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 8af797930c9884a0824fa481a4a4721eb6cb056ae48b051130dab9169a6fd1f7 |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | 7a88d795aa46fb1c8d11f714659da3458166b888e6321fd7b766f4e0dbe90ac3 |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 82014af73d1d5283ed1a711f7d0940e72a7ea9a10d0c0c4551bc79a1f4092028 |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 51e5000a8f268d67f28a8206e7b8a35ba7877bec0b45e28084970b074e00043e |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | f472f20b1dd63f0fe5cddb20f43819d498184b58fe1d633474ab0818229a6b09 |
