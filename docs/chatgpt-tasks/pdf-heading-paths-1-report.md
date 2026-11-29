# PDF heading paths

**Balanced precision was 70.7% on 50 hand-checked pages.** The strict setting reached 70.8% with lower recall. On the trim-substituted corpus, balanced would assign a new opening path to **61,699 of 62,834 chunks**, and a single path through the full body to **52,823**. Tables and covers can still supply misleading paths, so the measured precision does not support a general Kotlin implementation.

## Replay and sample

I instrumented the host-only PdfBox-Android 2.0.27.0 extractor at the same positional `writeString` callbacks used to emit the phone’s text. It retained raw page boundaries, UTF-16 offsets, glyph scale and weight, line baselines, and horizontal gaps. For every nonblank glyph I used effective text-matrix Y scale, with the PdfBox point-size field as a fallback. I quantized scale to quarter points and used the modal scale weighted by glyph text length. Bold includes the font descriptor’s weight of at least 600 or force-bold flag, and font names with bold, semibold, demi, heavy, or black. The stripper still uses positional sort, blank paragraph and page endings, and the production normalization and chunker defaults. See [the baseline extractor](../../tools/pdftext/KitPdfText.java), [the Python chunker port](../../tools/pdftext/md_chunker.py), and [the scope audit](section-scope-1-report.md).

The 50 physical pages were selected before scoring. Four reviewers compared Poppler renders with local text or layout extraction and recorded 67 body heading bands. A wrapped heading counts once and a heading introducing a distinct boxed prose section counts. Contents entries, repeated page and module navigation, captions, table cells and titles, and inline run-ins have no heading label. Twelve pages were read by the report author and 38 by separate reviewers. The purposive selection includes continuation pages, ordinary sections, tables, covers, and an image-only diagram. It limits claims about precision across the full kit.

| PDF | Physical pages | Gold bands | Strict matches/predictions | Balanced matches/predictions |
| --- | --- | ---: | ---: | ---: |
| JTS Airway ID39 | 2, 5, 6, 28 | 10 | 4/6 | 4/8 |
| JTS Burn ID57 | 4, 9, 18 | 4 | 4/10 | 4/10 |
| JTS Prolonged Casualty Care ID91 | 4, 27, 29, 52 | 2 | 2/3 | 2/3 |
| Army TCCC ATP 4-02.11 | 83, 150 | 2 | 1/1 | 2/2 |
| WHO/ICRC Basic Emergency Care | 9, 40, 101, 173, 178 | 13 | 6/6 | 8/8 |
| WHO Managing Complications in Pregnancy and Childbirth | 42, 178, 201, 207, 306, 436 | 7 | 6/6 | 7/7 |
| HHS Ship’s Medicine Chest | 12, 245 | 0 | 0/0 | 0/0 |
| FDA Potassium Iodide Guidance | 1, 2, 4 | 3 | 1/5 | 1/5 |
| Navy NEETS Module 19 | 4, 13, 15 | 2 | 2/2 | 2/2 |
| USDA Complete Guide to Home Canning | 6, 8, 16 | 3 | 1/1 | 1/1 |
| Peace Corps Practical Poultry Raising | 10, 16, 30 | 7 | 2/3 | 4/5 |
| CISA NIFOG v2.02 | 3, 15, 51 | 4 | 2/2 | 3/4 |
| FEMA Are You Ready? | 6, 14, 30 | 9 | 2/2 | 2/2 |
| GPO Constitution Annotated 2022 | 5, 89, 1500 | 0 | 0/0 | 0/0 |
| USFS One Moving Part introduction | 1, 2 | 1 | 1/1 | 1/1 |
| NCVEC diagrams | 1 | 0 | 0/0 | 0/0 |
| **Total** | **50 pages** | **67** | **34/48** | **41/58** |

## Typography rules tested

1. Estimate normal body scale from the dominant regular, prose-shaped line on the page, weighted by glyph units. Use the document’s mode when the page has fewer than 170 usable units. Consider only literal heading-like text with a consistent dominant scale, plausible isolation, and following content. Chapter and numbered section labels also supply structural evidence.
2. Reject a recurring line with the same text and approximate vertical position on three pages in the top or bottom 16%, explicit list markers, bare folios, locator rows and captions, and lines above the last dotted contents entry of a contents-like page. Suppress direct same-style caption continuations. Use numeric rows with broad horizontal gaps as a table-page signal. Treat broad gaps within one emitted line as evidence of merged columns.
3. Balanced accepts prominent size at least 1.16× and 1 point above the body. Its weight alternative requires at least 78% bold glyph units and 0.93× body size. Strict uses 1.24× and 1.5 points, or 87% bold and 0.96×. The surrounding same-column lines must also support a break or style change. Strict also requires upper-case or a structural marker for long candidates. Long, same-size body labels without enough separation fail both.
4. Join up to three visually aligned lines of the same scale and weight when the wrapped text remains title-shaped. Estimate levels from explicit chapter or numbered depth and the document’s descending half-point heading sizes. Build a path by ending a same-level or deeper path when an accepted title arrives at its source offset.

