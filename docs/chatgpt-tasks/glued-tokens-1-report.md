# Unicode separators and FTS4 prefix loss in kit PDFs

## Proposed normalization

Normalize space separators and selected printable separators while preserving apostrophes, numeric punctuation, and combining marks. Apply the change in `android/app/src/main/java/com/bastion/terminal/data/DocExtract.kt:144–149`, as a pass after current normalization, followed by horizontal whitespace collapse and trim. Handle discretionary soft-hyphen wraps before deleting the remaining soft hyphens. This is evidence for the next app change.

Use Unicode letter adjacency for the limited punctuation rules below. Space runs can be collapsed together. Convert printable dashes only as single characters directly between letters. Preserve mixed or repeated dash runs. Between-letter counts are an inventory of observable FTS4 behavior. The fragment after punctuation can be a suffix, name component, or extracted artifact.

| Input | Exact proposed action | Rationale |
| --- | --- | --- |
| Unicode `Zs` including U+00A0, U+2002, U+2009 and U+202F | ASCII space, except when the run separates decimal digits | Adds a token boundary while preserving numeric grouping. Keep zero-width controls and combining marks. |
| U+2010 hyphen, U+2011 nonbreaking hyphen, U+2012 figure dash, U+2013 en dash | ASCII `-` when between letters | Keeps a visible separator and gives FTS4 two prefixes. Keep numeric ranges and existing line boundaries. |
| U+2014 em dash and U+2015 horizontal bar | ASCII space between letters | Restores the boundary between prose terms. Keep dashes next to numbers or other punctuation. |
| U+2212 minus | ASCII `-` between letters | Gives a token boundary and retains a visible minus. Keep signs and ranges involving digits. |
| U+00AD soft hyphen | Delete. Consume one following LF only when a letter is followed by soft hyphen, LF, and a lowercase letter | Restores discretionary splits such as `petrol\u00AD\neum` → `petroleum`. Keep blank-line boundaries. |
| U+2019 right single quote | Preserve | 17,840 of 20,023 immediate letter-letter positions precede the fragments `s`, `t`, `d`, `m`, `re`, `ve`, or `ll`. Other cases include proper names. The right fragment can be unreachable at that occurrence without being an independent word to recover. |
| U+FFFD and all other unsupported points | Preserve in this proposal | U+FFFD has separate evidence in `normalize-fix-1`. Glyph semantics vary for combining marks, zero-width controls, symbols, and extraction artifacts. |

The kit contains 54 soft hyphens. The audit counted 28 line wraps bounded by letters, 26 of which meet the exact lowercase join guard. Seventeen occur in the FEMA/ORNL wood-gas manual and nine in the Northern Idaho forest plants guide. The corpus also has 26,338 digit–digit U+2013 instances, 1,284 digit–digit U+2014 instances, and 632 U+2212 occurrences immediately before a decimal digit. These contexts motivated the numeric guards.

## Host verification and method

SQLite's FTS4 `simple` tokenizer folds ASCII case, treats ASCII punctuation as separators, and retains non-ASCII bytes in the token. The app's query form is `"word*"`, with the asterisk inside the quotes. A word fragment counts as hidden when its full spelling fails to prefix-match its containing token. Other tokens of the same word can still match. The kit-wide count describes the 118 PDF caches, including the two PDFs below the app's acceptance threshold. It models the extracted text and does not measure retrieval rank or actual chunk matches.

Host SQLite 3.49.1 verified the isolated prefix behavior for all 29 observed points and 15 additional suspects. Seven Python tests passed. The 29 Kotlin vectors were checked with 58 actual before/after `MATCH` queries. These are host results. Kotlin compilation, app launch, on-device indexing, and retrieval are untested.

## Kit results

The 118 PDFs contain 32,347 bracketed separator runs. They hide **30,701 following-fragment occurrences**, comprising 1,962 distinct fragments. Of the hidden occurrences, 765 have no alternate token prefix in their PDF and 376 have no alternate prefix in any kit PDF. The latter represent 251 distinct fragments. Keeping documents and occurrences separate avoids treating every hidden fragment as an unavailable word.

