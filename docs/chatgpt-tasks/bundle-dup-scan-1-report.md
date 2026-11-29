# Duplicate PDF evidence in imported ZIM bundles

## Scope and method

**Tested on PC, read-only.** The scan used Lane A's exported library database, SHA-256 `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146`, from `Bastion-chatgpt/tools/kit/out/device-db/`. It covers all 95 `files/` paths (81 Post-disaster, seven Medicine, seven Knots) and 18 FAS paths. One of the 113 `.pdf`-named rows is HTML, leaving 112 PDF candidates. The export predates Claude's exclusion of `ships.pdf`, which remains here as the comparison control.

The metadata join compared exported SHA-256 values and normalized exact titles against 137 manifest pins, eight unmanifested local documents, and three approved trims. No pair matched by SHA or exact title. The FAS and Post-disaster container paths were available and all 99 entry sizes agreed with the export. Their MIME metadata described 98 PDFs and one HTML item. The 14 Medicine and Knots bundle entries had indexed body text in the export. Their raw archive entries were unavailable for page-by-page verification.

The text screen compared all 113 indexed bundle bodies against 145 physical kit documents. The per-kit-page pass split 118 cached PdfBox files on form feeds and indexed the 27 Markdown/text documents as single units. It normalized Unicode with NFKC and case folding, took distinct five-word shingles, and kept one in sixteen using a stable CRC32 sample. A page matches a bundle body at six or more sampled shingles and at least 80% containment. Of 16,112 units, 13,740 had at least six sampled shingles. The resulting 17 candidate pairs identify overlapping kit pages. The export does not retain physical page boundaries for bundle text.

## Highest-priority findings

### FAS `ships.pdf` and the trimmed HHS manual

FAS `irp.fas.org/doddir/milmed/ships.pdf` is the exact indexed payload for doc 88, SHA-256 `c46a3cfcad68606ef641ba48579b57a643d22b4253fc50c01bb6598c5715de1b`. The original kit manual is doc 57, SHA-256 `c3395c1c01b93705d7b06c965c64b9d7c33fa99fd6161f0025a561bd115289cf`. The byte hashes differ. Direct PDFium extraction matched whitespace-normalized page text on all **410 of 410** pages in sequence.

The 406-page approved trim has SHA-256 `6eebcfb04c55c88e483dbe56bdfd96e392fa7084cbfa6bf47a7420f86db59b7f`. FAS pages **1–263** match trim pages **1–263**, and FAS pages **268–410** match trim pages **264–406**. The only physical pages missing from the trim are **264–267**, the intentionally removed appendix checklist. The FAS copy adds no other page-text coverage over the trim.

### FAS `sfhandbook.pdf` and the SOF kit handbook

The exact exported payload for doc 87 has a `.pdf` name and declares `text/html`. It is 4,517 bytes and its SHA-256 is `3473b5e60b71d0ab2fd3bd0d84a65071aeb5c92a8af29f2a4f07747c5b86dd7a`. It lacks a PDF header and PDFium rejects it. The separate kit SOF PDF is 39,435,808 bytes, SHA-256 `8af797930c9884a0824fa481a4a4721eb6cb056ae48b051130dab9169a6fd1f7`. The archive item carries no comparable PDF pages.

### Historic ORNL overlap

Bundle row 161, `files/Nuclear Threats (5).pdf`, overlaps the historic ORNL manual across 126 kit pages at a separate, unsampled threshold of 40 or more unique five-word shingles and 50% kit-page containment. Comparing the actual PDFs confirmed partial reuse. The bundle has 510 pages and the kit has 290. No normalized page texts match exactly. Two physical pairs reach 0.80 sampled page Jaccard, bundle page 103 to kit page 67 (0.836) and bundle page 109 to kit page 72 (0.807). Twenty-one bundle pages reach 0.65 on their best match.

Bundle row 177, `files/Water (7).pdf`, contains material from the same historic source at lower overall shares, 8.8% of bundle shingles and 1.4% of kit shingles. The unsampled check flags four kit pages, including pages 72–74 at 85.6%, 71.9% and 60.9% kit-page containment in the indexed body. The 37-page raw bundle confirms a partial excerpt. Best sampled page matches include bundle page 11 to kit page 72 (0.597), and bundle page 13 to kit page 75 (0.545). Bundle page 12 shares 91.4% of its sampled shingles with kit page 74, which shares 41.4% of its sampled shingles in return. No normalized page texts match exactly.

### Other physical comparisons

