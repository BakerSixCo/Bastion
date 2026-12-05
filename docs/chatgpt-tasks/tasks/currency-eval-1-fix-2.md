---
id: currency-eval-1-fix-2
lane: D
status: fix
order: 1
branch: chatgpt/currency-eval-1
updated: 2026-12-05 07:54
---

# currency-eval-1-fix-2: two blocking problems left (Claude's second review, 12-05)

The independent review passed most of `currency-eval-1-fix`. The heat-exhaustion anchor is p189, the checker is
strict, and the tie case type exists. The split script reproduces byte for byte, all 19 verdict-linked cases agree
with Claude's currency review, and 63 of 65 quotes match exactly on a second reader. Two problems block it, on your
`chatgpt/currency-eval-1` branch:

1. **Questions still point at their sources.** `frostbite-bath-clinical` says "in an Alaska clinic" (Alaska is the
   gold document's issuer), and the three holdout ties (`bleach-clear`, `bleach-cloudy`, `boil-altitude`) say
   "public-health instructions" and assume the disagreement. Ask as a user would ("How long do I boil water at 6,000
   feet?"). Add a banned-term check to `check_currency_quotes.py`: issuer names, words of gold titles, and
   "instructions", "guidance", "sources", "agree". It must fail on today's four cases.
2. **The holdout cannot test medical currency.** The split joins cases that share any document, which leaves two
   groups (water 4, everything else 26), so the seed does nothing. Group by topic, by shared current/older document
   pair and by shared document page instead (the review got 8 groups: water 4, cold 6, lost-fire 3, snakebite 3, eye 1,
   cold food 1, heat 1, and bleeding/chest/choking/CPR/bites 11). Draw a seeded holdout of about 7-8 that includes
   medical superseded points. Change the checker's "no document in both splits" rule to match, retire the current
   holdout (it was read in review; record that), and freeze the new one with its hash.

Also fix these while you are in there:
- **Ties may list older sources.** Allow `must_not_rank_above` on tie cases, so `boil-altitude` keeps TB MED 577
  p39 below both current sources, each with its banner.
- **Several acceptable sources.** When another current source that agrees is ranked first (TB MED 508 p50 for
  `frostbite-bath-clinical`, a civilian CPR source for `cpr-lay`), the case must not fail. List the acceptable
  current sources per case and score "any of them first".
- **Cite the inventory from the merged file.** Cite the `inventory` rows inside
  `docs/kb-research/library/currency-review/currency-review-1.json`, not `currency-review-1-ledger.json`, which is
  not on the integration branch.
- **Quote the whole sentence.** TB MED 507 p51 is quoted mid-sentence.
- **Two quotes match only one PDF reader.** HHS p44 has U+0083 bullet characters, and TB MED 508 p69 merges the
  "Moderate" header into a cell. Pick quotes that match under both pdftotext and pypdfium2, or normalise control
  characters in the checker, with a test.
- **Dropped cases.** Say in the report why `epi-repeat-field`, `splint-straighten`, `ki-thyroid` and
  `ors-addition` were dropped.

Report `docs/chatgpt-tasks/currency-eval-1-fix-2-report.md`: split groups, the new holdout's topics (not its
questions), checker results, and the banned-term check failing on the old questions.