Immediate counts require the character directly between two letters. Run counts include each character occurrence in a non-ASCII, non-letter run bracketed by letter groups. An occurrence after a mixed run can be assigned to multiple Unicode points, so the per-point rows can overlap. The deduplicated document and kit totals count each affected following fragment once.

The proposed separator rules restore the boundary for **8,678 measured occurrences**, using the same prefix test and counting each eligible original run once. This estimate includes 8,045 singleton em dashes, 517 en dashes, 42 space runs, 40 minus signs, 17 horizontal bars, nine hyphens, and eight figure dashes. Discretionary line joins are separate. This total excludes sequences such as `alpha—alpha` where the original token already supports the full right-hand prefix.

Middle dots deserve source-specific review. They hide 554 fragments across two source patterns. The Northern Idaho forest guide has damaged words such as `tr·ees`, while the NIST SI guide uses `·` in unit multiplication. U+F001 and U+F002 hide 252 fragments in the Special Operations Forces Medical Handbook and resemble misdecoded `fi` and `fl` font ligatures. Spacing or deleting these points would alter legitimate text or fail to rebuild the word. The proposal leaves them intact.

The U+FFFD row is limited to letter-bounded runs and includes 2,413 hidden fragments kit-wide. The earlier canning estimate of 3,469 used the broader post-replacement rule, including runs after digits and punctuation and runs at token start.

## Reproduce

```powershell
$kit = 'C:\Users\ccie5\StudioProjects\Bastion\tools\kit'
$out = Join-Path $env:TEMP bastion-glued-tokens-audit
python -B tools/pdftext/glued_tokens.py --kit $kit --output $out
python -B tools/pdftext/glue_vectors.py
python -B -m unittest discover -s tools/pdftext -p 'test_glue*.py' -v
```

The tool emits full per-point, per-document, and per-document-by-point TSVs. The input cache matches the parity report's SHA-256 manifest.

## Character classes

Unicode categories identify the character class. Investigated points without any letter-bounded occurrences have zero counts.

