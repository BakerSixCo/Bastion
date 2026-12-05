---
id: lib-overlap-4
lane: B
status: ready
order: 1
branch: chatgpt/lib-overlap-4
updated: 2026-12-05 07:40
---

# lib-overlap-4: printed dates that are not edition dates (Claude review of `lib-overlap-3`, 12-05)

`lib-overlap-3` is blessed (merged `8ce8e2a4`). The independent review found these; fix them on a new branch from
`origin/claude/hello-e9r4rq` (standard: a document's edition date is its issue or revision date, not a review,
operation or reprint date, and an uncertain date fails closed).

1. **Dates read from the wrong printed line.** Check each on its page and fix the rule, not the entry:
   Wood-Frame House (1989 became 1955), the Defra goat code (2023 became 1989, read from "came into operation"),
   Container Tree Nursery vols 1-7 (one volume's 2010 applied to the whole set: each volume keeps its own date), Wild
   Side of the Menu ("Reviewed Aug. 2022" read as the edition). Then list every other flagged entry whose new date is
   more than 10 years from its registered year, with the printed line, and say for each whether it is right.
2. **Review window fails closed.** `is_review_due` uses the latest possible day, so "2021" counts as current until
   2026-12-31. Use the earliest possible day (a year is Jan 1, a month its first day) and add a test for year, month
   and full dates at the boundary. Report which nominations change.
3. `printed_interval` (`tools/library/overlap.py` ~line 239): `(entry.get("editionPrinted") or {})`, with a test for a
   null value.
4. The report splits the 189 undated medical entries: no edition at all, ordinal-only printed edition, flagged with an
   ordinal only.

Tests under `python -I`; per-area counts before and after; report `docs/chatgpt-tasks/lib-overlap-4-report.md`.