- Bundle row 115, `files/Food Preparation (12).pdf`, is a 36-page excerpt of the 193-page USDA guide. Bundle pages 1–35 align with kit pages 146–180. The first two are exact after whitespace normalization, 32 more have sampled page Jaccard of at least 0.80, and bundle page 30 to kit page 175 scores 0.759. The final bundle page had no match in that sequence at those thresholds.
- Bundle rows 99 and 102 share portions of the Army survival manual. Direct raw comparisons score at most 0.513 and 0.614 respectively, with no exact page matches. Row 100 contributes one page-level candidate from the same manual in the indexed text screen.
- Bundle row 80, FAS `irp.fas.org/doddir/milmed/first.pdf`, and row 18, Medicine `files/First Aid and Medicine (3).pdf`, have identical normalized indexed token streams. Their strongest kit candidate is the Army first-aid manual. The available raw row 80 PDF has 224 pages versus 254 in the kit. The highest sampled page Jaccard is 0.439, and no pages match exactly. The Medicine archive was unavailable for this physical comparison.
- The remaining high-containment signals come from individual kit pages. They flag areas of shared text for review. The screen alone leaves whole-document identity unresolved for those pairs.

## Candidate pairs

The independent document-level screen used a 1-in-32 sample of distinct five-word shingles. It retained a pair with at least eight shared samples and 65% containment in either direction, or at least 16 shared samples and 20% containment. It held 164,209 posting keys and took 35.0 seconds to index the kit and 26.5 seconds to screen the bundle rows on the shared PC.

The two shingle screens together yielded 19 candidate pairs. Directional document percentages give the bundle share found in the kit and then the kit share found in the bundle. A high-containment kit page can match across multiple bundle chunks. The raw checks above establish physical page correspondence where available.

| Priority | Export row and bundle path | Kit source | Kit pages contained | Document containment |
| --- | --- | --- | ---: | ---: |
| Trimmed | 88 · irp.fas.org/doddir/milmed/ships.pdf | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 361/361 | 100.0% / 100.0% |
| Historic | 161 · files/Nuclear Threats (5).pdf | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 7/225 | 33.1% / 47.2% |
| Historic | 177 · files/Water (7).pdf | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 1/225 | — |
| — | 18 · files/First Aid and Medicine (3).pdf | Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | — | 24.0% / 12.2% |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 1/234 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | 1/214 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | 1/192 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 1/165 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | 1/290 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 1/318 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 1/285 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 1/227 | — |
| — | 75 · irp.fas.org/doddir/milmed/corpsman-pt1.pdf | Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | 1/225 | — |
| — | 80 · irp.fas.org/doddir/milmed/first.pdf | Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | — | 24.0% / 12.2% |
| — | 86 · irp.fas.org/doddir/milmed/sanitation.pdf | Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 1/151 | — |
| — | 99 · files/Emergency Preparedness (12).pdf | Army-ATP-3-50.21-Survival-2018.pdf | 5/201 | 14.0% / 23.1% |
| — | 100 · files/Emergency Preparedness (14).pdf | Army-ATP-3-50.21-Survival-2018.pdf | 1/201 | — |
| — | 102 · files/Emergency Preparedness (16).pdf | Army-ATP-3-50.21-Survival-2018.pdf | 6/201 | 15.0% / 23.0% |
| — | 115 · files/Food Preparation (12).pdf | USDA-Complete-Guide-to-Home-Canning-2015.pdf | 23/168 | 74.3% / 14.5% |

## Screened rows

Each exported row is listed once. A candidate here passed at least one screen. The source-format column comes from the in-place archive metadata where the archive was available.

