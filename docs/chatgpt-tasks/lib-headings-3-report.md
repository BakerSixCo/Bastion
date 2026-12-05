# lib-headings-3

Selection was the largest cause on the tuning split. After the repaired heading-boundary split, 53 of 62 different-heading misses had the expected leaf in the cached Docling headings or the PDF outline at or before the passage page. Nine lacked that leaf in both. The same check before the split found 69 selection misses and 12 detection misses among 81 different-heading misses.

The audit compares normalized leaf wording with the two sources independently. It also counts competing heading paths as different-heading misses. A heading match can be an earlier or repeated occurrence, so the availability check does not establish that the matching location is correct. An empty or unavailable cache contributes no model evidence. Printed heading evidence may still exist in the detection class. I found gold errors in unaligned anchors on the inspected USGS page. I did not confirm a gold error among the aligned different-heading misses.

## Change and tuning results

`headings.py` reads heading entries from the cached Docling body tree in document order. It prefers the model's heading position. Corroborating printed marks supply the source text and style, the outline checks ancestry, and explicit numbered headings can fill model gaps. Printed heading detection still runs on pages without usable model marks. Dot-leader contents entries and figure and table labels cannot overwrite body headings. The passage start comparison accounts for the difference between printed baselines and model box tops.

| Tuning outcome | Repaired split | Docling-first split |
| --- | ---: | ---: |
| Exact path | 16/156 (10.3%) | 23/156 (14.7%) |
| Aligned | 118/156 (75.6%) | 118/156 (75.6%) |
| Exact on aligned | 16/118 (13.6%) | 23/118 (19.5%) |
| Different heading, selection | 53 | 20 |
| Different heading, detection | 9 | 6 |
| Same leaf with a different ancestor | 30 | 58 |
| Same words with a convention or boundary difference | 4 | 8 |
| Different depth with a shared prefix | 6 | 3 |
| Unaligned prose, warnings or lists | 27 | 27 |
| Unaligned tables with no table records | 11 | 11 |

Leaf selection improved, but ancestor errors rose. Several cached documents report all heading levels as 1. Such flat levels do not supply a hierarchy, so the extractor relies on numbering, printed styles, and outline evidence where available. The end-to-end result is below the 95% heading gate. The table and warning integrity gates are unchanged. Holdout was never scored for this task.

## Tuning comparisons

### Selection before

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23. Gold `CHAPTER 4 GRIDS`. Output `Chapter 3 / Figure 3-1. Topographical map. / 3-5. COLORS USED ON A MILITARY MAP`. Available in outline p. 23.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 46. Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / l. Contact frostbite.`. Output `Chapter 4 FROSTBITE / 4–5. Prevention strategies / j. Clothing.`. Available in Docling p. 46.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 46. Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / m. Frostbite surveillance.`. Output `Stone`. Available in Docling p. 46.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 5. Gold `Introduction / Purpose and Audience`. Output `HHS MATERNAL-CHILD HEALTH EMERGENCY PLANNING TOOLKIT / Introduction`. Available in Docling p. 5, outline p. 5.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 13. Gold `Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Integrate MCH Partners and Stakeholders into Emergency Planning`. Output `HHS MATERNAL-CHILD HEALTH EMERGENCY PLANNING TOOLKIT / Module 1: Preparedness / Overall Planning Considerations for MCH Populations`. Available in Docling p. 13.

### Selection after

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23. Gold `CHAPTER 4 GRIDS`. Output `Chapter 3 / MARGINAL INFORMATION AND SYMBOLS / 3-5. COLORS USED ON A MILITARY MAP`. Available in outline p. 23.
- Planning Considerations - Evacuation and Shelter-in-Place (2019), PDF p. 8. Gold `Key Concepts / Zones`. Output `Key Concepts / The goal of an evacuation is to move as few people as needed the shortest distance to safety.`. Available in Docling p. 8, outline p. 8.
- JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39, PDF p. 6. Gold `SUCTION, OXYGEN, AIRWAY, PHARMACY, MONITORS/MACHINE, END-TIDAL CARBON DIOXIDE (ETCO2) & OTHER EQUIPMENT`. Output `Indications for Airway Management / Airway Management Adjuncts / INSUFFICIENT OXYGENATION OR VENTILATION`. Available in Docling p. 6.
- JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61, PDF p. 9. Gold `APPENDIX B: KETAMINE DRIP DOSING TABLES`. Output `Initial drip dose:`. Available in Docling p. 9, outline p. 9.
- Finding Your Way with Map and Compass (2000), PDF p. 1. Gold `Finding Your Way with Map and Compass`. Output `From Here to There: Determining Direction`. Available in Docling p. 1.

