# Phone-faithful text check for kit acceptance batch 1

**All 89 PDFs in the text audit passed the importer gate in both extraction orders.** All 30 Markdown files passed the plain-text import gate. On 293 PDF pages, positional extraction interrupted at least two same-column joins. Stream order reduced that count to 8 pages and split valid numeric rows on three verified veterinary tables. Four food-storage rows still expose a neighbor's value to a two-line check even when the correct value stays with its source row.

All 122 accepted originals matched their SHA-256 pins from `993f255`. I did a manifest-only check for the three operational rifle and combat manuals and their supplied trims. Those files have no extracted text, search, or pairing result in this report. The separate official ATP 6-02.53 replacement is outside the 122-file addition. The original set is the difference from manifest `8caf49d` to `993f255`. [Acceptance inventory](https://github.com/BakerSixCo/Bastion/blob/993f255/docs/chatgpt-tasks/kit-accept-1-report.md)

## Confirmed numeric risks

Pages below are physical PDF pages. A cross-panel example means a quantity can land within two text lines of a different source subject. The measured proximity is a signal for a bad association. Answer-gate behavior requires a device test. The test used Poppler renders to confirm source ownership and checked the same phrase or number occurrence against both PdfBox caches.

| PDF and page | Different source subjects that collide | Positional to stream distance |
| --- | --- | ---: |
| EPA Asthma Action Plan, p1 | Red Zone peak-flow label versus a separate wait after contact | 2 → 17 |
| HHS Maternal and Child Health Emergency Planning Toolkit, p68 | Postpartum or lactating population label versus a duration in the formula water-preparation panel | 0 → 35 |
| MSU Food Safety for Deer Processors, p3 | Cross-contamination discussion versus the adjacent processing-room limit | 0 → 51 |
| MSU Meat Goat Management, p1 | Feeding discussion versus a duration in the adjacent breeding section | 0 → 48 |
| NDSU Drylot Beef Cow-Calf Production, p7 | Feed handling characteristics versus age from the adjacent section | 0 → 47 |
| USDA Historic Root Cellar Storage, p14 | Onions versus the temperature in the peppers section | 0 → 51 |
| USDA Historic Root Cellar Storage, p17 | Sweetpotato humidity discussion versus a duration in the tomato section | 0 → 51 |

The NDSU Food Storage Guide has visible source rows that stay intact in both modes but still expose a different row within two lines. Examples are Doughnuts versus Waffles on p6, precooked versus fresh bratwurst on p10, rabbit or squirrel versus venison on p11, and whole milk versus formula on p13. JTS K9 Normal Clinical Parameters p3 puts the venous and arterial values for pCO₂ on one text line in both modes. The separate column headers are four lines away. On the same page, Albumin and Lactate kept their adjacent source bindings. Source renders matter because Xpdf shifted some row text vertically on these two PDFs.

On CVM *Where There Is No Animal Doctor*, the first visual panels on pp56, 59 and 60 have cattle, horse, and goat/sheep weight tables. I verified **65** traceable label/value relationships from those first panels, **31 / 17 / 17** by page. The verified pairs are on the same positional line, and each is separated by more than two nonblank lines in stream order. The source horse table's final left-panel weight cell has a distance unit even though the column is labeled in kilograms. Both extraction orders preserve the printed anomaly. [Earlier numeric-row audit](dose-table-map-1-report.md)

The targeted numeric probe checked **26 benign clinical, veterinary, water and food PDFs and 1,003 pages**. It found 65 unique quantity candidates across 29 pages. The competing-neighbor screen returned 28 positional-only, zero stream-only, 11 both-mode, and 8 clean candidate relationships. A candidate quantity can have more than one suggested neighbor or fail the relationship screen. These figures are a screen. The rendered shortlist checked the seven cross-panel cases, four adjacent-table cases, four intact relationships, and the K9 column discriminator.

A separate short-row screen compared label-to-value line distances for unique pairs across **57 PDFs and 2,386 pages**. It found 243 traceable candidates across 18 pages. Twelve were more than two lines apart in both modes. The 221 stream-long/position-near alerts all came from the CVM handbook. The 65 visually delimited relationships above are the checked subset. The screen also admits unrelated paired panels and its remaining alerts need row review.

## Column and text-layer results

- **89 / 89 PDF gates pass** with both orders and the same raw total of letters and digits in each file. Across 2,835 PDF pages there are **55** below 20 letters or digits, including **23** with none. The largest sparse-page counts are the historic shoe repair manual (18), Ray's arithmetic (12), and the WHO stress guide (9). Each document clears its file-size-adjusted threshold.
- The Xpdf gutter screen measured 349 candidate pages. The **293 positional flags** span 43 PDFs. Stream had **8 flags** across three PDFs, all already flagged in positional mode. There were 6,538 interrupted candidate joins in positional order and 41 in stream. These are heuristic counts, with source checks below.
- The normalized page text differs on **2,460** pages. Word and numeric token multisets differ on 537 and 122 pages respectively. The same extracted letter/digit totals do not imply the same tokens or associations.
- In OSHA concrete and masonry p5, a sentence in the left column joins the right column's opening in position mode. The 71 interruptions fall to zero in stream. In HHS emergency planning p47, the main comparative recovery discussion takes in the separately boxed case-study heading in position mode. The 30 flags fall to zero in stream.
- CPSC Home Electrical Safety Checklist p9 remains a mixed-cell case. The outlet row's question, answer, and reason run together in position. Stream separates the main row openings, then still joins answer and reason continuations. The measured interruptions fall from 28 to 13. Other residual flags are CPSC pp3, 5, 7 and 8, the NPS leather and skin care appendix p17, and NDSU Food Storage pp7 and 11.

## Unicode joiners and eval anchors

The 89 PdfBox positional cache pairs are byte-identical before and after the app's U+FFFD replacement. No such character occurs in the checked positional or stream input or the 30 directly imported Markdown files. The remaining PDF joiners contain 1,694 runs and 1,559 potentially hidden suffix occurrences. Eighty-eight occurrences, covering 60 document–suffix pairs, lack another prefix occurrence in the same PDF. Markdown contributes 108 runs and 4 unavailable occurrences across 3 document–suffix pairs. Across all checked files, 47 occurrences covering 35 unique suffixes lack a prefix anywhere in the batch.

U+2019 caused the most unavailable occurrences (57), followed by U+2014 (20), U+2026 (4) and U+00BB (3). Code point categories can overlap when a run has more than one joiner. The French pre-departure guide has 40 unavailable occurrences. Local SQLite 3.49.1 passed 35 synthetic code-point controls and 224 per-file prefix probes. A synthetic U+FFFD replacement recovered the expected prefix. Kit inputs produced zero gains and zero losses from that replacement. [Baseline Unicode analysis](glued-tokens-1-report.md)

None of the three checked eval corpora names an accepted batch file as an expected source. A phrase-only overlay for 141 anchors produced four incidental case-document overlaps. Direct Markdown produced none.

| Case | Newly accepted source | Exact phrase pages |
| --- | --- | --- |
| `kc256` | NOAA Coast Pilot 7 | p15 in both |
| `bu01` | USDA AMS IMPS Fresh Beef | pp33, 36, 41, 43, 48 in both |
| `bu02` | USDA AMS IMPS Fresh Beef | pp33, 48, 58 in both |
| `bu02` | USDA APHIS Coyotes | p3 in stream only |

## Per-PDF result

Every listed PDF passed in both modes. Columns give physical pages, pages below 20 letters/digits, the raw positional letter/digit count against its gate, flagged positional/stream pages, and remaining joined suffix occurrences without a prefix elsewhere in that document. Rows put corroborated numeric problems and residual stream flags first, followed by positional splice burden and token loss.

| Source | Pages | Under 20 | Raw count / gate | Pos / stream flags | Unavailable suffix occurrences |
| --- | ---: | ---: | ---: | ---: | ---: |
| HHS-ASPR-Maternal-Child-Health-Emergency-Planning-Toolkit.pdf | 80 | 0 | 216,427 / 1,438 | 24 / 0 | 1 |
| reference/MSU-Extension-Food-Safety-Deer-Processors-2026.pdf | 4 | 0 | 10,451 / 211 | 4 / 0 | 0 |
| reference/CVM-Where-There-Is-No-Animal-Doctor-English.pdf | 426 | 2 | 613,605 / 5,142 | 10 / 0 | 0 |
| reference/NDSU-Food-Storage-Guide-FN579.pdf | 16 | 0 | 24,280 / 196 | 3 / 2 | 0 |
| JTS-K9-Normal-Clinical-Parameters-2025.pdf | 12 | 0 | 13,198 / 460 | 0 / 0 | 0 |
| reference/MSU-Meat-Goat-Management-P2781.pdf | 4 | 0 | 15,860 / 58 | 4 / 0 | 2 |
| reference/NDSU-Drylot-Beef-Cow-Calf-Production-AS974.pdf | 12 | 0 | 33,236 / 607 | 11 / 0 | 0 |
| reference/USDA-Historic-Root-Cellar-Storage-Bulletin-119-1966.pdf | 20 | 0 | 29,616 / 594 | 16 / 0 | 0 |
| CPSC-513-Home-Electrical-Safety-Checklist.pdf | 11 | 0 | 18,080 / 510 | 8 / 5 | 1 |
| NPS-Museum-Handbook-Leather-and-Skin-Care-Appendix-S.pdf | 25 | 0 | 42,652 / 599 | 1 / 1 | 0 |
| NOAA-US-Coast-Pilot-7-General-Information-2026.pdf | 36 | 0 | 133,513 / 627 | 28 / 0 | 0 |
| USDA-APHIS-WDM-Technical-Series-Coyotes-2020.pdf | 42 | 0 | 90,904 / 3,035 | 24 / 0 | 0 |
| USFS-Wood-Handbook-Chapter-8-Fastenings-2021.pdf | 30 | 0 | 90,685 / 2,616 | 22 / 0 | 2 |
| Defra-Code-of-Recommendations-Sheep-Welfare-2023.pdf | 32 | 0 | 52,460 / 70 | 19 / 0 | 0 |
| reference/MSU-Extension-Beginning-Beekeeping-in-Mississippi-2024.pdf | 20 | 0 | 69,267 / 1,787 | 19 / 0 | 0 |
| USDA-APHIS-WDM-Technical-Series-Beavers-2017.pdf | 21 | 0 | 49,225 / 1,671 | 16 / 0 | 0 |
| OSHA-29-CFR-1910.252-Welding-Cutting-and-Brazing.pdf | 9 | 0 | 30,851 / 112 | 9 / 0 | 1 |
| reference/Honey-Bee-Health-Coalition-Varroa-Management-Ninth-Edition-2026.pdf | 50 | 0 | 81,748 / 3,720 | 8 / 0 | 0 |
| OSHA-29-CFR-1926-Subpart-Q-Concrete-and-Masonry-2025.pdf | 7 | 0 | 21,546 / 127 | 7 / 0 | 1 |
| reference/USDA-FSIS-RTE-Fermented-Salt-Cured-Dried-Guideline-2023.pdf | 105 | 0 | 194,884 / 820 | 6 / 0 | 1 |
| reference/AFWA-BMP-Trapping-Introduction-2022.pdf | 13 | 0 | 32,189 / 363 | 6 / 0 | 0 |
| reference/Peace-Corps-Cameroon-French-Pre-Departure.pdf | 33 | 0 | 24,264 / 318 | 4 / 0 | 40 |
| reference/MSU-Composting-Mississippi-Gardener-P1782.pdf | 4 | 0 | 12,000 / 190 | 4 / 0 | 0 |
| reference/US-CFR-42-70-1-General-Definitions-2025.pdf | 4 | 0 | 13,531 / 112 | 4 / 0 | 0 |
| reference/USDA-FSIS-Guideline-STEC-Beef-Slaughter-2021.pdf | 64 | 1 | 94,652 / 1,322 | 4 / 0 | 0 |
| reference/WHO-Standard-Precautions-Aide-Memoire-2022.pdf | 5 | 0 | 13,236 / 559 | 4 / 0 | 0 |
| reference/WHO-Sanitary-Inspection-Rainwater-Collection-and-Storage.pdf | 17 | 2 | 31,161 / 399 | 3 / 0 | 0 |
| reference/Rays-Practical-Arithmetic-1885.pdf | 346 | 12 | 359,896 / 9,815 | 2 / 0 | 3 |
| reference/Peace-Corps-Romania-Survival-Romanian-2006.pdf | 13 | 0 | 12,751 / 86 | 2 / 0 | 2 |
| OSHA-29-CFR-1910.212-Machine-Guarding-2025.pdf | 2 | 0 | 6,673 / 100 | 2 / 0 | 1 |
| EPA-816-F-05-021-What-to-Do-After-the-Flood.pdf | 3 | 0 | 5,341 / 371 | 2 / 0 | 0 |
| EPA-WaterSense-Leak-Detection-and-Repair-2023.pdf | 10 | 0 | 14,634 / 392 | 2 / 0 | 0 |
| NIH-NIDCR-Brushing-Information-for-Caregivers.pdf | 4 | 0 | 4,611 / 752 | 2 / 0 | 0 |
| reference/USFA-Holiday-Fire-Safety-at-Home-Handout.pdf | 2 | 0 | 3,086 / 104 | 2 / 0 | 0 |
| reference/WHO-Sanitary-Inspection-Dug-Well-with-Handpump.pdf | 14 | 1 | 26,071 / 307 | 2 / 0 | 0 |
| reference/WHO-WASH-IPC-Infectious-Diarrhoea-Summary.pdf | 1 | 0 | 2,670 / 339 | 1 / 0 | 1 |
| NWS-Winter-Weather-Safety-for-You-and-Your-Family.pdf | 2 | 0 | 4,006 / 508 | 1 / 0 | 0 |
| USDA-APHIS-WS-Risk-Assessment-Ch2-Cage-Traps-2019.pdf | 28 | 0 | 70,523 / 658 | 1 / 0 | 0 |
| USDA-APHIS-WS-Risk-Assessment-Ch4-Foothold-Traps-2019.pdf | 18 | 0 | 48,838 / 404 | 1 / 0 | 0 |
| USDA-Best-Practices-Dry-Goods-Storage.pdf | 1 | 0 | 1,875 / 83 | 1 / 0 | 0 |
| reference/AFWA-BMP-Trapping-American-Marten-2014.pdf | 9 | 0 | 16,776 / 2,261 | 1 / 0 | 0 |
| reference/EPA-Asthma-Action-Plan.pdf | 2 | 0 | 4,807 / 393 | 1 / 0 | 0 |
| reference/ILRI-Pig-Feeding-Strategies-Manual-16.pdf | 54 | 1 | 78,156 / 724 | 1 / 0 | 0 |
| reference/USDA-7-CFR-58-334-Pasteurization.pdf | 1 | 0 | 3,418 / 107 | 1 / 0 | 0 |
| reference/USDA-NRCS-TN470-04-Urban-Soil-Health-2024.pdf | 24 | 0 | 47,340 / 1,135 | 0 / 0 | 6 |
| reference/DLIFLC-Spanish-DLPT5-CA-FamGuide.pdf | 39 | 0 | 33,453 / 1,162 | 0 / 0 | 4 |
| reference/Frank-West-How-to-Repair-Shoes-1912.pdf | 82 | 18 | 32,096 / 1,367 | 0 / 0 | 4 |
| reference/NCTSN-NCPTSD-Psychological-First-Aid-2006.pdf | 97 | 0 | 123,860 / 446 | 0 / 0 | 4 |
| Army-ATP-6-22.5-Soldier-Health-and-Fitness-2016.pdf | 116 | 1 | 293,564 / 578 | 0 / 0 | 3 |
| USDA-Farmers-Bulletin-1925-ABCs-of-Mending-1946.pdf | 25 | 1 | 30,154 / 1,417 | 0 / 0 | 2 |
| Washington-RCW-77.65.460-Trapper-Licensing.pdf | 1 | 0 | 1,070 / 154 | 0 / 0 | 2 |
| reference/AFWA-BMP-Trapping-Fisher-2014.pdf | 13 | 0 | 24,598 / 2,931 | 0 / 0 | 2 |
| reference/AFWA-BMP-Trapping-Raccoon-2025.pdf | 28 | 0 | 55,761 / 1,295 | 0 / 0 | 2 |
| reference/WHO-Doing-What-Matters-in-Times-of-Stress-2020.pdf | 132 | 9 | 47,142 / 1,429 | 0 / 0 | 2 |
| reference/AFWA-BMP-Trapping-Wolves-2019.pdf | 13 | 0 | 24,843 / 1,897 | 0 / 0 | 1 |
| DOE-EPA-Fuel-Saving-and-Vehicle-Maintenance-Tips-2026.pdf | 2 | 0 | 3,968 / 200 | 0 / 0 | 0 |
| DOJ-Safe-Storage-of-Firearms-2024.pdf | 14 | 1 | 16,720 / 1,169 | 0 / 0 | 0 |
| Defra-Code-of-Recommendations-Goat-Welfare-2023.pdf | 11 | 0 | 14,778 / 61 | 0 / 0 | 0 |
| Idaho-IDAPA-13.01.02-Hunter-Education-and-Mentoring.pdf | 4 | 0 | 5,977 / 133 | 0 / 0 | 0 |
| JTS-K9-Healthcare-Provider-Responsibilities-2026.pdf | 5 | 0 | 7,414 / 233 | 0 / 0 | 0 |
| VA-Caregiver-Safe-Transfer-Tip-Sheet-2024.pdf | 1 | 0 | 1,495 / 334 | 0 / 0 | 0 |
| Washington-WAC-220-417-020-Trapper-Reporting.pdf | 1 | 0 | 1,396 / 114 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Arctic-Fox-2020.pdf | 6 | 0 | 12,506 / 319 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Badger-2019.pdf | 9 | 0 | 15,004 / 1,668 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Beaver-2016.pdf | 25 | 0 | 45,106 / 989 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Bobcat-2025.pdf | 16 | 0 | 31,182 / 3,838 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Canada-Lynx.pdf | 8 | 0 | 13,729 / 1,398 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Coyote-Eastern-US-2025.pdf | 21 | 0 | 43,029 / 2,945 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Coyote-Western-US-2025.pdf | 19 | 0 | 38,110 / 4,739 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Gray-Fox-2020.pdf | 11 | 0 | 19,005 / 1,138 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Mink.pdf | 7 | 0 | 12,915 / 255 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Muskrat-2022.pdf | 14 | 0 | 25,796 / 893 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Nutria-2020.pdf | 7 | 0 | 13,769 / 284 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Opossum-2025.pdf | 10 | 0 | 16,617 / 399 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Red-Fox-2025.pdf | 15 | 0 | 30,214 / 2,110 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Ringtail.pdf | 6 | 0 | 10,305 / 294 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-River-Otter-2023.pdf | 16 | 0 | 30,855 / 1,973 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Striped-Skunk.pdf | 7 | 0 | 11,909 / 298 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Swift-and-Kit-Foxes.pdf | 6 | 0 | 9,961 / 843 | 0 / 0 | 0 |
| reference/AFWA-BMP-Trapping-Weasels.pdf | 5 | 0 | 8,385 / 1,079 | 0 / 0 | 0 |
| reference/EPA-Wildfire-Smoke-At-Risk-2026.pdf | 4 | 0 | 5,365 / 156 | 0 / 0 | 0 |
| reference/HSE-MA1-Working-Diver-Medical-Examination-2023.pdf | 55 | 0 | 53,740 / 320 | 0 / 0 | 0 |
| reference/KState-Cooking-Basics-Meal-from-What-is-on-Hand-MF3534.pdf | 4 | 0 | 5,895 / 422 | 0 / 0 | 0 |
| reference/Roberts-Rules-1915-Constitution-Society.pdf | 170 | 0 | 401,950 / 422 | 0 / 0 | 0 |
| reference/USDA-AMS-IMPS-100-Fresh-Beef.pdf | 71 | 4 | 123,513 / 893 | 0 / 0 | 0 |
| reference/USDA-AMS-IMPS-200-Fresh-Lamb-and-Mutton.pdf | 46 | 1 | 67,968 / 617 | 0 / 0 | 0 |
| reference/USDA-AMS-IMPS-400-Fresh-Pork.pdf | 44 | 1 | 73,808 / 436 | 0 / 0 | 0 |
| reference/WHO-IPC-Tertiary-Facilities-Assessment-2023.pdf | 9 | 0 | 18,603 / 99 | 0 / 0 | 0 |
| reference/WHO-UNICEF-Community-Hand-Hygiene-Executive-Summary-2025.pdf | 4 | 0 | 6,881 / 202 | 0 / 0 | 0 |

## Direct Markdown text

All 30 files passed the plain-text importer checks. The occurrence count is measured after UTF-8 decode using the unchanged text importer.

| Source | Glue runs | Unavailable suffix occurrences |
| --- | ---: | ---: |
| reference/FDA-Take-Care-of-Pets-Before-Disaster.md | 14 | 3 |
| reference/DOE-Whole-House-Weatherization.md | 3 | 1 |
| Idaho-Code-36-411.md | 0 | 0 |
| NPS-Coexisting-with-Coyotes-Rock-Creek.md | 0 | 0 |
| NatureScot-Protecting-Trees-from-Beavers.md | 0 | 0 |
| Oregon-ORS-497.142-and-497.146.md | 1 | 0 |
| UKHSA-Managing-Outbreaks-in-Adult-Social-Care.md | 12 | 0 |
| reference/CDC-Epilepsy-Disaster-Preparedness-2023.md | 1 | 0 |
| reference/EPA-Private-Well-Testing-2026.md | 2 | 0 |
| reference/FDA-Frequently-Asked-Questions-on-Soap.md | 18 | 0 |
| reference/FDA-Insulin-Pump-Backup-and-Preparedness.md | 17 | 0 |
| reference/FDA-Selecting-Serving-Seafood.md | 12 | 0 |
| reference/Federalist-1-10.md | 0 | 0 |
| reference/Federalist-11-20.md | 0 | 0 |
| reference/Federalist-21-30.md | 0 | 0 |
| reference/Federalist-31-40.md | 0 | 0 |
| reference/Federalist-41-50.md | 0 | 0 |
| reference/Federalist-51-60.md | 0 | 0 |
| reference/Federalist-61-70.md | 0 | 0 |
| reference/Federalist-71-80.md | 0 | 0 |
| reference/Federalist-81-85.md | 0 | 0 |
| reference/NDSU-Drying-Fruits-FN1587.md | 0 | 0 |
| reference/NDSU-Drying-Vegetables-FN1588.md | 0 | 0 |
| reference/NHLBI-Living-with-High-Blood-Pressure.md | 0 | 0 |
| reference/NHS-Cholera.md | 1 | 0 |
| reference/NHS-Dehydration-2026.md | 0 | 0 |
| reference/NHS-Knocked-Out-Tooth-2025.md | 0 | 0 |
| reference/UGA-Extension-Emergency-Long-Term-Food-Storage-2024.md | 14 | 0 |
| reference/UKHSA-Communicable-Disease-Outbreak-Management-2026.md | 11 | 0 |
| reference/UKHSA-Shigella-Dysentery-2026.md | 2 | 0 |

## Manifest-only entries

| Original | Accepted trim | Check |
| --- | --- | --- |
| Army-ATP-3-21.8-Infantry-Rifle-Platoon-and-Squad-2024-C1-2025.pdf | Army-ATP-3-21.8-2024-C1-kit-trim.pdf | Original and trim SHA-256 matched acceptance. |
| Army-TC-3-21.75-Warrior-Ethos-Soldier-Combat-Skills-2013.pdf | Army-TC-3-21.75-2013-kit-trim.pdf | Original and trim SHA-256 matched acceptance. |
| Army-TC-3-22.9-Rifle-and-Carbine-2016-C3-2019.pdf | Army-TC-3-22.9-Rifle-and-Carbine-2016-C3-kit-trim.pdf | Original and trim SHA-256 matched acceptance. |

## Verification

| Check | Result |
| --- | --- |
| Host Java compile and run | Tested with the local pinned PdfBox-Android 2.0.27.0 AAR and Android 35 SDK JAR. The existing probe compiled with `javac -J-Xmx1g` and ran each order with one `java -Xmx1g` at a time. |
| Extraction and importer outcome | Tested 89 PDFs, 2,835 aligned physical pages and 30 UTF-8 Markdown files. Python independently matched the raw Java gate counts. The C3 audit kept text and diagnostic outputs in local scratch. |
| Layout, numeric and eval checks | Tested with local Xpdf layout and Poppler page renders. All 16 targeted PAIR assertions passed. The row separation check and the 141-anchor overlay used the measured caches. No evaluation files were edited. |
| Host tests | 57 passed with `python -B -m unittest discover -s tools/pdftext -p 'test_*.py'`. |
| Android compilation, import and answer behavior | Untested. The audit measures host replay and source evidence. |
