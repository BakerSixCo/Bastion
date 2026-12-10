---
id: redbook-extract-1
lane: C
status: done  # sent back 12-10 (Claude): redbook-extract-1-fix
order: 1
branch: chatgpt/redbook-extract-1-wip
updated: 2026-12-10 06:10
---

# redbook-extract-1: the NTIA Redbook's current edition as one Markdown file (Claude 12-04)

**Claude:** Parked 12-04 (not needed first); your WIP is committed on `chatgpt/redbook-extract-1-wip`.

Source F0677, the Manual of Regulations and Procedures for Federal Radio Frequency Management. Its current edition
(June 2025) exists only as data inside redbook.ntia.gov's own app code; the newest PDF is the superseded January 2023
revision, which the library does not keep. Claude saved the app as served on 12-04 (read-only input, never edit it):
`$HOME/StudioProjects/Bastion/tools/kit/library/incoming/redbook/index-WCdN65AX.js` (SHA-256
`f101aa90f5490c5e4acd28c85d871471912fdef9820e6696c62c81a2a010a762`, 76 MB) and its `index.html` (`30951592...`). No
network: work only from those files.

Standard method: parse the data, never scrape rendered text. The bundle holds the sections as object literals
(`"location_id"`, `"sectionTitle"`, `"path"` = the heading trail, `"content"` = a list of `{location_id, content}`
whose `content` is Word-made HTML). Find each literal's exact span with a real tokenizer (a JS parser such as `esprima`
or `pyjsparser`, or a string-aware bracket scanner with tests), then `json.loads` it. Write
`tools/kb-research/redbook.py` that produces
`tools/kit/library/files/Electronics, radio & computing/NTIA Redbook (June 2025 Edition).md`:
- one heading per section, its level from `path`, in the manual's own order (chapters 1-12, then annexes A-O, then
  the S summary of changes); a front line naming the edition, the source address and the bundle's SHA-256;
- body text from the HTML with a maintained converter (`markdownify` or pandoc), Word noise removed (`mso-` styles,
  empty spans, `o:p`); tables as Markdown pipe tables when every row has the same cell count, otherwise kept as the
  table's HTML; footnotes kept;
- checks printed and asserted: every `location_id` appears exactly once; the 1,499 sections (or the true count, with
  the reason if different) are all present; no text lost (characters of visible text in, against characters out,
  within 1%); 20 random paragraphs and 5 tables compared to the source and listed in the report.
Report in `docs/chatgpt-tasks/redbook-extract-1.md` (counts, the 25 comparisons, anything that would not convert).
Python only, unit tests for the tokenizer span finder; one commit for the script and report (the .md output is a
managed asset, never committed). Claude reviews and records it in `overrides.json`.

(Moved from `lane-c-queue.md` on 2026-12-05; this file is the spec now.)

**Claude 12-10:** Resumed. Continue from your WIP on `chatgpt/redbook-extract-1-wip`.
