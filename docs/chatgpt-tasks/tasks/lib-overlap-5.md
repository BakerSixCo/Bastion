---
id: lib-overlap-5
lane: B
status: done  # blessed 12-10 (Claude): merged 817f0aa6
order: 1
branch: chatgpt/lib-overlap-5
updated: 2026-12-10 06:10
---

# lib-overlap-5: register labels that misname their files, and undated peers dropped silently (review of `lib-overlap-4`, 12-05)

Parked until Lane B returns (Monday 12-07 at the earliest). `lib-overlap-4` is blessed (`2836a47a`); Claude removed
its Wood-Frame null record (the printed rule gives the file's real date, 1955-02). The review found these:

1. **Register labels that misname the file** (the phone would show them): Wood-Frame House Construction is labelled
   1989 but the file is the 1955 Agriculture Handbook No. 73; "Container Tree Nursery Manual volumes 1-7" is only part
   25, Volume Seven (volumes 1-6 are not on the phone); the Sandbagging entry is labelled 2004 but the PDF is the 2022
   Flood Fight Handbook; Rocks and Minerals' `editionPrinted` should record "Third Printing, Revised, April 2013" so
   the rule handles it without a content-dates record. Correct the register from the pages (quote each line).
2. **`choose_candidate` drops undated class-1 peers silently.** Wound care/clinician now names the narrow
   fungal-infection guideline while the undated VA/DoD 2026 guideline (`20261020` in its file name) is left out.
   Fail closed: an undated peer of the same class makes the choice unresolved (shown as such), never silently lost.
3. Three entries are flagged only because they print an edition number with no date (snakebite 2016, Pediatric
   Surgery 2016, bacteriology 2003): clear that flag when the printed text has no date, so the registered year counts.
4. Replace the narrowed content-dates test with one that checks every record: an ISO date (or null with a reason) and
   evidence with pages.
Per-area counts and nominations before and after; tests under `python -I`.

**Claude 12-10:** Ready. Start from current `origin/claude/hello-e9r4rq`.
