# lib-headings-2

The largest tuning failure in the reconstructed run was wrong path depth (54 of 156 passages). Large PDFium text blocks could span several headings and inherit a single path from the block's top. The fix splits those blocks at whole lines matching detected publisher-numbered headings or cached Docling headings, then recomputes each block's box before applying the existing heading tree. The experiment lives in the audit entry point. Its reusable span finder is in `headings.py`.

The previous run's section JSONL and extraction driver were unavailable in the Lane C worktree, tracked history and shared library output. I reconstructed a PDFium baseline from the exact local PDFs, checked their SHA-256 values against the frozen gold, and used the same heading assignment with the available cached Docling marks on both sides. Its tuning score differs from the historical 20/156, so the table below compares only like-for-like tuning runs. The historical holdout score was 4/194 under the earlier scorer and section input.

## Results

| Run | Total | Aligned | Exact on aligned | Exact end to end |
| --- | ---: | ---: | ---: | ---: |
| Tuning, intact PDFium blocks | 156 | 118 (75.6%) | 10/118 (8.5%) | 10/156 (6.4%) |
| Tuning, heading boundaries | 156 | 118 (75.6%) | 16/118 (13.6%) | 16/156 (10.3%) |
| Holdout, heading boundaries | 194 | 173 (89.2%) | 2/173 (1.2%) | 2/194 (1.0%) |

The method requires at least 95% exact heading paths end to end, every table cell exact, exact prose spans preserved, and no split tables or warnings. Holdout fails the heading gate even among aligned passages. The audit's PDFium stream emits prose blocks, so it cannot pass the table gate. There is no separate numerical alignment gate in the method. Here “aligned” means the published token anchor occurs in one record, or the full exact span or warning is present when gold supplies it, or a linked table record contains the table. Anchor-only prose alignment establishes that the marked anchor is intact. Exact alignment of unmarked prose beyond the anchor is unmeasured. The frozen scorer and gates remain in place.

| Tuning outcome | Before | After |
| --- | ---: | ---: |
| 1. Unaligned | 38 | 38 |
| 2a. Different depth and leaf | 54 | 43 |
| 2b. Same leaf, missing, extra or changed ancestor | 24 | 34 |
| 2c. Same path wording with spelling or numbering variation | 0 | 0 |
| 2d. Different leaf at same depth or competing paths | 30 | 25 |
| Exact | 10 | 16 |

## Gold checked against the source PDF

- Army FM 3-25.26, PDF page 23 (printed 4-1). The chapter title is printed on two lines and the two numbered headings are on the same page. The gold paths reflect that. The original block inherited the preceding page's path.
- USDA ABCs of Mending, PDF page 8 (printed 7). The `BASIC MENDING STITCHES` heading and its illustration labels are visible. The preceding prose continues from the previous page. The image confirms that the anchor misses for illustration labels do correspond to visible source text.
- USGS Finding Your Way with Map and Compass, PDF page 1. Several gold anchors carry column-order artifacts. For example, the page reads “A topographic map tells you where things are” and “Maps are made to scale”. Gold inserts a stray `W` into the first and drops the starting `M` of the second. Both errors remain in the frozen gold.

## Tuning comparisons before the fix

Examples below use physical PDF page numbers. Category 2c had no misses to sample.

### 1 unaligned

