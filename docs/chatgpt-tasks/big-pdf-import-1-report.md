# Host timing for large PDF imports

2,780-page Constitution Annotated ranked **1 of 118** by host PdfBox time at **35.061 s**. By the app's ascending size heuristic it would sit at PDF position 107 of 118 on a fresh corpus. It occupies 14.034 MB and carries 198.1 pages per MB.

## What blocks startup import

- **Earlier emulator evidence.** `kit-3-measure-report.md` recorded the Constitution Annotated and NWCG Basic Land Navigation as the final two pending receipts. The Constitution was still occupying import after more than half an hour. Temporarily moving only that file and restarting yielded the NWCG receipt. The Constitution PDF was restored at its original path and SHA-verified. The device run did not time separate read, parse, normalization or SQLite phases.
- **Serial bulk scan.** `LibraryStore.kt:239–240,299–316,317–346` uses `Dispatchers.IO` and one bulk mutex. It orders direct files by ascending byte size, calls `indexBytes` synchronously per file, and then visits bundle PDFs. A slow file blocks later work in that scan and other bulk callers. Earlier documents remain committed, and the scan runs off the UI thread.
- **Progress and cancellation.** Bulk status names the current document (311 and 330) and emits a final summary (347–351). `ensureActive()` runs between work items (308 and 318). `pdfText` loads the complete byte array and extracts the whole PDF (143–151). The direct-file catch (312–315) would need to propagate cancellation before memoizing a failure if inner-page checks were added. This scan writes each document within a transaction (387–410).
- **Startup versus rescan.** Startup launches bulk import independently in `BastionApp.kt:57–61`. The current Home Rescan action restores reference folders in `HomeScreen.kt:387`. Its completion message supplies no evidence that the document importer has finished.

## Change for the app review

Retain one bulk worker and per-document commits. Use verified page counts alongside bytes to separate quick startup imports from deferred documents. Page counts for known kit files can be computed offline and bound to exact artifact identity. Run the bundle pass before deferred PDFs where appropriate, and keep the reader’s original files available independently from text indexing.

Once a PDF is open, report pages processed and check coroutine cancellation between pages. Propagate cancellation through both file-and-bundle error handlers and keep interrupted work eligible for retry. Retain per-document atomic indexing. Whole-byte reads and PDF opening need their own bounded-progress or cancellation design. Verify retry, identity and retrieval regressions on the device.

## Host method and limits

Tested on Windows with pinned PdfBox-Android 2.0.27.0, Temurin 21, plain javac and java with 1 GiB caps, and one JVM at a time. One lexical-path corpus run used positional sorting and recorded `System.nanoTime` deltas. Open is `PDDocument.load(bytes)`. Strip includes page iteration, text construction and the existing host page-slice parity check. Page median and p95 cover timed `processPage` calls. The p95 uses nearest rank. PDFBox rank is open plus strip. File read and text-gate/scratch staging are separate.

Validated 118 documents and 16,085 physical-page records, including 16,072 measured processPage calls. PDFBox skipped pages without a content stream. All outputs matched the parity cache byte-for-byte. Three focused integration tests passed, including timing for a populated/blank/populated PDF.

Host figures include warm file-cache and JVM effects and the shared PC workload. Host timing omits Android SQLite work, device services, and on-device CPU and storage effects. App compile, app launch, and new device timing are untested.

## Field value per MB

Measured value is the density of named exact eval anchors found in the kit source text. Eligible questions come from all three kit corpora. An unsampled title has no eligible anchor in those corpora. This table includes seven PDFs above the manual picker’s 20 MB cap, the near-cap PNW title and both page-dense GPO volumes. Qualitative uses and scheduling judgments are separate from the anchor density.