### Detection before

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23. Gold `CHAPTER 4 GRIDS / 4-1. REFERENCE SYSTEM`. Output `Chapter 4 / GRIDS / coordinates.`. Absent from both sources through this page.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23. Gold `CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES`. Output `Chapter 4 / GRIDS / 4-1. REFERENCE SYSTEM`. Absent from both sources through this page.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 19. Gold `CHAPTER 3 PHYSIOLOGY OF COLD EXPOSURE: ACUTE RESPONSES AND CHRONIC ADAPTATIONS / 3–1. Acute physiological and behavioral responses to cold exposure / b. Heat conservation.`. Output `Chapter 3 PHYSIOLOGY OF COLD EXPOSURE: ACUTE RESPONSES AND CHRONIC ADAPTATIONS / 3–1. Acute physiological and behavioral responses to cold exposure / a. Body core temperature.`. Absent from both sources through this page.
- Finding Your Way with Map and Compass (2000), PDF p. 2. Gold `Finding Your Way with Map and Compass / Taking a compass bearing from a map:`. Output `Information`. Absent from both sources through this page.
- USCG-Boaters-Guide-Federal-Requirements-2023, PDF p. 14. Gold `Life Jackets (33 CFR 175, Subpart B) / Accessibility`. Output `Equipment Requirements / Stowage`. Absent from both sources through this page.

### Detection after

- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 8. Gold `BASIC MENDING STITCHES`. Output `Darns`. Absent from both sources through this page.
- Finding Your Way with Map and Compass (2000), PDF p. 2. Gold `Finding Your Way with Map and Compass / Taking a compass bearing from a map:`. Output `Information`. Absent from both sources through this page.
- USCG-Boaters-Guide-Federal-Requirements-2023, PDF p. 14. Gold `Life Jackets (33 CFR 175, Subpart B) / Accessibility`. Output `Equipment Requirements / Stowage`. Absent from both sources through this page.
- WHO-ICRC-Basic-Emergency-Care-2018, PDF p. 35. Gold `Module 1: The ABCDE and SAMPLE history approach / PAEDIATRIC ABCDE CONSIDERATIONS / Paediatric considerations / Pediatric airway conditions`. Output `PAEDIATRIC ABCDE CONSIDERATIONS`. Absent from both sources through this page.

### Gold problems verified against the page

All five examples are from physical PDF page 1 of *Finding Your Way with Map and Compass*. The malformed gold anchors remain in the benchmark. These are anchor errors outside the aligned-heading counts.

| Frozen anchor excerpt | Visible source |
| --- | --- |
| `where things W are` | `where things are` |
| `the shape of the a land` | `the shape of the land` |
| `between any two a places` | `between any two places` |
| `aps are made to scale` | `Maps are made to scale` |
| `o determine the direction, or bearing, rom one point` | `To determine the direction, or bearing, from one point` |

## Verification

- Eight Python tests passed, covering publisher dash numbering, span boundaries, taxonomy, cached body traversal, model position precedence, outline ancestry, printed fallback and block-start selection.
- Replayed all 30 tuning pages with `python -B tools/library/heading_audit.py tuning --kit ../Bastion/tools/kit --docling ../Bastion/tools/library/out/docling --split-headings` in the local pinned environment. The harness verified the frozen gold checksum and input PDF hashes. No Docling conversion ran.
- The full library and phone pipeline were outside this run.
