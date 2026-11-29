# Per-PDF stream-order proposal

The proposed `tools/pdftext/override.json` contains **five exact filenames**. Keep positional sorting as the default. Stream order separates the two verified cross-drug examples, but the same affected PDFs have counterexamples elsewhere that make a whole-file switch unsafe to propose from host evidence.

## Proposed overrides

| Source | Reason to prefer stream order | Remaining layout difference |
| --- | --- | --- |
| DOE Residential Renewable Energy 2022 | Both pages reviewed. The p2 solar and wind sections are separate and wind cost returns under its own heading. The 999-word and numeric multisets match. | The footer remains at page end and the source's existing wind-quantity typography persists. |
| FEMA Are You Ready 2020 | Page starts and ends reviewed across 36 pages. Stream order restores `kc045` on p12 and separates the previously documented p13–15 proximity errors. Splice flags go from 18 to zero, and the numeric multiset matches. | Ready.gov/page labels move to the beginning on 33 pages as standalone text. Thirteen words are missing and nine extra under the lexical comparison, including different compound splits and joins. |
| USDA Historic Beef Processing 1973 | The corned-beef subject and the adjacent dried-beef smoking clause stay separate on p32. Splice flags go from 19 to zero, both tested anchors and the numeric multiset hold. | The p16 figure label moves. Captions on pp19–20 change order while each figure number stays attached to its caption. This is a reading-order proposal for that historical source and edition. |
| USFS One Moving Part, Part 01 Intro | Both pages reviewed. Two splice flags disappear and every word and number in the multiset is retained. Figure 1–1 keeps its label and caption. | The chapter footer moves as an independent line and the figure caption changes position. |
| USFS One Moving Part, Part 10 Hanging an Ax | All 14 pages reviewed for caption IDs and associated labels. Nine splice flags disappear, the word and numeric multisets match, and figure identifiers and captions retain their association through Fig. 10–19. | The p13 caption moves nearer its own reference. The chapter footer moves ahead of the separately emitted page number. |

The JSON is a proposal for Claude's review. The SHA-256 table identifies exactly which source artifacts were measured.

## High-priority holdouts

- **JTS Airway p28.** The measured cross-drug proximity increases from two lines to three, which clears the original page-level PAIR window. On p10, stream order collects four YES labels and four NO labels ahead of their decision conditions. On pp16–18, structured form words such as `pain`, `respiratory`, and `gastrointestinal` fragment or lose their full searchable form.
- **JTS Traumatic Brain Injury p20.** The traced value moves from one line to nine lines away from the unrelated medication name. The measured scalar-only window also clears. On p3, stream order puts both table captions before the Glasgow Coma Scale header and values. In the positional extract, Table 1's values precede the Table 2 caption. The p20 column headers also remain detached from their later values in stream order.
- **Army TCCC and other JTS CPGs.** TCCC p16 removes sentence splicing and still runs the two phases together as adjacent headings above both lists. JTS Analgesia fragments searchable drug labels on pp11–13. JTS Prolonged Casualty Care p47 loses the four traced role labels from the narrative line. JTS Drowning p20 separates a figure's panel text from its caption. JTS Snakebite retains a stream splice flag and changes 447 word occurrences under the multiset comparison.
- **WHO/ICRC Basic Emergency Care.** Stream order separates the weight/volume rows from the clinical-condition table on p232. On p231, both modes extract breathing-panel material visible only on p230. Poppler confirms a separate eight-column table on p231 (printed 223). Stream order merges two of its heading labels and emits one linked body cell 61 lines later. Seven of eight traceable BEC table relations on affected pages are separated under the structure screen.
- **JTS Sepsis.** Its splice flags drop from three to zero with unchanged word counts and an unchanged anchor. On p5 a warning moves below the criteria it qualifies. On p25 the warning moves below References.
- **SOF Medical Handbook and HHS Ship’s Medicine Chest.** Stream order turns the SOF p406 vitamin/mineral table from 42 lines into 1,604 glyph-fragmented lines. HHS p246 retains a new stream splice and fronts a table footer. The separately shipped HHS trim requires its own artifact comparison.
- **Other large or structured works.** Idaho Moose–Sheep–Goat restores `kc195`, but p49 splits fee/status cells and moves two unavailable-value cells below the next section. Special Forest Products restores `kc255`, but p7 moves the Introduction heading and multiple pages fragment a running label. NOAA's cloud chart changes the order of cloud labels, and the NIST SI chart moves measured chart-head text below unrelated labels. Seed Saving p9 merges a printed page number and the heading.

