# Markdown heading structure audit

**3,244 of 8,413 chunks lose or receive the wrong source context.** NOAA county entries account for 3,181 chunks that lose a meaningful H1 parent. The benchmark reference guide accounts for 63 chunks whose stored path incorrectly uses a line from fenced code. Two of those 63 chunks contain tables. The other 25 files had no heading-path mismatches in this replay.

## Scope and comparison

I replayed the 27 Markdown and plain-text sources named in the earlier audit. Every file’s chunk count matched that baseline. The bulk-import tree had 57 eligible Markdown/text paths on this pass. The 30 newer files are outside the specified 27-file comparison. The staged reference guide was checked mechanically for aggregate structure counts. The report contains no device-page particulars. See [the baseline file inventory](md-noise-audit-1-report.md).

The text importer preserves the original UTF-8 body and its line endings. I ran the existing UTF-16 chunker port at the app defaults, using 700 target and 1,000 maximum units. A separate source pass recognized ATX and Setext headings, tracked code fences, HTML comments and raw blocks, and identified table-associated spans. It followed the nearest preceding lower-level heading through gaps in the hierarchy. I compared the stored path with the source path at the first nonblank offset, at internal heading transitions, and across detected table spans. A body can touch more than one table. The single plain-text transcription has no Markdown hierarchy. See [the chunker mirror](../../tools/pdftext/md_chunker.py) and [the app chunker](../../android/app/src/main/java/com/bastion/terminal/data/Retrieval.kt).