These rules were fixed from independent development pages before scoring the 50 annotated pages. On development pages, genuine Army small-cap headings used 9.5-point modal scale against 10-point prose. Another manual used 10-point bold for both genuine headings and captions. A large classification footer reached 14 points. These examples show why weight or relative size alone produces both kinds of error.

## Accuracy on the sample

I matched complete logical heading labels one to one on the same physical page. The comparison ignores punctuation, case and whitespace after Unicode NFKC. Partial or fused headings count as misses and errors. Sixteen sample pages had no gold headings.

| Setting | Correct | Spurious | Missed | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strict | 34 | 14 | 33 | 70.8% | 50.7% |
| Balanced | 41 | 17 | 26 | 70.7% | 61.2% |

Most balanced errors came from JTS table bands and FDA cover text. Airway p28 and Burn p18 together account for ten of the 17 false positives. The filters also let through the repeated introduction banner in the poultry manual and a table row on NIFOG p51. Strict had seven fewer true positives and three fewer false positives, with almost the same precision.

The balanced setting found both TCCC test headings and the severe pre-eclampsia heading in WHO obstetrics p201. It detected the broader IV cannulation section on WHO BEC p173 and missed the adult-specific heading nested underneath it. That is the kind of scope loss the preceding audit found. The 50-page result measures heading-label quality. Parent levels and scope inheritance require a separate check.

## Projection onto existing chunks

For each PDF I projected the accepted heading offsets through whole-document normalization, then reused the existing 700-target and 1,000-maximum UTF-16 chunker. The opening metric assigns the path active at the first nonblank unit. The entire-body metric also requires there to be no accepted heading starting inside that body. Mixed means at least one accepted transition falls inside the body. A gain is an existing chunk without native heading metadata. Rejected text layers have zero chunks. I report one corpus substituting the three approved trims for their originals and a separate original-only count.

| Corpus and setting | Existing chunks | Native heading already stored | Accepted headings | Gain at opening | Gain for entire body | Gain with an internal transition |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Trim substitution, strict | 62,834 | 611 | 13,227 | 61,691 | 53,978 | 7,802 |
| Trim substitution, balanced | 62,834 | 611 | 15,338 | 61,699 | 52,823 | 8,967 |
| Originals only, strict | 63,061 | 700 | 13,313 | 61,827 | 54,084 | 7,832 |
| Originals only, balanced | 63,061 | 700 | 15,455 | 61,835 | 52,929 | 8,997 |

The trim-substitution corpus has **118 PDFs, 15,918 pages and 116 passing text layers**. The original-only view covers **16,085 pages**. The frozen input set uses the local 118 originals and the three derivatives available at the start. Trim files staged during the run are outside this snapshot.

For the trim-substitution view, balanced would add an opening path to **98.2%** of existing chunks. **84.1%** meet the stricter entire-body definition. The balanced setting finds more boundaries, so more existing chunks straddle a transition and fewer meet the single-path rule.

A projected path can remain active too far when the detector misses a sibling. The entire-body metric checks accepted boundaries only. The results measure how many chunks the prototype would label, with heading accuracy measured independently on the hand-checked pages. In app code the heading also contributes to retrieval scoring, so a mistaken path could mislead ranking as well as the displayed scope. See [LibraryStore.kt](../../android/app/src/main/java/com/bastion/terminal/data/LibraryStore.kt) and [Retriever.kt](../../android/app/src/main/java/com/bastion/terminal/ai/Retriever.kt).

## Verification

| Check | Result |
| --- | --- |
| Host Java compilation | Tested. The pinned cached Android PdfBox AAR and Android 35 SDK JAR compiled with one `javac -J-Xmx1g` invocation at a time. |
| Host Java run and text parity | Tested. One `java -Xmx1g` at a time. The initial probe retained font references and hit its heap cap. Clearing that cache at page end let the remaining probes finish. All 118 original page caches were byte-identical, and all 591 retained derivative pages matched their original page maps. |
| Classifier correctness | Tested against the 50 visual annotations. Both settings also passed three scratch controls for wrap merging, recurring margin text, and caption continuation. |
| Chunk coverage | Tested. The Python mapper passed four controls for supplementary UTF-16, whole-stream normalization, page/heading transitions, and preservation of native paths. A separate fixture checked trim substitution and a failing importer gate. |
| Android compile, run, and retrieval accuracy | Untested. The probe and coverage scripts ran on the host in scratch. The only branch change is this report. |