- Army-TB-MED-508-Cold-Weather-Injuries-2026, p. 46 (table). Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / l. Contact frostbite.`. Output `(no aligned section)`.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, p. 50 (table). Gold `CHAPTER 4 FROSTBITE / 4–7. Field management of frostbite`. Output `(no aligned section)`.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, p. 5 (table). Gold `Introduction / Purpose and Audience`. Output `(no aligned section)`.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, p. 17 (list). Gold `Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Support the Development of Individual Emergency Plans`. Output `(no aligned section)`.
- Planning Considerations - Evacuation and Shelter-in-Place (2019), p. 8 (prose). Gold `Key Concepts / Evacuation Transportation Models`. Output `(no aligned section)`.

### 2a depth

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, p. 23 (prose). Gold `CHAPTER 4 GRIDS`. Output `Chapter 3 / Figure 3-1. Topographical map. / 3-5. COLORS USED ON A MILITARY MAP`.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, p. 23 (prose). Gold `CHAPTER 4 GRIDS / 4-1. REFERENCE SYSTEM`. Output `Chapter 3 / Figure 3-1. Topographical map. / 3-5. COLORS USED ON A MILITARY MAP`.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, p. 23 (prose). Gold `CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES`. Output `Chapter 3 / Figure 3-1. Topographical map. / 3-5. COLORS USED ON A MILITARY MAP`.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, p. 19 (prose). Gold `CHAPTER 3 PHYSIOLOGY OF COLD EXPOSURE: ACUTE RESPONSES AND CHRONIC ADAPTATIONS / 3–1. Acute physiological and behavioral responses to cold exposure / a. Body core temperature.`. Output `Chapter 2 BACKGROUND INFORMATION ON MILITARY OPERATIONS AND RISK MANAGEMENT IN COLD ENVIRONMENTS / 2–6. Cold stress risk management`.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, p. 19 (prose). Gold `CHAPTER 3 PHYSIOLOGY OF COLD EXPOSURE: ACUTE RESPONSES AND CHRONIC ADAPTATIONS / 3–1. Acute physiological and behavioral responses to cold exposure / b. Heat conservation.`. Output `Chapter 2 BACKGROUND INFORMATION ON MILITARY OPERATIONS AND RISK MANAGEMENT IN COLD ENVIRONMENTS / 2–6. Cold stress risk management`.

### 2b ancestor

- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, p. 31 (prose). Gold `CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES`. Output `Chapter 4 / GRIDS / 4-2. GEOGRAPHIC COORDINATES`.
- Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001, p. 31 (warning). Gold `CHAPTER 4 GRIDS / 4-2. GEOGRAPHIC COORDINATES`. Output `Chapter 4 / GRIDS / 4-2. GEOGRAPHIC COORDINATES`.
- USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946, p. 8 (prose). Gold `Patching and Darning Pointers / Darns`. Output `Darns`.
- USDA-Historic-FB876-Making-Butter-on-the-Farm-1924, p. 11 (prose). Gold `THE PROCESS OF CHURNING. / THE PROPER TEMPERATURE.`. Output `THE PROPER TEMPERATURE.`.
- USDA-Historic-FB876-Making-Butter-on-the-Farm-1924, p. 11 (list). Gold `THE PROCESS OF CHURNING. / THE PROPER TEMPERATURE.`. Output `THE PROPER TEMPERATURE.`.

### 2d heading

- Army-TB-MED-508-Cold-Weather-Injuries-2026, p. 46 (prose). Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / l. Contact frostbite.`. Output `Chapter 4 FROSTBITE / 4–5. Prevention strategies / j. Clothing.`.
- Army-TB-MED-508-Cold-Weather-Injuries-2026, p. 46 (prose). Gold `CHAPTER 4 FROSTBITE / 4–5. Prevention strategies / m. Frostbite surveillance.`. Output `Chapter 4 FROSTBITE / 4–5. Prevention strategies / j. Clothing.`.
- HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit, p. 13 (prose). Gold `Module 1: Preparedness / Overall Planning Considerations for MCH Populations / Integrate MCH Partners and Stakeholders into Emergency Planning`. Output `HHS MATERNAL-CHILD HEALTH EMERGENCY PLANNING TOOLKIT / Introduction / Relevant Legislation and Regulations`.
- Planning Considerations - Evacuation and Shelter-in-Place (2019), p. 8 (prose). Gold `Key Concepts / Zones`. Output `Background / Jurisdictional Government Responsibilities`.
- Planning Considerations - Evacuation and Shelter-in-Place (2019), p. 8 (prose). Gold `Key Concepts / Evacuation Transportation Models`. Output `Background / Jurisdictional Government Responsibilities`.

## Verification

- Compile checked both modules with Python's AST parser. Focused assertions covered CRLF line boundaries, repeated heading text inside a prose line, missing ancestors, numbering variations and ambiguous paths.
- Run checked one Python process at a time using the existing Docling virtual environment for PDFium. Run `python -B tools/library/heading_audit.py tuning --kit ../Bastion/tools/kit --docling ../Bastion/tools/library/out/docling --examples` for the reconstructed baseline. Add `--split-headings` for the candidate. The final measurement used `holdout` and `--split-headings` once after freezing the rules. No changes were made from holdout results.
- Correctness verified selected passage marks on three rendered tuning PDFs. Table layout, OCR recovery and library-wide behavior were outside this run. Heading-based splitting remains an experimental input to the audit. Library search is below the release gate.