The Kotlin code treats each H1 as a document-title reset. Its unit test expects `Signals` beneath `# Water`, so I treated initial document-title omission as intended. I separately checked later H1s that introduce distinct source sections. A repeated H1 with the same title adds no new context. This separates a parser error from meaningful context lost under its documented convention. See [RetrievalTest.kt](../../android/app/src/test/java/com/bastion/terminal/data/RetrievalTest.kt#L13).

## Mismatches

| Finding | Affected chunks | Evidence |
| --- | ---: | --- |
| Later H1 section omitted | 3,181 | NOAA Weather Radio Stations, chunks 1,038–4,218. Physical line 4,256 is `# NOAA Weather Radio by county`. The first county heading is on line 4,260 and its body starts at line 4,262, UTF-16 span [311,871, 312,032). Stored path `Autauga County, Alabama weather radio`. The source path also includes `NOAA Weather Radio by county`. The final affected body starts at line 16,982. |
| Fenced lines become stored headings | 63 | The reference guide contains 26 apparent heading events inside code. Thirty-six affected bodies start outside a fence, and 45 contain at least one nonblank line outside a fence. The false context can persist after the closing fence. |
| Table assigned to that false path | 2 | These are included in the 63 fenced-code cases. Each involves a different detected table region. The remaining 273 table-bearing chunks have the expected heading under the documented convention. |

There are 6,727 genuine heading events and 6,753 headings emitted by the port. All 6,727 genuine events were recognized. The extra 26 come from fences. No additional chunk crossed a genuine heading with unchanged path, had a label-only mismatch, or derived its heading from a table cell. The benchmark contained no genuine Setext headings.

The source has 141 jumps of two or more levels relative to the preceding heading. In 4,139 events the nearest actual parent is two or more levels higher in the hierarchy. Level gaps are valid. For example, FRS has an H2 at line 370 and an H4 at line 374. The following body retains both applicable headings. The FDA insulin example has an H3 at line 135 and an H5 at line 139, and the body at line 141 retains the H3 parent. The NWS SAME table’s two chunks on either side of the line 82 split keep their intended section path.

The apparent Setext markers in EPA disinfection are bare list markers on lines 18, 25, and 41. The three candidates in the USDA text transcription are ASCII table rulings on lines 117, 120, and 131. The USCG fenced example spans lines 119–130. It contains no heading event and keeps the surrounding path.

## Per-file reconciliation

The hierarchy column counts departures from the app’s documented H1 convention. The later H1 column counts intact device paths that lose contextual ancestry under that convention. The table column overlaps hierarchy mismatches.

| Source | Chunks | Genuine headings | Hierarchy errors | Later H1 context lost | Wrong table paths |
| --- | ---: | ---: | ---: | ---: | ---: |
| reference/Meshtastic-User-Guide-2026-11.md | 1,498 | 1,130 | 63 | 0 | 2 |
| Idaho-Legislature-Constitution.md | 301 | 23 | 0 | 0 | 0 |
| NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | 1,136 | 713 | 0 | 0 | 0 |
| NCVEC-Technician-Question-Pool-2026-2030-Answers.md | 108 | 36 | 0 | 0 | 0 |
| FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md | 246 | 70 | 0 | 0 | 0 |
| USDA-FSIS-Meat-Food-Safety-2026.md | 50 | 5 | 0 | 0 | 0 |
| FCC-47-CFR-Part-95-Personal-Radio-Services-2026.md | 218 | 179 | 0 | 0 | 0 |
| NWS-NOAA-Weather-Radio-SAME-Codes-2026.md | 136 | 64 | 0 | 0 | 0 |
| USCG-NAVCEN-Marine-VHF-Channels-2026.md | 28 | 18 | 0 | 0 | 0 |
| FDA-Insulin-Storage-Switching-Emergency.md | 26 | 18 | 0 | 0 | 0 |
| FCC-Personal-Radio-Services-Channels-2026.md | 35 | 21 | 0 | 0 | 0 |
| HHS-CHEMM-START-Triage-2026.md | 7 | 5 | 0 | 0 | 0 |
| HHS-CHEMM-SALT-Triage-2026.md | 25 | 21 | 0 | 0 | 0 |
| FDA-Safe-Drug-Use-After-Natural-Disaster.md | 11 | 8 | 0 | 0 | 0 |
| PNNL-PV-Battery-Storage-for-Power-Outages-2021.md | 22 | 11 | 0 | 0 | 0 |
| NOAA-Weather-Radio-Stations-US.md | 4,218 | 4,273 | 0 | 3,181 | 0 |
| NCHFP-Fermenting.md | 2 | 2 | 0 | 0 | 0 |
| NCHFP-Drying.md | 3 | 2 | 0 | 0 | 0 |
| EPA-Burn-Wise-Best-Wood-Burning-Practices-Historic.md | 9 | 6 | 0 | 0 | 0 |
| NARA-Articles-of-Confederation-1777.md | 32 | 2 | 0 | 0 | 0 |
| NARA-Bill-of-Rights-1791.md | 12 | 12 | 0 | 0 | 0 |
| NARA-US-Constitution-1787.md | 65 | 41 | 0 | 0 | 0 |
| NARA-Declaration-of-Independence-1776.md | 15 | 1 | 0 | 0 | 0 |
| NARA-US-Constitution-Amendments-11-27.md | 57 | 51 | 0 | 0 | 0 |
| FCC-Consumer-Guide-Personal-Radio-Services.md | 9 | 9 | 0 | 0 | 0 |
| EPA-Emergency-Disinfection-of-Drinking-Water-2026.md | 12 | 6 | 0 | 0 | 0 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | 132 | 0 | 0 | 0 | 0 |
| **Total** | **8,413** | **6,727** | **63** | **3,181** | **2** |

## Verification

| Check | Result |
| --- | --- |
| Host chunk and path replay | Tested all 27 files, 8,413 chunks, 204 detected table regions and 275 table-bearing chunks. Reconstructed stored heading events matched the mirror’s output for every chunk. Checked the NOAA first/last locators and independently reproduced the 26 non-guide results. |
| Controlled structures | Seven scratch controls passed. They cover skipped hierarchy with CRLF and supplementary UTF-16, fenced ATX, Setext, a hash in a pipe cell, a later H1, HTML comments, and trailing ATX hash markers. A fence can raise a false heading, while a valid Setext heading can be missed. These controls are separate from the actual kit counts. |
| Existing host tests | Nine passed with `python -B -m unittest discover -s tools/pdftext -p 'test_md*.py' -v`. |
| Android compile, run, and retrieval behavior | Untested. The checks used the host mirror and source inspection. Only this report was committed. |
