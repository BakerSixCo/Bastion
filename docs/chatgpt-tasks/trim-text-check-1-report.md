# Phone-faithful text check for the three kit trims

**All 591 retained pages match their mapped originals byte for byte in the normalized PdfBox text.** This includes printed page numbers, line breaks and 13 blank HHS records. No kept page changed. The output page indices move where the manifest removes earlier pages.

The approved maps omit 167 original pages. No omitted page appears as an identical page record in its derivative. All 136 omitted pages with at least eight tokens have one or more eight-token fragments absent from the derivative, including across page joins. The other 31 omitted pages have shorter text. The independent page-stream audit confirms the omission of those pages too.

## Map and text result

All page ranges are inclusive physical PDF page numbers, starting at 1. Each mapping reads from derivative to original. Printed labels are retained as source content.

| Artifact | Original / kept / omitted pages | Derivative → original | Omitted original pages | Changed kept pages |
| --- | ---: | --- | --- | --- |
| CISA AUXFOG v1.1 | 156 / 57 / 99 | 1–4 → 13–16, 5–7 → 23–25, 8–25 → 45–62, 26–34 → 93–101, 35–38 → 103–106, 39–40 → 107–108, 41–44 → 109–112, 45–53 → 129–137, 54–57 → 145–148 | 1–12, 17–22, 26–44, 63–92, 102, 113–128, 138–144, 149–156 | 0 |
| CISA NIFOG v2.02 | 192 / 128 / 64 | 1–120 → 8–127, 121–125 → 146–150, 126–128 → 188–190 | 1–7, 128–145, 151–187, 191–192 | 0 |
| HHS Ship’s Medicine Chest 2003 | 410 / 406 / 4 | 1–263 → 1–263, 264–406 → 268–410 | 264–267 (printed App. C-8–C-11) | 0 |

## Removed text and HHS retained duplicate

| Artifact | Omitted pages with an absent eight-token fragment / omitted | Eight-token fragments absent / checked |
| --- | ---: | ---: |
| CISA AUXFOG | 74 / 99 | 8,554 / 8,578 |
| CISA NIFOG | 58 / 64 | 8,403 / 8,436 |
| HHS Ship’s Medicine Chest | 4 / 4 | 529 / 645 |

The fragment count sums distinct normalized windows within each omitted physical page. Headings, footers and training phrases can recur in the kept text. For example, AUXFOG original p102 emits only “NOTES:”. That p102 page record and stream are absent. The same heading occurs within nine kept pages. All other omitted nonempty pages' full normalized text is absent as a substring of any individual kept page.

HHS original p265's phrase “15 chest compressions” is absent from the trimmed extraction. Both files still emit the two obsolete passages at physical p246 (printed App. B-6), in the same cache lines. The one-person ratio is at L16–17 and the two-person ratio is spliced across L32–33. That page falls in the approved retained range. The separate surgical-trim report describes the option for excluding it.

## Artifact identity

| File | SHA-256 |
| --- | --- |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 9dd33816afd6e3e388532186f876f43c80258eafb77fed75e596807116dc687f |
| CISA-AUXFOG-v1.1-kit-trim.pdf | c25c1cf9cf7ab03f1a5dcf811ae4ddb52fa754770c8b95b30ec6ea129e5d4ec0 |
| CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf | 45c2f5d94861b3ed1b80f7ce5962a160fdd56092211586bdee711b68ca3d3142 |
| CISA-NIFOG-v2.02-kit-trim.pdf | 16ca74c3e4b66e8dbd7841b7107ba892d62ee499c34894b47e7209fb83bcdc32 |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | c3395c1c01b93705d7b06c965c64b9d7c33fa99fd6161f0025a561bd115289cf |
| HHS-Ships-Medicine-Chest-2003-kit-trim.pdf | 6eebcfb04c55c88e483dbe56bdfd96e392fa7084cbfa6bf47a7420f86db59b7f |

All three provenance sidecars agree with the 14 ranges in the local kit manifest and the pinned original digests. Scratch copies matched the original and shipped files exactly.

## Verification

- **Host compile tested.** Compiled the existing runner with plain javac capped at 1 GiB, Android SDK 35 and cached PdfBox-Android 2.0.27.0.
- **Host run tested.** One capped Java extraction over the six scratch PDFs, positional sorting and normalized form-feed page framing. Every text-layer gate passed. The three re-extracted originals matched the shared baseline cache byte for byte. Origin snapshot 11797b4 replaces U+FFFD with a space during app normalization. All six extracts contained zero U+FFFD, so that additional step produces identical page text.
- **Text correctness tested.** Expanding the manifest runs and pairing every derivative form-feed record with the corresponding original gave zero differences among 591 retained pairs. Compared token windows using NFKC, case folding and Unicode word tokenization. Checked the derivative as one token sequence to include new joins. Checked all page records for entire omitted-page duplicates.
- **Independent corroboration tested.** Local pypdf 7.2.0 found identical decoded streams, page boxes and rotations for each kept pair. No removed stream duplicated a kept stream. Xpdf 4.06 also found zero differences in both reading and layout text across all 591 kept pairs.
- **Android app compile and runtime untested.** Device indexing and checked answers were outside this run. Verified the existing artifacts in place and copied input only into scratch.

## Reproduce

Make a scratch kit with a docs folder containing copies of the three named originals and the three existing trims from tools/kit/out. Run the existing PDF helper against that directory, with a separate scratch output and the local Android 35 platform JAR.

```powershell
python -B tools/pdftext/extract.py --kit $scratch --output (Join-Path $scratch cache) --android-jar $sdk
```

Read each UTF-8 output as form-feed-delimited records, preserving interior empty records. Flatten the inclusive trim ranges in sources.json to original physical indices. Compare each derivative record to its mapped original record. For the omitted-page check, tokenize with Python's Unicode word pattern after NFKC and case folding, slide an eight-token window over each omitted record, and count absent windows against the flattened derivative tokens.
