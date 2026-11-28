# Markdown noise in kit retrieval chunks

The host audit measured **8,413 chunks across 27 kit Markdown and text files**. It found a repeatable search regression from a split table row, URL and provenance text indexed as passage body, and a genuine station heading whose words are unavailable to body-only MATCH. The raw formatting and metadata counts are below.

## Three proposed changes, ranked by observed impact

1. **Keep source metadata and link destinations out of the searchable body.** Recognize complete generated HTML comments before chunking, move known provenance fields and detached source URLs to metadata, and keep inline link labels searchable. The Idaho Constitution ends with a single complete inventory comment containing 256 of its 257 URLs. In a host projection replacing the three standalone comments with paragraph boundaries, chunks fell from 301 to 264, indexed UTF-16 units from 186,707 to 153,095, and `"https*"` matches from 38 to 1. The substantive `preamble` query still matched one chunk. In the NCCIH compilation, omitting 60 exact `Source page:` URI lines in a host projection reduced `"https*"` hits from 259 to 199 and indexed UTF-16 units from 501,005 to 497,326. Keep the original source and its recoverable metadata. Some prose source introductions contain substantive facts, so apply a structured rule where the converter owns the fields.
2. **Keep a recognized Markdown table row together when it fits the hard limit.** NWS SAME source line 82 is `| Special Weather Statement | SPS | Operational |`. Chunk 9 ends with `| Special Weather Statement` and chunk 10 begins with `| SPS | Operational |`. The combined `"special*" "weather*" "statement*" "sps*"` query returned zero matches. An in-memory projection delimiting existing outer-pipe rows as paragraphs kept the whole row and yielded one match, while the file still had 136 chunks. The recovered row is 49 UTF-16 units. Keep row order and cell text, and add a separate check for rows exceeding the limit. Several FCC cuts move only a terminal pipe, with the actual cell values still together.
3. **Make useful heading terms available to candidate selection while retaining a separate evidence body.** In the NOAA station list, 1,035 of 4,218 chunks place the weather-radio wording in the heading while their bodies lack those words together. Anchorage KEC43 is an example. The literal body-only `"anchorage*" "weather*" "radio*"` query matched three other chunks and missed the station chunk. A host FTS4 index with a separate searchable heading column included the station, with 26 matches overall. The broader candidate set argues for a guarded heading match using a specific title term such as the station locality or call sign and measuring rank impact. Headings remain separate from quoted body evidence in the proposal.

## Measured markup

Body metrics include 4,262 `**` markers, 573 Markdown links, six autolinks, 772 HTTP(S) URLs, 7,216 table pipes, 90 HTML comments, tags or entities, and 132 source-header lines. The 6,753 raw ATX opener markers contributed zero occurrences to body text. The chunker isolates those headings and stores the heading path separately. Seven chunks inherit heading metadata that has a detected markup feature.

The measured spans cover 96,437 of 2,597,823 indexed UTF-16 units (3.71%) and overlap 9,269 of 407,441 estimated FTS4 tokens (2.27%) across 1,467 chunks. Markup categories can overlap. The union metrics count each affected unit or token once. Some source lines contain useful words. The overlap totals describe exposure to markup.

ASCII pipes, heading marks, and emphasis marks serve as token boundaries in host FTS4. A direct letter–`**`–letter scan found zero cases. A separate scan of raw boundaries between emitted chunks found zero adjacent alphanumeric cuts. The table example demonstrates a broken association between cells, and URL paths and HTML comments contribute literal searchable terms. The reference Meshtastic guide was included in aggregate measurements.

## Verification and reproduction

`tools/pdftext/md_chunker.py` copies Lane B's host Chunker implementation from `6ef3860`, `tools/retrieval-mirror/build_index.py`. The copied routine preserves Kotlin UTF-16 offsets. Its wrapper follows the mirror's SQLite body projection. It processes the original UTF-8 bytes of each plain-text source, preserving line endings. `Retrieval.kt:18–127` supplies the splitter behavior. `LibraryStore.kt:126–140` indexes the trimmed body and stores the heading separately.

`md_noise.py` uses lexical rules for known markup, table-row markers and labeled provenance. HTML includes complete comments as single features even when an individual comment spans multiple chunks. The affected-chunk TSV includes trimmed UTF-16 offsets. Its classifications are lexical estimates. The table rule also recognizes repeated converter rows with equal counts of whitespace-delimited pipes. A native SQLite fts4aux count independently confirmed all 407,441 body tokens. SQLite 3.49.1 was used directly for the three controlled projections above.

Nine host tests passed. The complete kit scan and targeted before/after FTS4 queries were run locally. App compilation, launch, device retrieval, and ranking changes are untested.

```powershell
$kit = 'C:\Users\ccie5\StudioProjects\Bastion\tools\kit'
$out = Join-Path $env:TEMP bastion-md-noise-audit
python -B tools/pdftext/md_noise.py --kit $kit --output $out
python -B -m unittest discover -s tools/pdftext -p 'test_md*.py' -v
```

## Per-file measurements

The feature counts are indexed body occurrences, except the ATX column which gives source / body. Affected chunks count bodies with at least one measured feature, and marked units are the deduplicated span length.

