---
id: lib-overlap-3
lane: B
status: ready
order: 1
branch: chatgpt/lib-overlap-3
updated: 2026-12-04 23:20
---

# lib-overlap-3: dates the overlap rules miss (Claude review 12-04 23:20)

1. `edition_interval` parses only `YYYY` and `YYYY-MM-DD`; 90 register entries use `YYYY-MM` (6 medical) and are read
   as undated. Parse `YYYY-MM`; re-run the medical table: the caregiving/lay row becomes a single candidate
   (`VA-Caregiver-Safe-Transfer-Tip-Sheet-2024.pdf`, `2024-01`, class 1). Test it.
2. An `edition-printed-differs` flag now means "no date" (75 entries). Take the date from `editionPrinted` instead
   where the register has it (e.g. *Inhalation Injury* registered 2026, printed 2016; ICRC *War Surgery* registered
   2022, printed 2010), and state the rule in the report.
3. Report: of 351 medical documents, how many are "no eligible" for a missing or unparseable date vs genuinely more
   than 5 years old (the review counted 203 undated, 66 old).
4. Make the tests import under `python -I` (insert the script's folder into `sys.path` in the test), and move
   `CONTENT_DATES` from code to a small data file keyed by SHA-256.
One commit, then `idle_wait.py`.

(Moved from `lane-b-queue.md` on 2026-12-05; this file is the spec now.)