For the two clinical PAIR examples, these comparisons support a narrower page or region review that keeps table labels and values together. The full app retrieval and checked-answer path is untested.

## What was measured

The host comparison covers all **118 PDFs and 16,085 physical pages** with the two pinned PdfBox-Android 2.0.27.0 caches and Xpdf 4.06 layout. Positional extraction flags 640 pages and stream order flags 17 under the earlier column-splice rule. Across the three eval sets, the exact phrase count changes from **138/141 to 141/141**, with the three recovered anchors located in PDFs. The other plain-text anchors are unchanged.

Per-page word and number multisets reveal split, merged, extra, and missing fragments as well as possible glyph losses. Across the kit, 16,542 lexical occurrences are missing and 36,142 are extra in stream order. The numeric comparison found 1,583 missing and 1,951 extra number occurrences. These are text differences. Source review determines whether an actual value or label changed.

The independent structure screen uses explicit spatial cells from Xpdf. It traces a labeled row with at least three cells only when both the text label and the value resolve uniquely to lines in each output. It flags a value when its label moves from the same or adjacent nonblank line to more than two lines away. Of 1,528 traceable row pairs on changed pages, 142 separate under that rule. It also records 4,455 isolated footer labels that move from the last quarter of the extract to the first quarter and 612 unique illustrated or table captions that move by at least 45% of the nonblank-line sequence. Marginal shifts and row candidates are review signals. Unmatched, repeated, vertical, or multi-line labels can evade the screen, as the clinical holdouts show.

## Reproduce and verify

Reuse the three data directories prepared by `column-order-1` and the independently exported Xpdf layouts. The output contains one row per PDF page, one row per document, and traceable structure changes with both positions. Three focused tests passed. Complete host execution was tested against the shared caches. App compilation, launch, and on-device correctness remain untested.

```powershell
$t = 'C:\Users\owner\AppData\Local\Temp'
python -B tools/pdftext/stream_review.py --stream (Join-Path $t bastion-column-order-stream) --layout (Join-Path $t Bastion-LaneC-column-layout-1) --column-audit (Join-Path $t bastion-column-order-audit) --comparison (Join-Path $t bastion-column-order-comparison) --output (Join-Path $t bastion-stream-override-review)
python -B -m unittest discover -s tools/pdftext -p test_stream_review.py -v
```

## Provenance of proposed PDFs

| Filename | SHA-256 |
| --- | --- |
| DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | 755756b0209f14ab451f454277f830a920509e4e253c581faa06616b6bdf51c0 |
| FEMA-Are-You-Ready-P-2064-2020.pdf | 3873f8ae7528389adacab72259c37b9ae3c507bd3ae23783122e06586560040c |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | e62448bd7ff34563a945da80885cdc938de8f51c2bca9fe333514426d02ba521 |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | 110df40c1465ab963c1dde76dd4d76f553bbfce4bfb1d145403360413c2e4a52 |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | 6cad48b23e5f3e6c8d1a9208a150b4a236a413986e7a3e06dbcc24cb4eb57e8c |

## Per-file decision

Word and number columns list missing / extra in stream order. Structural columns count separated rows, advanced footer labels, and displaced captions. Zero denotes no finding by that detector. A dash in the recovered-anchor column means the tested phrase set had no new exact match.

