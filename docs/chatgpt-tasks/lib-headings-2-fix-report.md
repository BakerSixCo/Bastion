# lib-headings-2-fix

Restored the exact UTF-8 en- and em-dash bytes in the publisher numbering regex. The production file diff changes only that regex. The audit now distinguishes a prefix-only depth mismatch, joined-word equivalence, same-leaf ancestor mismatch, and different headings. Conflicting candidate paths remain a separate different-heading subtype.

## Repaired tuning only

| Outcome | Baseline | Heading-boundary split |
| --- | ---: | ---: |
| 1 unaligned | 27 | 27 |
| 1 unaligned table (no table record) | 11 | 11 |
| 2a depth | 3 | 6 |
| 2b ancestor | 20 | 30 |
| 2c spelling | 4 | 4 |
| 2d ambiguous paths | 0 | 2 |
| 2d heading | 81 | 60 |
| exact | 10 | 16 |

Different headings were the largest miss (81/156 before the split, 62/156 after, including conflicting paths). There were three true depth misses in the baseline. The PDFium audit generates prose records, so 11 table passages are unaligned by construction. Both runs aligned 118/156. Exact paths were 10/118 and 16/118 aligned, or 10/156 and 16/156 end to end. The 95% heading gate remains unmet. The earlier 2/194 holdout was run with the damaged regex and is unreliable. This repair did not rescore it.

## Baseline comparisons

### 1 unaligned

- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 17 (list). Gold: Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Support the Development of Individual Emergency Plans. Output: (no aligned section).
- Planning Considerations - Evacuation and Shelter-in-Place (2019), PDF p. 8 (prose). Gold: Key Concepts / Evacuation Transportation Models. Output: (no aligned section).
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 8 (prose). Gold: BASIC MENDING STITCHES. Output: (no aligned section).
- JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39, PDF p. 6 (prose). Gold: SUCTION, OXYGEN, AIRWAY, PHARMACY, MONITORS/MACHINE, END-TIDAL CARBON DIOXIDE (ETCO2) & OTHER EQUIPMENT / OXYGEN. Output: (no aligned section).
- JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61, PDF p. 9 (list). Gold: APPENDIX B: KETAMINE DRIP DOSING TABLES. Output: (no aligned section).

### 1 unaligned table (no table record)

- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 46 (table). Gold: CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / l. Contact frostbite.. Output: (no aligned section).
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 50 (table). Gold: CHAPTER 4 FROSTBITE / 4–7. Field management of frostbite. Output: (no aligned section).
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 5 (table). Gold: Introduction / Purpose and Audience. Output: (no aligned section).
- Planning Considerations - Evacuation and Shelter-in-Place (2019), PDF p. 39 (table). Gold: Appendix D. Job Aids / Sample Command Job Aid. Output: (no aligned section).
- JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39, PDF p. 8 (table). Gold: SUCTION, OXYGEN, AIRWAY, PHARMACY, MONITORS/MACHINE, END-TIDAL CARBON DIOXIDE (ETCO2) & OTHER EQUIPMENT / AIRWAY / Airway management. Output: (no aligned section).

### 2a depth

- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 46 (prose). Gold: CHAPTER 4 FROSTBITE / 4–5. Prevention strategies. Output: Chapter 4 FROSTBITE / 4–5. Prevention strategies / j. Clothing..
- Planning Considerations - Evacuation and Shelter-in-Place (2019), PDF p. 8 (prose). Gold: Key Concepts. Output: Key Concepts / Evacuation Transportation Models.

### 2b ancestor

- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 8 (prose). Gold: Patching and Darning Pointers / Darns. Output: Darns.
- USDA-Historic-FB876-Making-Butter-on-the-Farm-1924, PDF p. 11 (prose). Gold: THE PROCESS OF CHURNING. / THE PROPER TEMPERATURE.. Output: THE PROPER TEMPERATURE..
- USDA-Historic-FB876-Making-Butter-on-the-Farm-1924, PDF p. 11 (list). Gold: THE PROCESS OF CHURNING. / THE PROPER TEMPERATURE.. Output: THE PROPER TEMPERATURE..
- USDA-Historic-FB876-Making-Butter-on-the-Farm-1924, PDF p. 16 (prose). Gold: WASHING, SALTING, AND WORKING THE BUTTER. / SALTING AND WORKING.. Output: SALTING AND WORKING..
- JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39, PDF p. 6 (list). Gold: INDICATIONS FOR AIRWAY MANAGEMENT / INSUFFICIENT OXYGENATION OR VENTILATION. Output: Indications for Airway Management / Airway Management Adjuncts / INSUFFICIENT OXYGENATION OR VENTILATION.

### 2c spelling

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 31 (prose). Gold: CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES. Output: Chapter 4 / GRIDS / 4-2. GEOGRAPHIC COORDINATES.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 31 (warning). Gold: CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES. Output: Chapter 4 / GRIDS / 4-2. GEOGRAPHIC COORDINATES.

### 2d heading

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23 (prose). Gold: CHAPTER 4 GRIDS. Output: Chapter 3 / Figure 3-1. Topographical map. / 3-5. COLORS USED ON A MILITARY MAP.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23 (prose). Gold: CHAPTER 4 GRIDS / 4-1. REFERENCE SYSTEM. Output: Chapter 3 / Figure 3-1. Topographical map. / 3-5. COLORS USED ON A MILITARY MAP.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23 (prose). Gold: CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES. Output: Chapter 3 / Figure 3-1. Topographical map. / 3-5. COLORS USED ON A MILITARY MAP.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 19 (prose). Gold: CHAPTER 3 PHYSIOLOGY OF COLD EXPOSURE: ACUTE RESPONSES AND CHRONIC ADAPTATIONS / 3–1. Acute physiological and behavioral responses to cold exposure / a. Body core temperature.. Output: Chapter 2 BACKGROUND INFORMATION ON MILITARY OPERATIONS AND RISK MANAGEMENT IN COLD ENVIRONMENTS / 2–6. Cold stress risk management.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 19 (prose). Gold: CHAPTER 3 PHYSIOLOGY OF COLD EXPOSURE: ACUTE RESPONSES AND CHRONIC ADAPTATIONS / 3–1. Acute physiological and behavioral responses to cold exposure / b. Heat conservation.. Output: Chapter 2 BACKGROUND INFORMATION ON MILITARY OPERATIONS AND RISK MANAGEMENT IN COLD ENVIRONMENTS / 2–6. Cold stress risk management.

## Verification

- Four focused Python tests passed. They cover en and em dashes, CRLF and blank lines, a heading phrase within a prose line, consecutive headings and the reviewed taxonomy.
- Both tuning runs completed with PDFium and cached Docling heading marks. The frozen gold checksum and the PDF hashes were checked. No conversion ran.
- The original report remains the historical record. The figures above supersede its tuning diagnosis.