| Export row | Archive | Entry path | Declared format | Candidate count |
| ---: | --- | --- | --- | ---: |
| 75 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/corpsman-pt1.pdf | application/pdf | 9 |
| 76 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/corpsman-pt2.pdf | application/pdf | 0 |
| 77 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/corpsman-pt3.pdf | application/pdf | 0 |
| 78 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/dosimetry.pdf | application/pdf | 0 |
| 79 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/duequip.pdf | application/pdf | 0 |
| 80 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/first.pdf | application/pdf | 1 |
| 81 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/malaria.pdf | application/pdf | 0 |
| 82 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/milderm.pdf | application/pdf | 0 |
| 83 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/preventive.pdf | application/pdf | 0 |
| 84 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/prevserv.pdf | application/pdf | 0 |
| 85 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/rhpm.pdf | application/pdf | 0 |
| 86 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/sanitation.pdf | application/pdf | 1 |
| 87 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/sfhandbook.pdf | text/html | 0 |
| 88 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/ships.pdf | application/pdf | 1 |
| 89 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/soldiers.pdf | application/pdf | 0 |
| 90 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/sterile.pdf | application/pdf | 0 |
| 91 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/surghand.pdf | application/pdf | 0 |
| 92 | irp.fas.org_en_military-medicine_2026-10.zim | irp.fas.org/doddir/milmed/warpsychiatry.pdf | application/pdf | 0 |
| 25 | zimgit-knots_en_2024-08.zim | files/Knots (10).pdf | Archive unavailable | 0 |
| 26 | zimgit-knots_en_2024-08.zim | files/Knots (2).pdf | Archive unavailable | 0 |
| 27 | zimgit-knots_en_2024-08.zim | files/Knots (3).pdf | Archive unavailable | 0 |
| 28 | zimgit-knots_en_2024-08.zim | files/Knots (4).pdf | Archive unavailable | 0 |
| 29 | zimgit-knots_en_2024-08.zim | files/Knots (5).pdf | Archive unavailable | 0 |
| 31 | zimgit-knots_en_2024-08.zim | files/Knots (8).pdf | Archive unavailable | 0 |
| 32 | zimgit-knots_en_2024-08.zim | files/Knots (9).pdf | Archive unavailable | 0 |
| 13 | zimgit-medicine_en_2024-08.zim | files/First Aid and Medicine (1).pdf | Archive unavailable | 0 |
| 14 | zimgit-medicine_en_2024-08.zim | files/First Aid and Medicine (10).pdf | Archive unavailable | 0 |
| 15 | zimgit-medicine_en_2024-08.zim | files/First Aid and Medicine (11).pdf | Archive unavailable | 0 |
| 16 | zimgit-medicine_en_2024-08.zim | files/First Aid and Medicine (12).pdf | Archive unavailable | 0 |
| 18 | zimgit-medicine_en_2024-08.zim | files/First Aid and Medicine (3).pdf | Archive unavailable | 1 |
| 19 | zimgit-medicine_en_2024-08.zim | files/First Aid and Medicine (4).pdf | Archive unavailable | 0 |
| 24 | zimgit-medicine_en_2024-08.zim | files/Knots (1).pdf | Archive unavailable | 0 |
| 97 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (1).pdf | application/pdf | 0 |
| 98 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (11).pdf | application/pdf | 0 |
| 99 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (12).pdf | application/pdf | 1 |
| 100 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (14).pdf | application/pdf | 1 |
| 101 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (15).pdf | application/pdf | 0 |
| 102 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (16).pdf | application/pdf | 1 |
| 103 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (17).pdf | application/pdf | 0 |
| 104 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (2).pdf | application/pdf | 0 |
| 105 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (3).pdf | application/pdf | 0 |
| 106 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (4).pdf | application/pdf | 0 |
| 107 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (5).pdf | application/pdf | 0 |
| 108 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (6).pdf | application/pdf | 0 |
| 109 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (7).pdf | application/pdf | 0 |
| 110 | zimgit-post-disaster_en_2024-05.zim | files/Emergency Preparedness (8).pdf | application/pdf | 0 |
| 111 | zimgit-post-disaster_en_2024-05.zim | files/First Aid and Medicine (6).pdf | application/pdf | 0 |
| 112 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (1).pdf | application/pdf | 0 |
| 113 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (10).pdf | application/pdf | 0 |
| 114 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (11).pdf | application/pdf | 0 |
| 115 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (12).pdf | application/pdf | 1 |
| 116 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (14).pdf | application/pdf | 0 |
| 117 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (15).pdf | application/pdf | 0 |
| 118 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (16).pdf | application/pdf | 0 |
| 119 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (17).pdf | application/pdf | 0 |
| 120 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (18).pdf | application/pdf | 0 |
| 121 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (19).pdf | application/pdf | 0 |
| 122 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (2).pdf | application/pdf | 0 |
| 123 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (20).pdf | application/pdf | 0 |
| 124 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (21).pdf | application/pdf | 0 |
| 125 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (22).pdf | application/pdf | 0 |
| 126 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (23).pdf | application/pdf | 0 |
| 127 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (25).pdf | application/pdf | 0 |
| 128 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (3).pdf | application/pdf | 0 |
| 129 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (4).pdf | application/pdf | 0 |
| 130 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (5).pdf | application/pdf | 0 |
| 131 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (6).pdf | application/pdf | 0 |
| 132 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (7).pdf | application/pdf | 0 |
| 133 | zimgit-post-disaster_en_2024-05.zim | files/Food Preparation (8).pdf | application/pdf | 0 |
| 134 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (1).pdf | application/pdf | 0 |
| 135 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (10).pdf | application/pdf | 0 |
| 136 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (11).pdf | application/pdf | 0 |
| 137 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (2).pdf | application/pdf | 0 |
| 138 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (3).pdf | application/pdf | 0 |
| 139 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (4).pdf | application/pdf | 0 |
| 140 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (6).pdf | application/pdf | 0 |
| 141 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (7).pdf | application/pdf | 0 |
| 142 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (8).pdf | application/pdf | 0 |
| 143 | zimgit-post-disaster_en_2024-05.zim | files/Foraging (9).pdf | application/pdf | 0 |
| 144 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (1).pdf | application/pdf | 0 |
| 145 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (10).pdf | application/pdf | 0 |
| 146 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (11).pdf | application/pdf | 0 |
| 147 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (12).pdf | application/pdf | 0 |
| 148 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (13).pdf | application/pdf | 0 |
| 149 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (2).pdf | application/pdf | 0 |
| 150 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (3).pdf | application/pdf | 0 |
| 151 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (4).pdf | application/pdf | 0 |
| 152 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (5).pdf | application/pdf | 0 |
| 153 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (6).pdf | application/pdf | 0 |
| 154 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (7).pdf | application/pdf | 0 |
| 155 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (8).pdf | application/pdf | 0 |
| 156 | zimgit-post-disaster_en_2024-05.zim | files/Hunting Trapping (9).pdf | application/pdf | 0 |
| 157 | zimgit-post-disaster_en_2024-05.zim | files/Nuclear Threats (1).pdf | application/pdf | 0 |
| 158 | zimgit-post-disaster_en_2024-05.zim | files/Nuclear Threats (2).pdf | application/pdf | 0 |
| 159 | zimgit-post-disaster_en_2024-05.zim | files/Nuclear Threats (3).pdf | application/pdf | 0 |
| 160 | zimgit-post-disaster_en_2024-05.zim | files/Nuclear Threats (4).pdf | application/pdf | 0 |
| 161 | zimgit-post-disaster_en_2024-05.zim | files/Nuclear Threats (5).pdf | application/pdf | 1 |
| 162 | zimgit-post-disaster_en_2024-05.zim | files/Shelters (1).pdf | application/pdf | 0 |
| 163 | zimgit-post-disaster_en_2024-05.zim | files/Shelters (2).pdf | application/pdf | 0 |
| 164 | zimgit-post-disaster_en_2024-05.zim | files/Traditional Ways (1).pdf | application/pdf | 0 |
| 165 | zimgit-post-disaster_en_2024-05.zim | files/Traditional Ways (2).pdf | application/pdf | 0 |
| 166 | zimgit-post-disaster_en_2024-05.zim | files/Traditional Ways (3).pdf | application/pdf | 0 |
| 167 | zimgit-post-disaster_en_2024-05.zim | files/Traditional Ways (4).pdf | application/pdf | 0 |
| 168 | zimgit-post-disaster_en_2024-05.zim | files/Traditional Ways (5).pdf | application/pdf | 0 |
| 169 | zimgit-post-disaster_en_2024-05.zim | files/Traditional Ways (6).pdf | application/pdf | 0 |
| 170 | zimgit-post-disaster_en_2024-05.zim | files/Traditional Ways (7).pdf | application/pdf | 0 |
| 171 | zimgit-post-disaster_en_2024-05.zim | files/Water (1).pdf | application/pdf | 0 |
| 172 | zimgit-post-disaster_en_2024-05.zim | files/Water (2).pdf | application/pdf | 0 |
| 173 | zimgit-post-disaster_en_2024-05.zim | files/Water (3).pdf | application/pdf | 0 |
| 174 | zimgit-post-disaster_en_2024-05.zim | files/Water (4).pdf | application/pdf | 0 |
| 175 | zimgit-post-disaster_en_2024-05.zim | files/Water (5).pdf | application/pdf | 0 |
| 176 | zimgit-post-disaster_en_2024-05.zim | files/Water (6).pdf | application/pdf | 0 |
| 177 | zimgit-post-disaster_en_2024-05.zim | files/Water (7).pdf | application/pdf | 1 |

## Verification and handoff

- **Tested, data and tooling.** Reconciled the export IDs across both shingle screens, verified all 99 accessible entry sizes, and checked the raw SHA-256 of the ships and six targeted PDF pairs before comparing pages. The shingle screen passed its three Python tests and reproduced all ten targeted indexed-page comparisons. The report includes every screened export row and every pair retained by either main threshold.
- **App compile and runtime.** No app build or device run was part of this PC data audit.
- **Coverage limits.** Page detection depends on extractable text and the screen thresholds. Fourteen raw bundle entries were unavailable. Sparse pages, scans without extractable text, and matches below the thresholds can be missed. Raw verification was targeted to the ships control, the HTML mislabel, and six other pairs.
- **Owner review.** The two historic ORNL overlaps and the confirmed ships bypass are the policy-relevant cases from this snapshot. Any changes to bundle exclusions are left for Claude's review and the owner's decision.
