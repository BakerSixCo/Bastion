# Library section record v0

The library pack emits UTF-8 JSONL in document reading order. Each line is one passage.

| Field | Value |
| --- | --- |
| `doc` | Exact phone-plan path including `docs/` or `docs/reference/` and the PDF filename. |
| `sha256` | SHA-256 of the complete source PDF, as 64 lowercase hex digits. |
| `path` | Publisher headings in order from broadest to nearest. An empty array means unknown or unheaded. |
| `kind` | `prose`, `table`, `list`, or `warning`. An entire table or warning stays in one record, including across file pages where possible. |
| `text` | Visible passage text. A table uses one row per line and tab-separated cells. |
| `pages` | Sorted, unique, 1-based pages in the complete PDF. |
| `printed` | Printed labels as strings, parallel to `pages`. Use JSON `null` when the label is absent or unknown. |
| `boxes` | Arrays `[page, l, t, r, b]` in native PDF points with origin bottom left. Each box uses `l < r` and `b < t`. The page viewer uses the source PDF's own transform for crop and rotation. |
| `ocr` | Boolean. True if the text came from OCR during extraction. It is false for a PDF text-layer extraction, including when the publisher's PDF already contains OCR text. |

The page viewer resolves the phone path and verifies the digest before using the boxes. On an unverified file it cannot use the recorded coordinates. A passage can have several boxes on one page. Heading paths come from extraction or publisher structure and may be absent.

For scored tables add `cells`, a rectangular array of exact strings in row order. Store a merged cell at its top-left slot and use empty strings for covered slots. `caption` is optional and separate from the matrix. Use the section text for lead-ins and captions when the format supports them. Keep page dimensions in the original PDF.

The parse scorer accepts an optional coverage JSON object with a `pages` array of `{doc, sha256, page}` records. Coverage can include pages with no emitted passages. A missing sampled page fails the complete-sample gate. Sample annotations use short anchors for passage alignment and full text for boxed cautions and designated exact prose spans. Unicode NFC and whitespace normalization apply to exact matching. Report box geometry validity and printed labels separately from the acceptance gates.

## Heading path convention

Keep the printed numbering as part of each heading. A separate chapter number and its printed title form one heading. Preserve the order, depth, words and punctuation. Prefer the visible text when a bookmark and the original page give different forms of the same heading. Layout heading candidates supply text and position. Their reported depth is unused.

The heading scorer normalizes case, compatibility glyphs, dash variants and layout whitespace immediately inside brackets or before closing punctuation. It still checks the number, wording, order and depth of each heading. This convention applies only to heading paths. The exact table, warning and prose comparisons continue to use NFC and whitespace normalization.
