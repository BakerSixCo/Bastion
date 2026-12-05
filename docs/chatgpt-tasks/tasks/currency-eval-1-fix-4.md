---
id: currency-eval-1-fix-4
lane: D
status: fix
order: 1
branch: chatgpt/currency-eval-1
updated: 2026-12-05 13:42
---

# currency-eval-1-fix-4: a year-only baseline, a bigger holdout, a report that shows no holdout content (Claude's fourth review, 12-05)

The review passed items 1-4 and 6 of `currency-eval-1-fix-3`: user-voice questions, the BM25 baseline (older passage
wins 16/23 tuning, 5/7 holdout), the term check with no exemptions, whole-sentence quotes, the `normalize_quote` test,
and the 9 no-verdict cases explained. The .sha256 matches the committed blob. What is left:

1. **The report shows holdout content.** The "Cases without a verdict-row link" table names holdout sub-topics
   (concentrations, thresholds, which step is older or current). The holdout report may give only topic names,
   counts, baseline scores and the hash. That holdout is now read: retire it (record its hash) and draw a new one
   (item 3). Keep the tuning rows of that table; holdout cases get one line, "n cases without a verdict row, by topic".
2. **A year-only baseline.** "Prefer the newest edition year" picks the gold passage in 5/5 comparable holdout cases and
   21/22 tuning cases, so the eval cannot tell the library method from sorting by date. Add it to `currency_bm25.py`
   (or a sibling script) and report it next to BM25 on each split. Add cases where the newest-dated passage is **not**
   the current one, because the authority class decides first (`docs/library-method.md`: authority class first, then
   edition date). Target: at least a quarter of each split. If the kit has fewer such conflicts than that, list every
   one you found (tuning) and say how many exist; do not invent cases.
3. **A holdout big enough to mean something.** Seven cases in two topics, two with no older passage, cannot bound an
   error rate. Fix the size before drawing: at least 20 cases across at least 4 topics, or every eligible case if the
   kit has fewer (say how many). Every holdout case has an older passage to compare against. Commit the seed and the
   size in **their own commit before** the draw commit, so the order can be checked.
4. `eye-shield` (tuning): the setting says clinician and military but the question is a lay civilian's. Make them agree.

Tests: `test_currency_quotes.py`, `check_currency_quotes.py`, both baselines on both splits. Report the holdout by
topics, counts, baseline scores and hash only.