| PDF | MB | Pages/MB | Present / eligible anchors | Anchors/MB | Field use and scheduling evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 60.462 | 4.2 | 0/0 | – | Regional illustrated plant identification. Preserve the reader copy and defer whole-text indexing. |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 39.436 | 18.3 | 0/0 | – | Historical clinical material with partial modern trauma overlap and ongoing safety review. Defer. |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 37.297 | 10.2 | 0/0 | – | Military field context. Some first-aid overlap with TCCC. Owner asked to keep the complete source. |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 34.721 | 8.4 | 0/0 | – | Historic civil defense with partial overlap with newer FEMA planning. Supplementary. |
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | 30.651 | 5.6 | 2/2 | 0.0653 | Two exact navigation anchors (kc219 p19 and kc087 p75). Highest measured giant-document priority. |
| Army-ATP-3-50.21-Survival-2018.pdf | 23.772 | 9.6 | 0/0 | – | Broad survival coverage with narrower current topic overlap. Keep the whole source and defer heavy indexing. |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 23.584 | 10.4 | 0/0 | – | Map and compass doctrine with partial NWCG overlap. Index after primary navigation. |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 19.129 | 9.3 | 0/1 | 0.0000 | Regional foraging and plant use. Tuning anchor kc255 absent in positional text. Extraction QA pending. |
| GPO-Constitution-Annotated-2022.pdf | 14.034 | 198.1 | 0/0 | – | Distinct clause commentary. Compact NARA primary text can be available early. Index separately. |
| GPO-Constitution-Annotated-2024-Supplement.pdf | 5.642 | 85.4 | 0/0 | – | Later legal commentary with high page density. Profile and schedule separately from the base. |

Source scope and baseline evidence are in `docs/library-plan.md` (navigation, emergency sources, owner-retained Ranger/Survival and constitutional commentary), `kit-5-report.md` (GPO and NARA), and the Lane C stream-order and trim reports.

## Reproduce

```powershell
$sdk = 'C:\Users\ccie5\AppData\Local\Android\Sdk\platforms\android-35\android.jar'
$out = Join-Path $env:TEMP bastion-big-pdf-import
python -B tools/pdftext/test_extract.py --android-jar $sdk
python -B tools/pdftext/extract.py --android-jar $sdk --output (Join-Path $out cache) --timings (Join-Path $out timings)
```

The timing directory contains one document TSV and one physical-page TSV. Rank by `open_ns + strip_ns`.

## All PDFs ranked by host PdfBox time