| Class | Code point | Name | Immediate | In runs | Hidden occurrences | Distinct fragments | No prefix in own PDF | No prefix in kit |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cf | U+00AD | SOFT HYPHEN | 0 | 0 | 0 | 0 | 0 | 0 |
| Co | U+F001 | UNNAMED | 141 | 141 | 141 | 37 | 59 | 33 |
| Co | U+F002 | UNNAMED | 111 | 111 | 111 | 26 | 93 | 62 |
| Mn | U+0301 | COMBINING ACUTE ACCENT | 6 | 6 | 6 | 2 | 0 | 0 |
| Pd | U+2010 | HYPHEN | 9 | 9 | 9 | 8 | 0 | 0 |
| Pd | U+2011 | NON-BREAKING HYPHEN | 0 | 0 | 0 | 0 | 0 | 0 |
| Pd | U+2012 | FIGURE DASH | 8 | 8 | 8 | 4 | 0 | 0 |
| Pd | U+2013 | EN DASH | 517 | 522 | 522 | 283 | 41 | 11 |
| Pd | U+2014 | EM DASH | 8181 | 8355 | 8214 | 1031 | 101 | 11 |
| Pd | U+2015 | HORIZONTAL BAR | 17 | 17 | 17 | 15 | 0 | 0 |
| Pf | U+2019 | RIGHT SINGLE QUOTATION MARK | 20023 | 20047 | 18560 | 110 | 186 | 55 |
| Pf | U+201D | RIGHT DOUBLE QUOTATION MARK | 19 | 147 | 144 | 76 | 4 | 2 |
| Pi | U+00AB | LEFT-POINTING DOUBLE ANGLE QUOTATION MARK | 2 | 2 | 2 | 2 | 0 | 0 |
| Pi | U+2018 | LEFT SINGLE QUOTATION MARK | 7 | 7 | 7 | 6 | 2 | 2 |
| Pi | U+201C | LEFT DOUBLE QUOTATION MARK | 6 | 31 | 29 | 25 | 1 | 1 |
| Po | U+00A7 | SECTION SIGN | 2 | 2 | 2 | 2 | 2 | 1 |
| Po | U+00B7 | MIDDLE DOT | 528 | 564 | 554 | 252 | 124 | 90 |
| Po | U+2022 | BULLET | 32 | 65 | 63 | 56 | 19 | 12 |
| Po | U+2026 | HORIZONTAL ELLIPSIS | 4 | 68 | 11 | 11 | 3 | 0 |
| Po | U+2033 | DOUBLE PRIME | 0 | 2 | 2 | 2 | 0 | 0 |
| Sc | U+00A3 | POUND SIGN | 1 | 3 | 2 | 2 | 2 | 1 |
| Sc | U+20AC | EURO SIGN | 1 | 1 | 1 | 1 | 0 | 0 |
| Sm | U+00B1 | PLUS-MINUS SIGN | 1 | 1 | 0 | 0 | 0 | 0 |
| Sm | U+2212 | MINUS SIGN | 40 | 40 | 40 | 27 | 0 | 0 |
| So | U+00AE | REGISTERED SIGN | 0 | 1 | 1 | 1 | 1 | 0 |
| So | U+00B0 | DEGREE SIGN | 3 | 3 | 3 | 1 | 0 | 0 |
| So | U+25A1 | WHITE SQUARE | 7 | 7 | 7 | 6 | 3 | 0 |
| So | U+FFFD | REPLACEMENT CHARACTER | 2416 | 2425 | 2413 | 340 | 132 | 100 |
| Zs | U+00A0 | NO-BREAK SPACE | 3 | 3 | 3 | 2 | 1 | 0 |
| Zs | U+1680 | OGHAM SPACE MARK | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2000 | EN QUAD | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2001 | EM QUAD | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2002 | EN SPACE | 35 | 37 | 36 | 31 | 4 | 0 |
| Zs | U+2003 | EM SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2004 | THREE-PER-EM SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2005 | FOUR-PER-EM SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2006 | SIX-PER-EM SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2007 | FIGURE SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2008 | PUNCTUATION SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+2009 | THIN SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+200A | HAIR SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+202F | NARROW NO-BREAK SPACE | 3 | 3 | 3 | 3 | 1 | 0 |
| Zs | U+205F | MEDIUM MATHEMATICAL SPACE | 0 | 0 | 0 | 0 | 0 | 0 |
| Zs | U+3000 | IDEOGRAPHIC SPACE | 0 | 0 | 0 | 0 | 0 | 0 |

## Kotlin test vectors

Input and expected values use Kotlin string escapes. The prefix columns show the actual host SQLite result.

