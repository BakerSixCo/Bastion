# lib-headings-4

Exact heading paths rose from **23/156 to 51/156** on the 30 tuning pages. Ancestor misses fell from 58 to 25. Alignment stayed at 118/156. Exact paths among aligned passages rose from 23/118 (19.5%) to 51/118 (43.2%). End-to-end exactness is 32.7%, below the 95% gate. The holdout was never scored.

The extractor now uses running outline ancestry when the publisher supplies bookmarks. With an outline, unlisted model or print candidates need a publisher number to qualify. Run-in labels ending in a colon are ignored. Detected publication titles supply identity, and an outline's sole matching title wrapper is removed from the section path while retaining its descendants. An explicitly outlined title in a multi-root outline remains eligible. On unoutlined documents, successive headings can use local type-size evidence and carry an established printed parent across pages. A printed two-line chapter heading can identify a split outline chapter and fold it to one ancestor. Numbered paragraph siblings keep the same level when there is no actual intervening section heading.

| Tuning class | Before | After |
| --- | ---: | ---: |
| 1 unaligned | 27 | 27 |
| 1 unaligned table (no table record) | 11 | 11 |
| 2a depth | 3 | 10 |
| 2b ancestor | 58 | 25 |
| 2c spelling | 8 | 0 |
| 2d ambiguous paths | 2 | 2 |
| 2d heading | 24 | 30 |
| exact | 23 | 51 |

## Why parents went missing

- **USCG Boater's Guide, p. 14.** The outline names the parent on p. 12 as `Personal Flotation Devices`, and the cached model supplies neither the expected `Life Jackets (33 CFR 175, Subpart B)` wording nor that heading's destination. This is a detection or source-wording gap for the seven p. 14 passages. Outline-only admission also rejects several exact gold leaf labels as unnumbered and unlisted, so ten ancestor misses became different-heading misses in this document. The guide is a cost of the stricter outline policy.
- **ABCs of Mending, pp. 8 and 14.** Docling locates `Patching and Darning Pointers` on p. 6 and `Three-Corner Tears` on p. 14. The old path selected their children without these parents. The local-style rule recovers both parents in the sampled paths. An extra publication title and early section heading still remain in some paths, so the nine ancestor misses remain.
- **Making Butter on the Farm, pp. 11 and 16.** Docling locates `THE PROCESS OF CHURNING.` on p. 10 and `WASHING, SALTING, AND WORKING THE BUTTER.` on p. 14. Both were selection misses. Local heading evidence recovers most continuations, leaving one of the previous ten ancestor misses.
- **HHS Maternal-Child Toolkit.** The source does list its metadata title at the sole outline root. The printed sections are below that wrapper. Removing it reduced the 17 ancestor misses to three, while six passages now have prefix-only depth errors.
- **Army FM 3-25.26, pp. 23 and 31.** The cached model supplied no headings for this PDF. The two-line `CHAPTER 4 GRIDS` uses printed text and the outline alone. One p. 23 passage still starts too early in its extraction block and receives a prior path. No conversion ran.
- The hard-coded Home Canning path was removed in the prerequisite repair. Its replacement resolves any PDF absent from the plan by its basename and frozen SHA-256. The remaining title fragment `Complete Guide to` still needs layout evidence to join it to the separately printed title line.

## Comparisons by class

These examples use physical PDF page numbers. Rows were drawn first from the final tuning output and, for categories absent or undersized after the fix, from the prior run.

### 1 unaligned

- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 17 (after, list). Gold `Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Support the Development of Individual Emergency Plans`. Output `(no aligned section)`.
- Planning Considerations - Evacuation and Shelter-in-Place (2019), PDF p. 8 (after, prose). Gold `Key Concepts / Evacuation Transportation Models`. Output `(no aligned section)`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 8 (after, prose). Gold `BASIC MENDING STITCHES`. Output `(no aligned section)`.
- JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39, PDF p. 6 (after, prose). Gold `SUCTION, OXYGEN, AIRWAY, PHARMACY, MONITORS/MACHINE, END-TIDAL CARBON DIOXIDE (ETCO2) & OTHER EQUIPMENT / OXYGEN`. Output `(no aligned section)`.
- JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61, PDF p. 9 (after, list). Gold `APPENDIX B: KETAMINE DRIP DOSING TABLES`. Output `(no aligned section)`.

### 1 unaligned table (no table record)

- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 46 (after, table). Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / l. Contact frostbite.`. Output `(no aligned section)`.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 50 (after, table). Gold `CHAPTER 4 FROSTBITE / 4–7. Field management of frostbite`. Output `(no aligned section)`.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 5 (after, table). Gold `Introduction / Purpose and Audience`. Output `(no aligned section)`.
- Planning Considerations - Evacuation and Shelter-in-Place (2019), PDF p. 39 (after, table). Gold `Appendix D. Job Aids / Sample Command Job Aid`. Output `(no aligned section)`.
- JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39, PDF p. 8 (after, table). Gold `SUCTION, OXYGEN, AIRWAY, PHARMACY, MONITORS/MACHINE, END-TIDAL CARBON DIOXIDE (ETCO2) & OTHER EQUIPMENT / AIRWAY / Airway management`. Output `(no aligned section)`.

### 2a depth

- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 46 (after, prose). Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies`. Output `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / j. Clothing.`.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 13 (after, prose). Gold `Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Integrate MCH Partners and Stakeholders into Emergency Planning`. Output `Module 1: Preparedness / Overall Planning Considerations for MCH Populations`.
- Planning Considerations - Evacuation and Shelter-in-Place (2019), PDF p. 8 (after, prose). Gold `Key Concepts`. Output `Key Concepts / Evacuation Transportation Models`.
- Finding Your Way with Map and Compass (2000), PDF p. 1 (after, prose). Gold `Finding Your Way with Map and Compass`. Output `(empty)`.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, PDF p. 46 (before, prose). Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies`. Output `Chapter 4 FROSTBITE / 4–5. Prevention strategies / j. Clothing.`.

### 2b ancestor

- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 17 (after, prose). Gold `Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Support the Development of Individual Emergency Plans`. Output `Module 1: Preparedness / Support the Development of Individual Emergency Plans`.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, PDF p. 17 (after, prose). Gold `Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Plan for Continuity of Operations and Access to Services`. Output `Module 1: Preparedness / Plan for Continuity of Operations and Access to Services`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 8 (after, prose). Gold `Patching and Darning Pointers / Darns`. Output `ABCS OF MENDING / Save Mending / Patching and Darning Pointers / Suit Mend to Break / Darns`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 14 (after, prose). Gold `Three-Corner Tears / All Materials Except Wool`. Output `ABCS OF MENDING / Save Mending / Three-Corner Tears / All Materials Except Wool`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 14 (after, prose). Gold `Three-Corner Tears / Wool`. Output `ABCS OF MENDING / Save Mending / Three-Corner Tears / Wool`.

### 2c spelling

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23 (before, prose). Gold `CHAPTER 4 GRIDS / 4-1. REFERENCE SYSTEM`. Output `Chapter 4 / GRIDS / 4-1. REFERENCE SYSTEM`.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23 (before, prose). Gold `CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES`. Output `Chapter 4 / GRIDS / 4-2. GEOGRAPHIC COORDINATES`.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 31 (before, prose). Gold `CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES`. Output `Chapter 4 / GRIDS / 4-2. GEOGRAPHIC COORDINATES`.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 31 (before, warning). Gold `CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES`. Output `Chapter 4 / GRIDS / 4-2. GEOGRAPHIC COORDINATES`.

### 2d ambiguous paths

- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 14 (after, prose). Gold `Three-Corner Tears / All Materials Except Wool`. Output `ABCS OF MENDING / Save Mending / Three-Corner Tears / All Materials Except Wool or ABCS OF MENDING / Save Mending / Three-Corner Tears / Wool / Hemmed three-corner patch`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 14 (after, prose). Gold `Three-Corner Tears / Wool`. Output `ABCS OF MENDING / Save Mending / Three-Corner Tears or ABCS OF MENDING / Save Mending / Three-Corner Tears / All Materials Except Wool or ABCS OF MENDING / Save Mending / Three-Corner Tears / Wool or ABCS OF MENDING / Save Mending / Three-Corner Tears / Wool / Hemmed three-corner patch`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 14 (before, prose). Gold `Three-Corner Tears / All Materials Except Wool`. Output `All Materials Except Wool or Hemmed three-corner patch`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 14 (before, prose). Gold `Three-Corner Tears / Wool`. Output `Corduroys, Velveteens, and Other Pile Fabrics / Three-Corner Tears or All Materials Except Wool or All Materials Except Wool / Wool or Hemmed three-corner patch`.

### 2d heading

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, PDF p. 23 (after, prose). Gold `CHAPTER 4 GRIDS`. Output `CHAPTER 3 MARGINAL INFORMATION AND SYMBOLS / 3-5. COLORS USED ON A MILITARY MAP`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, PDF p. 8 (after, prose). Gold `BASIC MENDING STITCHES`. Output `ABCS OF MENDING / Save Mending / Patching and Darning Pointers / Suit Mend to Break / Darns`.
- JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39, PDF p. 6 (after, prose). Gold `SUCTION, OXYGEN, AIRWAY, PHARMACY, MONITORS/MACHINE, END-TIDAL CARBON DIOXIDE (ETCO2) & OTHER EQUIPMENT`. Output `Airway Management Adjuncts / INSUFFICIENT OXYGENATION OR VENTILATION`.
- Finding Your Way with Map and Compass (2000), PDF p. 1 (after, prose). Gold `Finding Your Way with Map and Compass`. Output `From Here to There: Determining Direction`.
- Finding Your Way with Map and Compass (2000), PDF p. 2 (after, prose). Gold `Finding Your Way with Map and Compass / From Here to There: Determining Direction`. Output `From Near to Far: Distance`.

## Verification

Sixteen Python tests passed. New coverage includes the outline admission rule, colon labels, publication-wrapper removal, cover title matching, folded chapter ancestry, flat sibling numbering, local typography and SHA-verified source fallback. Runs used a single Python process, the frozen tuning split, and existing Docling caches. The PDFium benchmark emits prose records, leaving 11 tables unaligned and preventing it from passing the table gate. No library-wide conversion or phone test ran.