| Rank | PDF | MB | Pages | Read s | Open s | Strip s | Open + strip s | Median page ms | p95 page ms | Skipped pages |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | GPO-Constitution-Annotated-2022.pdf | 14.034 | 2780 | 0.026 | 0.354 | 34.708 | 35.061 | 9.70 | 31.91 | 2 |
| 2 | Special-Operations-Forces-Medical-Handbook-2001.pdf | 39.436 | 723 | 0.064 | 2.649 | 12.572 | 15.221 | 14.85 | 38.73 | 0 |
| 3 | Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 60.462 | 255 | 0.209 | 0.468 | 12.718 | 13.186 | 38.78 | 131.80 | 0 |
| 4 | WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 5.111 | 492 | 0.037 | 0.271 | 6.531 | 6.802 | 11.49 | 24.06 | 0 |
| 5 | USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | 4.483 | 268 | 0.042 | 0.331 | 5.724 | 6.055 | 19.64 | 38.30 | 0 |
| 6 | Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | 4.283 | 240 | 0.021 | 0.391 | 5.089 | 5.480 | 19.27 | 46.99 | 0 |
| 7 | GPO-Constitution-Annotated-2024-Supplement.pdf | 5.642 | 482 | 0.060 | 0.059 | 5.188 | 5.247 | 9.18 | 23.23 | 9 |
| 8 | Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | 12.666 | 254 | 0.056 | 0.885 | 3.393 | 4.278 | 10.24 | 29.58 | 0 |
| 9 | Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | 6.063 | 206 | 0.038 | 0.346 | 3.912 | 4.258 | 16.45 | 43.70 | 0 |
| 10 | Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 5.050 | 174 | 0.016 | 0.389 | 3.701 | 4.090 | 18.10 | 53.18 | 0 |
| 11 | Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 23.584 | 245 | 0.086 | 1.565 | 2.286 | 3.852 | 5.17 | 25.33 | 0 |
| 12 | Army-ATP-3-50.21-Survival-2018.pdf | 23.772 | 228 | 0.126 | 0.350 | 3.409 | 3.759 | 9.07 | 45.33 | 0 |
| 13 | USDA-Complete-Guide-to-Home-Canning-2015.pdf | 17.320 | 193 | 0.141 | 0.084 | 3.619 | 3.704 | 11.66 | 53.06 | 0 |
| 14 | Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 37.297 | 380 | 0.103 | 0.504 | 3.081 | 3.584 | 6.60 | 20.29 | 0 |
| 15 | AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | 1.166 | 64 | 0.006 | 0.532 | 2.590 | 3.122 | 15.29 | 203.58 | 0 |
| 16 | ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 34.721 | 290 | 0.071 | 0.312 | 2.300 | 2.612 | 7.19 | 18.81 | 0 |
| 17 | Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | 3.688 | 182 | 0.013 | 0.176 | 2.315 | 2.491 | 12.30 | 24.89 | 0 |
| 18 | WHO-ICRC-Basic-Emergency-Care-2018.pdf | 4.258 | 240 | 0.026 | 0.170 | 2.015 | 2.185 | 5.60 | 23.44 | 0 |
| 19 | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 2.999 | 410 | 0.009 | 0.068 | 2.062 | 2.130 | 4.46 | 12.29 | 0 |
| 20 | FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf | 16.470 | 258 | 0.037 | 0.186 | 1.818 | 2.004 | 6.44 | 15.66 | 0 |
| 21 | Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | 7.203 | 144 | 0.039 | 0.186 | 1.804 | 1.990 | 9.16 | 32.88 | 0 |
| 22 | Army-TB-MED-507-Heat-Stress-Control-2022.pdf | 2.596 | 81 | 0.015 | 0.110 | 1.833 | 1.943 | 20.57 | 40.92 | 0 |
| 23 | Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | 8.461 | 55 | 0.012 | 0.028 | 1.897 | 1.924 | 10.37 | 168.22 | 0 |
| 24 | Army-TB-MED-577-Field-Water-Supplies-2010.pdf | 1.891 | 202 | 0.006 | 0.171 | 1.716 | 1.887 | 7.60 | 20.69 | 2 |
| 25 | NOAA-NWS-Cloudwise-Cloud-Chart.pdf | 9.052 | 2 | 0.014 | 0.283 | 1.600 | 1.883 | 799.67 | 1353.22 | 0 |
| 26 | Idaho-Fishing-Seasons-Rules-2025-2027.pdf | 7.728 | 80 | 0.039 | 0.048 | 1.809 | 1.857 | 12.47 | 39.82 | 0 |
| 27 | Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | 1.880 | 142 | 0.015 | 0.043 | 1.742 | 1.785 | 10.60 | 23.21 | 0 |
| 28 | Idaho-Big-Game-Seasons-Rules-2026.pdf | 5.936 | 125 | 0.008 | 0.037 | 1.721 | 1.758 | 12.04 | 27.79 | 0 |
| 29 | CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 6.735 | 192 | 0.015 | 0.388 | 1.195 | 1.583 | 4.60 | 17.34 | 0 |
| 30 | NIST-SP-811-Guide-to-SI-2008.pdf | 2.028 | 90 | 0.006 | 0.088 | 1.452 | 1.540 | 13.34 | 41.89 | 0 |
| 31 | Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 7.139 | 356 | 0.016 | 0.180 | 1.261 | 1.441 | 2.96 | 8.05 | 0 |
| 32 | Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 7.844 | 349 | 0.012 | 0.183 | 1.198 | 1.381 | 2.60 | 8.40 | 0 |
| 33 | PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 8.054 | 173 | 0.028 | 0.278 | 1.099 | 1.377 | 5.22 | 14.41 | 0 |
| 34 | USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | 0.416 | 142 | 0.002 | 0.024 | 1.337 | 1.361 | 8.61 | 18.92 | 0 |
| 35 | Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | 8.356 | 136 | 0.036 | 0.120 | 1.236 | 1.356 | 5.73 | 26.49 | 0 |
| 36 | USFS-One-Moving-Part-2020-Chapter-11a.pdf | 8.493 | 28 | 0.019 | 0.059 | 1.287 | 1.346 | 34.21 | 101.98 | 0 |
| 37 | army-tm-3-34-46-electrical-systems.pdf | 9.616 | 268 | 0.039 | 0.038 | 1.294 | 1.333 | 3.83 | 14.05 | 0 |
| 38 | Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | 5.703 | 275 | 0.010 | 0.153 | 1.056 | 1.209 | 3.00 | 9.32 | 0 |
| 39 | WHO-Model-List-Essential-Medicines-24th-2025.pdf | 1.365 | 74 | 0.005 | 0.164 | 0.995 | 1.160 | 9.83 | 59.53 | 0 |
| 40 | Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 19.129 | 177 | 0.055 | 0.028 | 1.030 | 1.058 | 4.46 | 14.37 | 0 |
| 41 | USFS-One-Moving-Part-2020-Part05_Types.pdf | 6.358 | 24 | 0.014 | 0.029 | 1.018 | 1.047 | 28.62 | 178.36 | 0 |
| 42 | FEMA-National-Incident-Management-System-Third-Edition-2017.pdf | 3.476 | 133 | 0.010 | 0.074 | 0.965 | 1.039 | 5.72 | 19.07 | 0 |
| 43 | Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 6.989 | 338 | 0.023 | 0.301 | 0.713 | 1.014 | 1.51 | 5.54 | 0 |
| 44 | JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | 14.141 | 136 | 0.018 | 0.083 | 0.923 | 1.006 | 6.00 | 15.73 | 0 |
| 45 | Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 5.273 | 259 | 0.007 | 0.106 | 0.849 | 0.955 | 2.75 | 6.97 | 0 |
| 46 | Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | 7.730 | 317 | 0.018 | 0.211 | 0.726 | 0.937 | 1.82 | 6.00 | 0 |
| 47 | FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | 13.776 | 91 | 0.027 | 0.052 | 0.879 | 0.931 | 7.42 | 25.10 | 0 |
| 48 | Idaho-Migratory-Game-Bird-2026-2027.pdf | 4.868 | 36 | 0.015 | 0.044 | 0.844 | 0.888 | 13.03 | 54.40 | 0 |
| 49 | Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | 6.939 | 364 | 0.009 | 0.039 | 0.788 | 0.827 | 1.76 | 5.20 | 0 |
| 50 | FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | 5.894 | 105 | 0.011 | 0.079 | 0.739 | 0.818 | 6.76 | 14.01 | 0 |
| 51 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 3.428 | 156 | 0.007 | 0.143 | 0.657 | 0.801 | 3.10 | 11.75 | 0 |
| 52 | USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | 0.282 | 95 | 0.009 | 0.006 | 0.793 | 0.799 | 8.18 | 15.65 | 0 |
| 53 | USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | 6.309 | 24 | 0.017 | 0.059 | 0.700 | 0.760 | 30.76 | 40.75 | 0 |
| 54 | USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | 3.815 | 22 | 0.009 | 0.004 | 0.743 | 0.748 | 14.89 | 146.77 | 0 |
| 55 | USFS-One-Moving-Part-2020-Part07_Files.pdf | 2.439 | 10 | 0.006 | 0.010 | 0.733 | 0.743 | 43.90 | 175.66 | 0 |
| 56 | Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | 1.072 | 153 | 0.006 | 0.097 | 0.644 | 0.740 | 3.25 | 12.01 | 0 |
| 57 | Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | 6.302 | 252 | 0.011 | 0.109 | 0.606 | 0.715 | 1.99 | 5.14 | 0 |
| 58 | USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | 4.366 | 18 | 0.011 | 0.027 | 0.678 | 0.705 | 29.00 | 141.43 | 0 |
| 59 | Idaho-Moose-Sheep-Goat-2025-2026.pdf | 4.472 | 52 | 0.010 | 0.039 | 0.660 | 0.700 | 11.80 | 26.80 | 0 |
| 60 | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 3.990 | 188 | 0.007 | 0.091 | 0.524 | 0.615 | 2.38 | 5.53 | 0 |
| 61 | Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf | 4.629 | 106 | 0.018 | 0.101 | 0.510 | 0.611 | 4.43 | 9.39 | 0 |
| 62 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 3.725 | 154 | 0.010 | 0.018 | 0.553 | 0.571 | 1.74 | 13.85 | 0 |
| 63 | JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | 1.643 | 75 | 0.003 | 0.066 | 0.478 | 0.544 | 5.71 | 10.86 | 0 |
| 64 | Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 0.559 | 92 | 0.010 | 0.008 | 0.531 | 0.539 | 5.17 | 10.06 | 0 |
| 65 | ATAK-CIV-User-Guide-v5.5-2025.pdf | 4.199 | 92 | 0.010 | 0.029 | 0.473 | 0.502 | 3.18 | 7.51 | 0 |
| 66 | NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | 3.046 | 140 | 0.006 | 0.066 | 0.428 | 0.493 | 2.71 | 6.72 | 0 |
| 67 | Army-TB-MED-593-Field-Waste-Management-2006.pdf | 0.996 | 58 | 0.003 | 0.130 | 0.360 | 0.489 | 4.61 | 14.88 | 0 |
| 68 | Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | 0.362 | 48 | 0.009 | 0.041 | 0.437 | 0.478 | 7.92 | 24.13 | 0 |
| 69 | PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 10.273 | 68 | 0.028 | 0.071 | 0.398 | 0.470 | 5.02 | 12.76 | 0 |
| 70 | NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | 30.651 | 172 | 0.075 | 0.079 | 0.362 | 0.441 | 1.47 | 6.88 | 0 |
| 71 | JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf | 2.878 | 41 | 0.009 | 0.042 | 0.381 | 0.423 | 5.81 | 21.41 | 0 |
| 72 | USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | 3.847 | 14 | 0.007 | 0.013 | 0.393 | 0.407 | 27.97 | 45.60 | 0 |
| 73 | USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | 1.677 | 14 | 0.004 | 0.028 | 0.367 | 0.395 | 26.72 | 48.06 | 0 |
| 74 | EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | 1.684 | 24 | 0.006 | 0.090 | 0.291 | 0.381 | 8.19 | 29.43 | 0 |
| 75 | USCG-Boaters-Guide-Federal-Requirements-2023.pdf | 2.546 | 49 | 0.006 | 0.044 | 0.297 | 0.341 | 4.59 | 13.81 | 0 |
| 76 | JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf | 3.948 | 41 | 0.008 | 0.026 | 0.308 | 0.335 | 6.06 | 20.52 | 0 |
| 77 | USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | 2.837 | 12 | 0.009 | 0.015 | 0.317 | 0.332 | 25.49 | 44.53 | 0 |
| 78 | USCourts-Federal-Rules-of-Evidence-2025.pdf | 0.166 | 44 | 0.001 | 0.003 | 0.328 | 0.331 | 7.55 | 14.00 | 0 |
| 79 | JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf | 2.559 | 33 | 0.005 | 0.033 | 0.293 | 0.327 | 8.15 | 27.72 | 0 |
| 80 | JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | 4.916 | 29 | 0.024 | 0.024 | 0.300 | 0.324 | 7.13 | 44.16 | 0 |
| 81 | FEMA-Are-You-Ready-P-2064-2020.pdf | 4.234 | 36 | 0.006 | 0.030 | 0.289 | 0.320 | 6.49 | 23.02 | 0 |
| 82 | USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | 1.444 | 32 | 0.016 | 0.003 | 0.305 | 0.308 | 8.87 | 19.61 | 0 |
| 83 | JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | 1.980 | 29 | 0.010 | 0.031 | 0.265 | 0.295 | 7.67 | 18.14 | 0 |
| 84 | JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | 2.006 | 32 | 0.004 | 0.041 | 0.242 | 0.283 | 7.06 | 18.68 | 0 |
| 85 | JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | 2.042 | 29 | 0.003 | 0.016 | 0.233 | 0.250 | 6.84 | 15.81 | 0 |
| 86 | JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | 1.297 | 23 | 0.003 | 0.018 | 0.218 | 0.236 | 8.71 | 15.43 | 0 |
| 87 | JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | 2.681 | 25 | 0.012 | 0.031 | 0.199 | 0.230 | 6.39 | 12.89 | 0 |
| 88 | JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | 1.223 | 21 | 0.003 | 0.014 | 0.211 | 0.226 | 10.46 | 17.92 | 0 |
| 89 | JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | 1.356 | 20 | 0.004 | 0.035 | 0.173 | 0.208 | 7.33 | 21.31 | 0 |
| 90 | USFS-One-Moving-Part-2020-Part04_Anatomy.pdf | 0.665 | 2 | 0.019 | 0.004 | 0.200 | 0.204 | 99.64 | 179.64 | 0 |
| 91 | USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 1.025 | 25 | 0.003 | 0.002 | 0.165 | 0.167 | 6.66 | 14.13 | 0 |
| 92 | JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | 1.203 | 26 | 0.004 | 0.013 | 0.148 | 0.161 | 5.49 | 12.43 | 0 |
| 93 | Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | 0.978 | 28 | 0.033 | 0.002 | 0.156 | 0.158 | 4.58 | 15.84 | 0 |
| 94 | USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | 1.767 | 6 | 0.005 | 0.012 | 0.135 | 0.147 | 21.43 | 28.98 | 0 |
| 95 | JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf | 3.338 | 24 | 0.010 | 0.019 | 0.121 | 0.139 | 5.02 | 9.07 | 0 |
| 96 | JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf | 0.293 | 9 | 0.002 | 0.013 | 0.125 | 0.137 | 12.91 | 33.50 | 0 |
| 97 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 3.763 | 34 | 0.010 | 0.004 | 0.132 | 0.136 | 2.23 | 11.90 | 0 |
| 98 | JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | 2.628 | 19 | 0.006 | 0.022 | 0.111 | 0.133 | 5.45 | 18.89 | 0 |
| 99 | cpsc-5123-portable-generator-hazards.pdf | 0.111 | 1 | 0.006 | 0.008 | 0.121 | 0.128 | 120.53 | 120.53 | 0 |
| 100 | USGS-Topographic-Map-Symbols.pdf | 2.198 | 4 | 0.005 | 0.019 | 0.101 | 0.120 | 25.43 | 29.53 | 0 |
| 101 | JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | 3.236 | 20 | 0.005 | 0.031 | 0.088 | 0.119 | 4.04 | 8.41 | 0 |
| 102 | USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 11.768 | 17 | 0.026 | 0.010 | 0.109 | 0.118 | 5.43 | 23.73 | 0 |
| 103 | UF-IFAS-ENH1383-Seed-Saving-2024.pdf | 4.876 | 10 | 0.016 | 0.017 | 0.099 | 0.116 | 7.89 | 18.97 | 0 |
| 104 | FDA-Potassium-Iodide-Guidance-2001.pdf | 0.041 | 15 | 0.001 | 0.002 | 0.114 | 0.116 | 6.06 | 20.62 | 0 |
| 105 | USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | 0.358 | 2 | 0.001 | 0.003 | 0.089 | 0.091 | 44.36 | 50.06 | 0 |
| 106 | USGS-US-Topo-Map-Symbols.pdf | 0.936 | 4 | 0.004 | 0.019 | 0.071 | 0.090 | 21.77 | 22.87 | 0 |
| 107 | USFS-One-Moving-Part-2020-Part01_Intro.pdf | 0.348 | 2 | 0.007 | 0.003 | 0.077 | 0.079 | 33.90 | 35.49 | 0 |
| 108 | JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | 1.396 | 13 | 0.007 | 0.014 | 0.060 | 0.074 | 4.25 | 9.19 | 0 |
| 109 | ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | 0.830 | 14 | 0.003 | 0.016 | 0.057 | 0.074 | 3.64 | 8.18 | 0 |
| 110 | FDA-Potassium-Iodide-QA-2002.pdf | 0.165 | 9 | 0.020 | 0.003 | 0.060 | 0.063 | 3.57 | 17.30 | 0 |
| 111 | United-Nations-Universal-Declaration-of-Human-Rights.pdf | 0.098 | 8 | 0.008 | 0.013 | 0.041 | 0.053 | 3.29 | 16.01 | 0 |
| 112 | CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | 0.141 | 1 | 0.006 | 0.008 | 0.032 | 0.040 | 31.67 | 31.67 | 0 |
| 113 | DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | 1.221 | 2 | 0.005 | 0.004 | 0.029 | 0.032 | 14.10 | 14.20 | 0 |
| 114 | EPA-Burn-Wise-Tips-2010-Historic.pdf | 0.065 | 1 | 0.004 | 0.001 | 0.030 | 0.031 | 30.10 | 30.10 | 0 |
| 115 | CDC-Make-Water-Safe-During-an-Emergency-2024.pdf | 0.731 | 1 | 0.006 | 0.003 | 0.027 | 0.030 | 26.89 | 26.89 | 0 |
| 116 | NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | 0.278 | 3 | 0.003 | 0.009 | 0.019 | 0.028 | 6.22 | 8.18 | 0 |
| 117 | USCG-Emergency-Radio-Procedures-Placard.pdf | 0.028 | 1 | 0.003 | 0.002 | 0.009 | 0.011 | 9.22 | 9.22 | 0 |
| 118 | USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf | 4.075 | 3 | 0.010 | 0.002 | 0.002 | 0.004 | 0.54 | 0.94 | 0 |