| File | Pages | Splices positional / stream | Words missing / extra | Numbers missing / extra | Rows / footers / captions | Recovered | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | 64 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| Army-ATP-3-50.21-Survival-2018.pdf | 228 | 5 / 0 | 2 / 1 | 0 / 0 | 0 / 0 / 2 | – | Hold. Caption or margin placement changes; review required. |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | 254 | 1 / 0 | 4 / 4 | 0 / 0 | 2 / 0 / 1 | – | Hold. Clinical phase headings and lists remain merged. |
| Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | 142 | 3 / 0 | 98 / 54 | 0 / 0 | 3 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | 182 | 0 / 0 | 6 / 3 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 174 | 2 / 0 | 6 / 3 | 0 / 0 | 0 / 0 / 0 | – | Hold. Field-sanitation values separate from a wrapped label on p52. |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | 206 | 0 / 0 | 158 / 351 | 25 / 50 | 2 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 245 | 1 / 0 | 2 / 1 | 0 / 0 | 6 / 180 / 7 | – | Hold. Traceable row separation needs a source check. |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | 240 | 1 / 0 | 13 / 35 | 2 / 1 | 2 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | 81 | 1 / 0 | 14 / 21 | 0 / 0 | 0 / 63 / 1 | – | Hold. Caption or margin placement changes; review required. |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | 144 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 4 | – | Hold. Caption or margin placement changes; review required. |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | 202 | 3 / 0 | 6 / 27 | 0 / 0 | 0 / 1 / 3 | – | Hold. Caption or margin placement changes; review required. |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf | 58 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 45 / 1 | – | Keep default. No measured splice or anchor improvement. |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | 136 | 1 / 0 | 0 / 0 | 0 / 0 | 2 / 0 / 4 | – | Hold. Traceable row separation needs a source check. |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 380 | 0 / 0 | 94 / 32 | 0 / 0 | 6 / 0 / 13 | – | Keep default. No measured splice or anchor improvement. |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | 48 | 0 / 0 | 0 / 0 | 0 / 0 | 7 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| army-tm-3-34-46-electrical-systems.pdf | 268 | 0 / 0 | 107 / 55 | 43 / 11 | 17 / 0 / 16 | – | Keep default. No measured splice or anchor improvement. |
| ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | 14 | 0 / 0 | 10 / 5 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| ATAK-CIV-User-Guide-v5.5-2025.pdf | 92 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| CDC-Make-Water-Safe-During-an-Emergency-2024.pdf | 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 156 | 0 / 0 | 62 / 288 | 15 / 4 | 0 / 0 / 1 | – | Keep default. No measured splice or anchor improvement. |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 192 | 0 / 0 | 39 / 28 | 12 / 6 | 2 / 166 / 5 | – | Keep default. No measured splice or anchor improvement. |
| cpsc-5123-portable-generator-hazards.pdf | 1 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | 2 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Proposed, source spot checks above. |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | 1 | 1 / 0 | 4 / 2 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | 24 | 15 / 0 | 81 / 48 | 0 / 0 | 0 / 7 / 0 | – | Hold. Prose flags drop; water text still fuses at a wrap and needs source review. |
| FDA-Potassium-Iodide-Guidance-2001.pdf | 15 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 12 / 0 | – | Keep default. No measured splice or anchor improvement. |
| FDA-Potassium-Iodide-QA-2002.pdf | 9 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 5 / 0 | – | Keep default. No measured splice or anchor improvement. |
| FEMA-Are-You-Ready-P-2064-2020.pdf | 36 | 18 / 0 | 13 / 9 | 0 / 0 | 0 / 0 / 0 | kc045 | Proposed, source spot checks above. |
| FEMA-National-Incident-Management-System-Third-Edition-2017.pdf | 133 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 123 / 0 | – | Keep default. No measured splice or anchor improvement. |
| FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | 105 | 1 / 0 | 4 / 2 | 0 / 0 | 0 / 92 / 0 | – | Hold. Caption or margin placement changes; review required. |
| FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf | 258 | 5 / 0 | 2 / 1 | 2 / 1 | 1 / 236 / 5 | – | Hold. Traceable row separation needs a source check. |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | 91 | 1 / 0 | 132 / 359 | 12 / 34 | 0 / 0 / 0 | – | Hold. The numeric multiset changes. |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 255 | 1 / 1 | 1560 / 1048 | 48 / 32 | 2 / 0 / 0 | – | Hold. Stream flags do not improve. |
| GPO-Constitution-Annotated-2022.pdf | 2780 | 1 / 0 | 16 / 41 | 1 / 2 | 0 / 0 / 0 | – | Hold. The numeric multiset changes. |
| GPO-Constitution-Annotated-2024-Supplement.pdf | 482 | 1 / 0 | 13 / 8 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 410 | 17 / 1 | 23 / 14 | 0 / 0 | 0 / 189 / 0 | – | Hold. New stream flag at p246; separate trim artifact. |
| Idaho-Big-Game-Seasons-Rules-2026.pdf | 125 | 50 / 0 | 3569 / 10458 | 362 / 763 | 11 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| Idaho-Fishing-Seasons-Rules-2025-2027.pdf | 80 | 26 / 0 | 734 / 1630 | 41 / 76 | 0 / 0 / 0 | – | Hold. The numeric multiset changes. |
| Idaho-Migratory-Game-Bird-2026-2027.pdf | 36 | 18 / 0 | 211 / 347 | 0 / 0 | 12 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| Idaho-Moose-Sheep-Goat-2025-2026.pdf | 52 | 24 / 0 | 103 / 173 | 12 / 5 | 9 / 0 / 0 | kc195 | Hold. Price/status cells detach from their section. |
| Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | 55 | 22 / 0 | 390 / 651 | 10 / 14 | 13 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | 32 | 1 / 0 | 18 / 46 | 0 / 0 | 0 / 0 / 0 | – | Hold. Clinical flowchart branches and form labels separate. |
| JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf | 24 | 0 / 0 | 2 / 1 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | 19 | 2 / 0 | 26 / 118 | 0 / 0 | 0 / 0 / 0 | – | Hold. Searchable drug labels fragment. |
| JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | 20 | 0 / 0 | 4 / 2 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | 13 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | 29 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 2 | – | Hold. Figure panel labels detach. |
| JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf | 41 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf | 9 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | 20 | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | 29 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf | 33 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | 29 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf | 41 | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | 75 | 3 / 0 | 8 / 4 | 0 / 0 | 4 / 0 / 0 | – | Hold. Structured skill-role labels shift. |
| JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | 26 | 3 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | Hold. The warning callout moves away from the criteria and below References. |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | 136 | 6 / 1 | 114 / 333 | 0 / 0 | 0 / 0 / 0 | – | Hold. Residual splice flag and label fragmentation. |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | 21 | 0 / 0 | 4 / 3 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | 23 | 4 / 0 | 2 / 2 | 0 / 0 | 0 / 0 / 0 | – | Hold. Table 1 header and values move after both captions. |
| JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | 25 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 338 | 0 / 0 | 14 / 7 | 0 / 0 | 0 / 265 / 0 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | 317 | 0 / 0 | 8 / 4 | 0 / 0 | 0 / 246 / 44 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | 252 | 0 / 0 | 22 / 23 | 2 / 1 | 0 / 212 / 57 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 188 | 0 / 0 | 6 / 3 | 0 / 0 | 0 / 163 / 37 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | 364 | 0 / 0 | 22 / 11 | 0 / 0 | 0 / 319 / 82 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 356 | 0 / 0 | 10 / 5 | 0 / 0 | 0 / 299 / 59 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 349 | 0 / 0 | 55 / 27 | 0 / 0 | 0 / 311 / 80 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 259 | 0 / 0 | 6 / 3 | 0 / 0 | 0 / 228 / 55 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 154 | 1 / 0 | 0 / 0 | 0 / 0 | 2 / 143 / 30 | – | Hold. Traceable row separation needs a source check. |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 92 | 0 / 0 | 1 / 2 | 0 / 0 | 0 / 85 / 0 | – | Keep default. No measured splice or anchor improvement. |
| Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | 275 | 0 / 0 | 32 / 16 | 0 / 0 | 0 / 238 / 41 | – | Keep default. No measured splice or anchor improvement. |
| NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | 3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| NIST-SP-811-Guide-to-SI-2008.pdf | 90 | 2 / 2 | 147 / 88 | 12 / 5 | 0 / 67 / 0 | – | Hold. Units chart moves its heading below category labels. |
| NOAA-NWS-Cloudwise-Cloud-Chart.pdf | 2 | 2 / 0 | 23 / 40 | 0 / 0 | 0 / 0 / 0 | – | Hold. Cloud diagram labels reorder. |
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | 172 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 10 | – | Keep default. No measured splice or anchor improvement. |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | 140 | 1 / 0 | 58 / 73 | 0 / 0 | 6 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 290 | 165 / 4 | 454 / 423 | 36 / 32 | 11 / 1 / 0 | – | Hold. Traceable row separation needs a source check. |
| Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf | 106 | 0 / 0 | 24 / 12 | 0 / 0 | 0 / 0 / 1 | – | Keep default. No measured splice or anchor improvement. |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | 153 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 68 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 2 | – | Keep default. No measured splice or anchor improvement. |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 173 | 0 / 0 | 6 / 3 | 0 / 0 | 0 / 0 / 2 | – | Keep default. No measured splice or anchor improvement. |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 177 | 76 / 0 | 844 / 915 | 0 / 0 | 0 / 127 / 1 | kc255 | Hold. Heading/label fragmentation and large word deltas. |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 723 | 15 / 8 | 2264 / 7698 | 154 / 314 | 0 / 313 / 39 | – | Hold. Vitamin/mineral table fragments into glyph runs. |
| UF-IFAS-ENH1383-Seed-Saving-2024.pdf | 10 | 6 / 0 | 55 / 36 | 0 / 0 | 0 / 0 / 0 | – | Hold. Printed page label merges into the table heading. |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | 8 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | 268 | 0 / 0 | 1637 / 5643 | 150 / 344 | 4 / 1 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USCG-Boaters-Guide-Federal-Requirements-2023.pdf | 49 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 47 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USCG-Emergency-Radio-Procedures-Placard.pdf | 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | 142 | 0 / 0 | 10 / 4 | 0 / 0 | 0 / 2 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | 95 | 0 / 0 | 10 / 4 | 0 / 0 | 0 / 1 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | 44 | 0 / 0 | 10 / 4 | 0 / 0 | 0 / 1 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 193 | 0 / 0 | 2472 / 3787 | 629 / 245 | 4 / 119 / 0 | – | Hold. Large text deltas without measured splice improvement. |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | 32 | 0 / 0 | 17 / 13 | 2 / 1 | 2 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 17 | 8 / 0 | 65 / 41 | 0 / 0 | 0 / 0 / 0 | – | Hold. Prose improves; sparse graphic and caption scope requires review. |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 25 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 34 | 19 / 0 | 23 / 31 | 0 / 0 | 0 / 0 / 1 | – | Proposed, source spot checks above. |
| USFS-One-Moving-Part-2020-Chapter-11a.pdf | 28 | 17 / 0 | 21 / 37 | 3 / 3 | 0 / 0 / 1 | – | Hold. The numeric multiset changes. |
| USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf | 3 | 0 / 0 | 8 / 29 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | 2 | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 1 | – | Proposed, source spot checks above. |
| USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | 2 | 2 / 0 | 1 / 2 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| USFS-One-Moving-Part-2020-Part04_Anatomy.pdf | 2 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| USFS-One-Moving-Part-2020-Part05_Types.pdf | 24 | 9 / 0 | 3 / 6 | 0 / 0 | 0 / 0 / 1 | – | Hold. Caption or margin placement changes; review required. |
| USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | 18 | 13 / 0 | 11 / 24 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| USFS-One-Moving-Part-2020-Part07_Files.pdf | 10 | 4 / 0 | 8 / 7 | 0 / 0 | 0 / 0 / 2 | – | Hold. Caption or margin placement changes; review required. |
| USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | 24 | 14 / 0 | 6 / 4 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | 12 | 4 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | 14 | 9 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 1 | – | Proposed, source spot checks above. |
| USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | 6 | 4 / 0 | 1 / 2 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | 14 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 | – | Hold. Splices improve; value-to-label coverage is insufficient for a whole-file change. |
| USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | 22 | 2 / 0 | 39 / 166 | 1 / 2 | 0 / 0 / 0 | – | Hold. The numeric multiset changes. |
| USGS-Topographic-Map-Symbols.pdf | 4 | 1 / 0 | 36 / 18 | 0 / 0 | 2 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| USGS-US-Topo-Map-Symbols.pdf | 4 | 0 / 0 | 45 / 48 | 2 / 1 | 1 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 240 | 15 / 0 | 376 / 653 | 7 / 4 | 7 / 148 / 0 | – | Hold. Off-page material duplicates on p231 and the visible table loses heading-to-body adjacency. |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 492 | 1 / 0 | 22 / 12 | 0 / 0 | 1 / 0 / 0 | – | Hold. Traceable row separation needs a source check. |
| WHO-Model-List-Essential-Medicines-24th-2025.pdf | 74 | 0 / 0 | 7 / 5 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
| Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | 28 | 0 / 0 | 9 / 5 | 0 / 0 | 0 / 0 / 0 | – | Keep default. No measured splice or anchor improvement. |