| Case | Input | Expected | Prefix | Match before / after |
| --- | --- | --- | --- | --- |
| no_break_space | `"Field\u00a0Guide"` | `"Field Guide"` | `guide` | 0 / 1 |
| mixed_spacing | `"Field\u2002\u2009\u202fGuide"` | `"Field Guide"` | `guide` | 0 / 1 |
| figure_space | `"Field\u2007Guide"` | `"Field Guide"` | `guide` | 0 / 1 |
| ideographic_space | `"Field\u3000Guide"` | `"Field Guide"` | `guide` | 0 / 1 |
| digit_grouping | `"count 1\u202f000"` | `"count 1\u202f000"` | `000` | 0 / 0 |
| mixed_digit_grouping | `"count 1\u2009\u202f000"` | `"count 1\u2009\u202f000"` | `000` | 0 / 0 |
| value_and_unit | `"width 8\u2009mm"` | `"width 8 mm"` | `mm` | 0 / 1 |
| hyphen | `"cross\u2010link"` | `"cross-link"` | `link` | 0 / 1 |
| nonbreaking_hyphen | `"cross\u2011link"` | `"cross-link"` | `link` | 0 / 1 |
| figure_dash | `"cross\u2012link"` | `"cross-link"` | `link` | 0 / 1 |
| en_dash | `"open\u2013closed"` | `"open-closed"` | `closed` | 0 / 1 |
| em_dash | `"north\u2014anchor"` | `"north anchor"` | `anchor` | 0 / 1 |
| horizontal_bar | `"north\u2015anchor"` | `"north anchor"` | `anchor` | 0 / 1 |
| minus_between_letters | `"expression x\u2212a"` | `"expression x-a"` | `a` | 0 / 1 |
| hard_wrap | `"cross\u2011\nlink"` | `"cross\u2011\nlink"` | `link` | 1 / 1 |
| numeric_figure_dash | `"pages 3\u20125"` | `"pages 3\u20125"` | `5` | 0 / 0 |
| numeric_en_dash | `"pages 3\u20135"` | `"pages 3\u20135"` | `5` | 0 / 0 |
| numeric_em_dash | `"figure 8\u2014label"` | `"figure 8\u2014label"` | `label` | 0 / 0 |
| numeric_horizontal_bar | `"figure 8\u2015label"` | `"figure 8\u2015label"` | `label` | 0 / 0 |
| numeric_minus | `"label \u221212"` | `"label \u221212"` | `12` | 0 / 0 |
| dash_run_preserved | `"north\u2014\u2014anchor"` | `"north\u2014\u2014anchor"` | `anchor` | 0 / 0 |
| soft_hyphen_inline | `"petro\u00adleum"` | `"petroleum"` | `petroleum` | 0 / 1 |
| soft_hyphen_wrap | `"petrol\u00ad\r\neum"` | `"petroleum"` | `petroleum` | 0 / 1 |
| soft_hyphen_paragraph | `"petrol\u00ad\n\neum"` | `"petrol\n\neum"` | `petroleum` | 0 / 0 |
| soft_hyphen_heading | `"petrol\u00ad\nEngine"` | `"petrol\nEngine"` | `engine` | 1 / 1 |
| ascii_hyphen_wrap | `"petrol-\neum"` | `"petroleum"` | `petroleum` | 1 / 1 |
| apostrophe | `"home\u2019s anchor"` | `"home\u2019s anchor"` | `s` | 0 / 0 |
| accent_preserved | `"cafe\u0301teria"` | `"cafe\u0301teria"` | `teria` | 0 / 0 |
| replacement_separate | `"field\ufffdguide"` | `"field\ufffdguide"` | `guide` | 0 / 0 |

## Per-document measurements

The per-point column lists occurrences in letter-bracketed runs and hidden fragments for that point. Document-level hidden counts are deduplicated. The TSV also records immediate occurrences by point.