| File | Chunks | Affected | Marked UTF-16 | Token overlaps | Bold | Links | Autolinks | URLs | Pipes | ATX source/body | HTML | Source fields |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reference/Meshtastic-User-Guide-2026-11.md | 1498 | 969 | 40494 | 3970 | 3434 | 573 | 6 | 214 | 5077 | 1156/0 | 53 | 1 |
| Idaho-Legislature-Constitution.md | 301 | 39 | 33857 | 2315 | 0 | 0 | 0 | 257 | 0 | 23/0 | 3 | 4 |
| NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md | 1136 | 262 | 9526 | 1743 | 0 | 0 | 0 | 264 | 0 | 713/0 | 0 | 61 |
| NCVEC-Technician-Question-Pool-2026-2030-Answers.md | 108 | 108 | 2229 | 107 | 818 | 0 | 0 | 1 | 0 | 36/0 | 0 | 1 |
| FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md | 246 | 17 | 1158 | 39 | 0 | 0 | 0 | 1 | 936 | 70/0 | 0 | 1 |
| USDA-FSIS-Meat-Food-Safety-2026.md | 50 | 10 | 878 | 134 | 0 | 0 | 0 | 5 | 0 | 5/0 | 8 | 5 |
| FCC-47-CFR-Part-95-Personal-Radio-Services-2026.md | 218 | 10 | 798 | 88 | 0 | 0 | 0 | 4 | 270 | 179/0 | 0 | 1 |
| NWS-NOAA-Weather-Radio-SAME-Codes-2026.md | 136 | 6 | 754 | 78 | 10 | 0 | 0 | 4 | 252 | 64/0 | 0 | 1 |
| USCG-NAVCEN-Marine-VHF-Channels-2026.md | 28 | 8 | 554 | 35 | 0 | 0 | 0 | 3 | 345 | 18/0 | 0 | 1 |
| FDA-Insulin-Storage-Switching-Emergency.md | 26 | 4 | 498 | 64 | 0 | 0 | 0 | 1 | 16 | 18/0 | 2 | 4 |
| FCC-Personal-Radio-Services-Channels-2026.md | 35 | 4 | 470 | 20 | 0 | 0 | 0 | 1 | 302 | 21/0 | 0 | 1 |
| HHS-CHEMM-START-Triage-2026.md | 7 | 2 | 459 | 58 | 0 | 0 | 0 | 1 | 0 | 5/0 | 2 | 4 |
| HHS-CHEMM-SALT-Triage-2026.md | 25 | 2 | 458 | 58 | 0 | 0 | 0 | 1 | 0 | 21/0 | 2 | 4 |
| FDA-Safe-Drug-Use-After-Natural-Disaster.md | 11 | 2 | 440 | 61 | 0 | 0 | 0 | 1 | 0 | 8/0 | 2 | 4 |
| PNNL-PV-Battery-Storage-for-Power-Outages-2021.md | 22 | 2 | 405 | 50 | 0 | 0 | 0 | 1 | 0 | 11/0 | 2 | 4 |
| NOAA-Weather-Radio-Stations-US.md | 4218 | 1 | 382 | 66 | 0 | 0 | 0 | 0 | 0 | 4273/0 | 0 | 1 |
| NCHFP-Fermenting.md | 2 | 2 | 375 | 48 | 0 | 0 | 0 | 1 | 0 | 2/0 | 2 | 4 |
| NCHFP-Drying.md | 3 | 2 | 371 | 48 | 0 | 0 | 0 | 1 | 0 | 2/0 | 2 | 4 |
| EPA-Burn-Wise-Best-Wood-Burning-Practices-Historic.md | 9 | 2 | 360 | 45 | 0 | 0 | 0 | 1 | 0 | 6/0 | 2 | 4 |
| NARA-Articles-of-Confederation-1777.md | 32 | 2 | 310 | 35 | 0 | 0 | 0 | 1 | 0 | 2/0 | 2 | 4 |
| NARA-Bill-of-Rights-1791.md | 12 | 2 | 304 | 36 | 0 | 0 | 0 | 1 | 0 | 12/0 | 2 | 4 |
| NARA-US-Constitution-1787.md | 65 | 2 | 302 | 34 | 0 | 0 | 0 | 1 | 0 | 41/0 | 2 | 4 |
| NARA-Declaration-of-Independence-1776.md | 15 | 2 | 301 | 34 | 0 | 0 | 0 | 1 | 0 | 1/0 | 2 | 4 |
| NARA-US-Constitution-Amendments-11-27.md | 57 | 2 | 295 | 35 | 0 | 0 | 0 | 1 | 0 | 51/0 | 2 | 4 |
| FCC-Consumer-Guide-Personal-Radio-Services.md | 9 | 3 | 251 | 40 | 0 | 0 | 0 | 4 | 0 | 9/0 | 0 | 1 |
| EPA-Emergency-Disinfection-of-Drinking-Water-2026.md | 12 | 2 | 208 | 28 | 0 | 0 | 0 | 1 | 18 | 6/0 | 0 | 1 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | 132 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 | 0 | 0 |
