# lib-headings-1

The 30/30 split was frozen before tuning in `5670223b`, with seed `202612041304`. It uses the 60-page gold from `c04240c`. The tuning partition has 13 PDFs and the holdout has nine. All eight families appear in both, with no PDF in both. The Home Canning PDF had left the current phone plan. The tuning run used the original local PDF under its original identity and verified its SHA-256.

`tools/library/headings.py` combines publisher bookmarks, numbered headings, and text-layer font and position evidence. Docling can supply a heading's text and position. The extractor builds the hierarchy independently of Docling's reported depth. The display and scoring convention keeps numbering and path depth. The scorer now normalizes typographic variants in headings, including case and dash glyphs. Both paired results below use that same convention.

| Partition | Pages | PDFium baseline paths | Enhanced paths |
| --- | ---: | ---: | ---: |
| Tuning | 30 | 14/156 | 20/156 |
| Holdout | 30 | 2/194 | 4/194 |

The holdout result is **2.1%**, below the 95% gate. This is an end-to-end score for PDFium sections with the new paths. Missing or split passages still count as misses. Outline ancestors, typographic level inference and reading position in multi-column pages remain unresolved in several tuning examples. I ran the holdout after freezing the rules and scorer and made no further tuning changes. The output is not an accepted production heading tree.

Tested with the two partitions, heading rank and sibling checks, and scorer checks for equivalent typography and distinct section numbers. The extractor changes only the section's heading path. No library-wide extraction or Android testing ran.
