---
id: html-tree-1
lane: C
status: parked  # Claude is building this on claude/html-tree-1 (owner 12-07: "as quickly and as accurately as possible")
order: 1
branch: claude/html-tree-1
updated: 2026-12-07 06:55
---

# html-tree-1: publisher HTML into section rows, checked by a second parser (owner 12-06: "Proceed")

Source cards are built from section rows (`tools/library/pack.py`'s format). The pilot's lay sources are mostly
publisher HTML pages (`lay-sources-1`), not PDFs, so they need their own path into the same rows. Standard method:
follow the publisher's own structure (h1 to h4, lists, tables, callouts), never a model's.

Branch from `origin/claude/hello-e9r4rq`. Python only. New files only: `tools/library/html_tree.py` and
`tools/library/test_html_tree.py`.

## Build

**Input:** an HTML snapshot plus its register entry (`tools/knowledge/source-pilot/register.json`).

**Main content only.** Use the page's `<main>` or the publisher's content container; record the selector per site.
Leave out navigation, footers, "related pages" and share buttons.

**Rows**, in `pack.py`'s fields:
- `kind`: `prose`, `list`, `table`, or `warning` (for callouts the page marks as a warning, caution or alert);
- `path`: the heading path;
- `text`: the text exactly as the page shows it;
- `cells` for tables;
- `pages`: `[1]`; `printed`: `[null]`; `boxes`: `[]`; `ocr`: `false`;
- `format`: `"html"`, plus the source URL and its SHA-256.

**Parse check.** Extract the same main content with a second, independent parser (for example, `html.parser` with a
different tree walk, or `lxml` if the first uses BeautifulSoup) and compare:
- the text and reading order;
- the list items;
- every table cell.

Any difference fails the page. Report it and never "fix" text by hand.

**Tests:**
- fixtures for headings, nested lists, a table, a warning callout, an image with alt text (skipped, with a note), and
  a "related pages" block (left out);
- one planted difference per class (a changed word, a shifted cell, a dropped list item), each caught by the parse
  check.

## Report

Write `docs/chatgpt-tasks/html-tree-1-report.md`. Run it on the `lay-sources-1` snapshots if they exist, and report
pages passed, pages failed with the reason, and 3 pages' rows quoted in full. If the snapshots do not exist yet, test
with fixtures only and say so.

One commit per unit; never push or merge; check in with `checkin.py`.