| PDF | Pages | Runs | Hidden | No PDF prefix | No kit prefix | Soft wraps | Point occurrences / hidden |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| GPO-Constitution-Annotated-2022.pdf | 2780 | 15078 | 14203 | 100 | 44 | 0 | U+2013 25/25, U+2014 3842/3820, U+2018 1/1, U+2019 11225/10372, U+201C 25/23, U+201D 111/108 |
| GPO-Constitution-Annotated-2024-Supplement.pdf | 482 | 3516 | 3396 | 44 | 2 | 0 | U+2013 3/3, U+2014 656/653, U+2019 2861/2744, U+201C 3/3, U+201D 14/14, U+2033 2/2 |
| USDA-Complete-Guide-to-Home-Canning-2015.pdf | 193 | 2644 | 2633 | 150 | 110 | 0 | U+2013 30/30, U+2014 176/176, U+2019 21/18, U+FFFD 2424/2412 |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 92 | 1417 | 1339 | 15 | 1 | 0 | U+2014 1417/1339 |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf | 380 | 976 | 942 | 27 | 5 | 0 | U+2013 339/339, U+2014 168/168, U+2019 431/397, U+2212 38/38 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 723 | 774 | 755 | 156 | 97 | 0 | U+2013 22/22, U+2014 46/46, U+2019 454/435, U+201D 1/1, U+F001 141/141, U+F002 111/111 |
| USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf | 142 | 616 | 606 | 0 | 0 | 0 | U+0301 2/2, U+2014 246/246, U+2019 368/358 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 255 | 531 | 522 | 129 | 94 | 11 | U+00A7 2/2, U+00AB 2/2, U+00B1 1/0, U+00B7 491/482, U+2014 2/2, U+2019 2/2, U+2022 65/63, U+20AC 1/1 |
| USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf | 95 | 444 | 440 | 0 | 0 | 0 | U+0301 2/2, U+2013 1/1, U+2014 96/96, U+2019 345/341 |
| Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf | 240 | 506 | 383 | 4 | 1 | 0 | U+2013 6/6, U+2014 178/177, U+2019 322/200, U+201C 1/1, U+201D 1/1 |
| WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 492 | 378 | 376 | 0 | 0 | 0 | U+2013 8/8, U+2014 24/24, U+2019 346/344 |
| Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf | 338 | 263 | 254 | 1 | 0 | 0 | U+2014 144/137, U+2018 1/1, U+2019 118/116 |
| Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf | 356 | 243 | 228 | 1 | 0 | 0 | U+2014 229/215, U+2019 14/13 |
| USCourts-Federal-Rules-of-Evidence-2025.pdf | 44 | 229 | 225 | 2 | 0 | 0 | U+0301 2/2, U+2014 70/68, U+2019 157/155 |
| Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf | 254 | 220 | 209 | 0 | 0 | 0 | U+2013 6/6, U+2014 10/10, U+2019 204/193 |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf | 206 | 224 | 207 | 1 | 0 | 0 | U+2010 8/8, U+2013 7/7, U+2014 50/50, U+2019 159/142 |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 410 | 278 | 204 | 0 | 0 | 0 | U+2014 4/4, U+2019 274/200 |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf | 268 | 194 | 192 | 10 | 3 | 0 | U+2013 14/14, U+2014 71/70, U+2019 106/105, U+2026 3/3 |
| FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf | 258 | 196 | 185 | 4 | 0 | 0 | U+2012 8/8, U+2014 47/47, U+2015 14/14, U+2019 126/115, U+201C 1/1, U+201D 1/1 |
| PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf | 173 | 168 | 165 | 1 | 0 | 0 | U+2014 61/61, U+2019 107/104 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 290 | 168 | 152 | 10 | 4 | 0 | U+2014 1/1, U+2018 5/5, U+2019 144/128, U+201C 1/1, U+201D 17/17 |
| Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf | 317 | 148 | 141 | 1 | 0 | 0 | U+2014 146/140, U+2019 2/1 |
| Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf | 259 | 144 | 140 | 1 | 0 | 0 | U+2014 124/121, U+2019 20/19 |
| Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf | 142 | 120 | 117 | 3 | 1 | 0 | U+2013 5/5, U+2014 28/28, U+2019 87/84 |
| FEMA-National-Incident-Management-System-Third-Edition-2017.pdf | 133 | 127 | 117 | 0 | 0 | 0 | U+2013 3/3, U+2014 35/35, U+2019 89/79 |
| Army-ATP-4-02.85-Chemical-Casualties-2016.pdf | 182 | 105 | 104 | 2 | 0 | 0 | U+2014 27/27, U+2019 78/77 |
| NIST-SP-811-Guide-to-SI-2008.pdf | 90 | 103 | 102 | 8 | 7 | 0 | U+00B7 73/72, U+2014 17/17, U+2019 13/13, U+201D 1/1 |
| Idaho-Big-Game-Seasons-Rules-2026.pdf | 125 | 106 | 101 | 1 | 0 | 0 | U+2014 16/16, U+2019 90/85 |
| Army-ATP-3-50.21-Survival-2018.pdf | 228 | 107 | 100 | 1 | 0 | 0 | U+2014 35/35, U+2019 72/65 |
| WHO-ICRC-Basic-Emergency-Care-2018.pdf | 240 | 96 | 96 | 1 | 0 | 0 | U+00A0 2/2, U+2013 1/1, U+2019 93/93 |
| Idaho-Migratory-Game-Bird-2026-2027.pdf | 36 | 98 | 94 | 7 | 0 | 0 | U+2002 32/32, U+2014 15/15, U+2019 51/47 |
| FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf | 105 | 90 | 83 | 0 | 0 | 0 | U+2013 1/1, U+2019 89/82 |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 177 | 99 | 80 | 1 | 0 | 0 | U+2013 1/1, U+2014 7/7, U+2019 91/72 |
| Idaho-Fishing-Seasons-Rules-2025-2027.pdf | 80 | 78 | 75 | 2 | 1 | 0 | U+2014 2/2, U+2019 76/73 |
| Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf | 55 | 78 | 73 | 1 | 0 | 0 | U+2002 3/2, U+2014 7/7, U+2019 68/63, U+201D 1/1 |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | 32 | 70 | 70 | 10 | 0 | 0 | U+2014 70/70 |
| Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf | 174 | 83 | 67 | 1 | 0 | 0 | U+2013 3/3, U+2014 12/12, U+2019 68/52 |
| PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf | 68 | 62 | 62 | 0 | 0 | 0 | U+2014 13/13, U+2019 49/49 |
| NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf | 140 | 62 | 60 | 4 | 0 | 0 | U+2013 1/1, U+2014 4/4, U+2019 46/44, U+2026 1/1, U+202F 3/3, U+25A1 7/7 |
| Idaho-Moose-Sheep-Goat-2025-2026.pdf | 52 | 62 | 59 | 2 | 0 | 0 | U+2002 2/2, U+2014 3/3, U+2019 57/54 |
| JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf | 136 | 59 | 57 | 6 | 4 | 0 | U+2014 3/3, U+2019 56/54 |
| Army-TB-MED-577-Field-Water-Supplies-2010.pdf | 202 | 57 | 56 | 0 | 0 | 0 | U+2013 15/15, U+2014 5/5, U+2019 37/36 |
| Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf | 252 | 55 | 54 | 0 | 0 | 0 | U+2019 53/52, U+2212 2/2 |
| Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf | 349 | 58 | 53 | 0 | 0 | 0 | U+2014 4/4, U+2019 54/49 |
| Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf | 144 | 58 | 51 | 0 | 0 | 0 | U+2013 4/4, U+2015 3/3, U+2019 50/43, U+FFFD 1/1 |
| NWCG-Basic-Land-Navigation-PMS-475-2016.pdf | 172 | 51 | 48 | 0 | 0 | 0 | U+2019 51/48 |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf | 136 | 59 | 47 | 6 | 0 | 0 | U+2010 1/1, U+2014 23/23, U+2019 35/23 |
| Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf | 275 | 55 | 47 | 1 | 0 | 0 | U+2019 55/47 |
| Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf | 106 | 67 | 47 | 0 | 0 | 0 | U+2014 15/15, U+2019 52/32 |
| USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | 14 | 51 | 47 | 6 | 0 | 0 | U+2013 5/5, U+2014 38/36, U+2019 8/6 |
| army-tm-3-34-46-electrical-systems.pdf | 268 | 43 | 43 | 0 | 0 | 0 | U+2014 12/12, U+2019 31/31 |
| USCG-Boaters-Guide-Federal-Requirements-2023.pdf | 49 | 44 | 41 | 0 | 0 | 0 | U+2014 1/1, U+2019 43/40 |
| ATAK-CIV-User-Guide-v5.5-2025.pdf | 92 | 47 | 39 | 0 | 0 | 0 | U+2019 47/39 |
| FEMA-Are-You-Ready-P-2064-2020.pdf | 36 | 39 | 38 | 3 | 0 | 0 | U+2014 11/11, U+2019 28/27 |
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 245 | 36 | 35 | 5 | 0 | 0 | U+2014 24/23, U+2019 5/5, U+2026 64/7 |
| Army-TB-MED-507-Heat-Stress-Control-2022.pdf | 81 | 34 | 33 | 4 | 0 | 0 | U+2013 2/2, U+2014 1/1, U+2019 31/30 |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | 91 | 33 | 33 | 4 | 0 | 17 | U+2014 1/1, U+2019 32/32 |
| JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf | 75 | 32 | 31 | 1 | 0 | 0 | U+2013 1/1, U+2019 31/30 |
| JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf | 33 | 30 | 30 | 0 | 0 | 0 | U+2019 30/30 |
| USFS-One-Moving-Part-2020-Part05_Types.pdf | 24 | 33 | 30 | 3 | 0 | 0 | U+2014 15/15, U+2019 18/15 |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 192 | 30 | 28 | 0 | 0 | 0 | U+2013 2/2, U+2019 28/26 |
| JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf | 25 | 26 | 26 | 2 | 0 | 0 | U+2014 4/4, U+2019 22/22 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 154 | 27 | 26 | 0 | 0 | 0 | U+2014 24/23, U+2019 3/3 |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | 24 | 26 | 24 | 2 | 0 | 0 | U+2019 26/24 |
| Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf | 364 | 26 | 22 | 0 | 0 | 0 | U+2014 3/3, U+2019 23/19 |
| Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf | 48 | 22 | 18 | 4 | 0 | 0 | U+2013 1/1, U+2014 5/5, U+2019 16/12 |
| UF-IFAS-ENH1383-Seed-Saving-2024.pdf | 10 | 19 | 18 | 1 | 0 | 0 | U+00A0 1/1, U+2019 18/17 |
| USFS-One-Moving-Part-2020-Chapter-11a.pdf | 28 | 20 | 18 | 0 | 0 | 0 | U+2013 2/2, U+2014 9/9, U+2019 9/7 |
| JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf | 23 | 17 | 17 | 1 | 0 | 0 | U+2013 2/2, U+2019 15/15 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 156 | 18 | 16 | 0 | 0 | 0 | U+2019 18/16 |
| AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf | 64 | 15 | 15 | 0 | 0 | 0 | U+2013 2/2, U+2019 13/13 |
| JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf | 32 | 15 | 15 | 0 | 0 | 0 | U+2014 3/3, U+2019 12/12 |
| JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf | 26 | 14 | 14 | 0 | 0 | 0 | U+2019 14/14 |
| JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf | 41 | 13 | 13 | 0 | 0 | 0 | U+2019 13/13 |
| JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf | 41 | 13 | 13 | 0 | 0 | 0 | U+2014 1/1, U+2019 12/12 |
| USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf | 18 | 13 | 13 | 1 | 0 | 0 | U+2013 1/1, U+2014 4/4, U+2019 8/8 |
| JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf | 19 | 12 | 12 | 0 | 0 | 0 | U+2014 1/1, U+2019 11/11 |
| JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf | 20 | 12 | 12 | 1 | 0 | 0 | U+2019 12/12 |
| JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf | 29 | 13 | 12 | 0 | 0 | 0 | U+2014 1/1, U+2019 12/11 |
| JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf | 29 | 12 | 11 | 1 | 0 | 0 | U+2013 1/1, U+2014 1/1, U+2019 10/9 |
| USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | 22 | 10 | 10 | 0 | 0 | 0 | U+2014 7/7, U+2019 3/3 |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf | 58 | 9 | 9 | 0 | 0 | 0 | U+2014 5/5, U+2019 4/4 |
| JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf | 21 | 9 | 9 | 0 | 0 | 0 | U+2013 1/1, U+2014 1/1, U+2019 7/7 |
| JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf | 20 | 8 | 8 | 0 | 0 | 0 | U+2019 8/8 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 34 | 7 | 7 | 3 | 1 | 0 | U+00A3 3/2, U+2014 5/5 |
| USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | 24 | 7 | 7 | 2 | 0 | 0 | U+2013 2/2, U+2014 3/3, U+2019 2/2 |
| ATAK-CIV-Icon-Glossary-v5.5-2024.pdf | 14 | 6 | 6 | 0 | 0 | 0 | U+2019 6/6 |
| USFS-One-Moving-Part-2020-Part07_Files.pdf | 10 | 6 | 6 | 1 | 0 | 0 | U+2014 4/4, U+2019 2/2 |
| DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf | 2 | 5 | 5 | 1 | 0 | 0 | U+00AE 1/1, U+2013 1/1, U+2019 4/4 |
| FDA-Potassium-Iodide-Guidance-2001.pdf | 15 | 5 | 5 | 1 | 1 | 0 | U+2019 5/5 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | 153 | 5 | 5 | 0 | 0 | 0 | U+00B0 3/3, U+2014 1/1, U+2019 1/1 |
| USGS-US-Topo-Map-Symbols.pdf | 4 | 5 | 5 | 0 | 0 | 0 | U+2019 5/5 |
| Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | 28 | 5 | 5 | 0 | 0 | 0 | U+2014 5/5 |
| JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf | 29 | 4 | 4 | 0 | 0 | 0 | U+2013 1/1, U+2014 1/1, U+2019 2/2 |
| Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf | 188 | 5 | 4 | 0 | 0 | 0 | U+2019 5/4 |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 17 | 4 | 4 | 0 | 0 | 0 | U+2014 4/4 |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 25 | 4 | 4 | 0 | 0 | 0 | U+2014 4/4 |
| USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | 12 | 4 | 4 | 1 | 0 | 0 | U+2014 3/3, U+2019 1/1 |
| USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | 14 | 4 | 4 | 0 | 0 | 0 | U+2019 4/4 |
| FDA-Potassium-Iodide-QA-2002.pdf | 9 | 3 | 3 | 0 | 0 | 0 | U+2019 3/3 |
| NOAA-NWS-Cloudwise-Cloud-Chart.pdf | 2 | 3 | 3 | 0 | 0 | 0 | U+2019 3/3 |
| USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf | 3 | 3 | 3 | 1 | 0 | 0 | U+2013 1/1, U+2014 1/1, U+2019 1/1 |
| USFS-One-Moving-Part-2020-Part01_Intro.pdf | 2 | 3 | 3 | 0 | 0 | 0 | U+2019 3/3 |
| USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf | 2 | 3 | 3 | 0 | 0 | 0 | U+2019 3/3 |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | 1 | 2 | 2 | 0 | 0 | 0 | U+2019 2/2 |
| JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf | 24 | 2 | 2 | 0 | 0 | 0 | U+2019 2/2 |
| USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | 6 | 2 | 2 | 1 | 0 | 0 | U+2014 1/1, U+2019 1/1 |
| USGS-Topographic-Map-Symbols.pdf | 4 | 2 | 2 | 0 | 0 | 0 | U+2019 2/2 |
| WHO-Model-List-Essential-Medicines-24th-2025.pdf | 74 | 2 | 2 | 0 | 0 | 0 | U+2013 2/2 |
| CDC-Make-Water-Safe-During-an-Emergency-2024.pdf | 1 | 1 | 1 | 0 | 0 | 0 | U+2019 1/1 |
| cpsc-5123-portable-generator-hazards.pdf | 1 | 1 | 1 | 0 | 0 | 0 | U+2019 1/1 |
| JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf | 13 | 1 | 1 | 0 | 0 | 0 | U+2014 1/1 |
| JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf | 9 | 1 | 1 | 0 | 0 | 0 | U+2019 1/1 |
| USFS-One-Moving-Part-2020-Part04_Anatomy.pdf | 2 | 1 | 1 | 1 | 0 | 0 | U+2014 1/1 |
| CDC-Use-Safe-Water-During-an-Emergency-2024.pdf | 1 | 0 | 0 | 0 | 0 | 0 | – |
| NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf | 3 | 0 | 0 | 0 | 0 | 0 | – |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | 8 | 0 | 0 | 0 | 0 | 0 | – |
| USCG-Emergency-Radio-Procedures-Placard.pdf | 1 | 0 | 0 | 0 | 0 | 0 | – |
