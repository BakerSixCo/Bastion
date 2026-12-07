---
id: lib-headings-4-fix
lane: C
status: parked  # Claude is doing this on claude/lib-headings-5 (owner 12-07: "as quickly and as accurately as possible")
branch: chatgpt/lib-headings-4
updated: 2026-12-07 09:00
---

# lib-headings-4-fix: two small fixes, then score on the real section records (Claude's review, 12-05)

Parked until Lane C returns (Monday 12-07 at the earliest). The independent review reproduced every number:
`lib-headings-3-fix` gives tuning exact 23/156, and `lib-headings-4` gives 51/156, with no per-document rules and no
holdout read. Both need small fixes before they merge; do them on `chatgpt/lib-headings-4`, rebased on
`origin/claude/hello-e9r4rq`.

1. **Leaf numbers count** (`heading_audit.py` ~131, `heading_diagnosis.py` ~36-39): when both leaves carry a
   number, compare them with the number in both the 2b and 2c tests; "4-1. Purpose" vs "4-2. Purpose" is 2d. Fix the
   test at `test_heading_audit.py` ~32-33.
2. **Cover title: exact match only** (`headings.py` ~236-240). The suffix match gains nothing on tuning and drops
   real headings ("How to use this Participant Workbook", FM "LAND NAVIGATION", "Complete Guide to Home Canning"). Add a
   test that each survives. Also test the multi-root outline title exemption (~368-371).
3. **The colon rule only for proposed headings** (~304): a run-in label from Docling or bold print, never the outline's
   own entries.
4. **Outline check only at the depths the outline covers**: USCG's outline is shallower than its printed headings,
   so 10 real subheadings were rejected (2b became 2d).
5. **Title on scanned covers**: USDA scans print "Historic, archived document" on page 1, so `ABCS OF MENDING` is
   still a root on 11 passages; Home Canning keeps "Complete Guide to" on 4. Find the title from the outline or the
   first page after the archive cover.
6. **One path convention**: paths start below the document title, in every document. Correct Finding Your Way's
   tuning gold to that convention and fix its malformed p.1 anchors (9 unaligned), recording each change and why.
7. **The gate needs real section records.** 95% is 149/156; the 38 unaligned passages (27 + 11 tables) alone exceed
   the 7 allowed misses, and the PDFium harness makes no table records. Score on the Docling section records,
   tables included, for the documents already converted; say which tuning documents are not converted yet.
Tuning only, by class, before and after; tests for every rule; do not score the holdout.
