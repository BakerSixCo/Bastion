---
id: currency-eval-1-fix-3
lane: D
status: fix
order: 1
branch: chatgpt/currency-eval-1
updated: 2026-12-05 09:47
---

# currency-eval-1-fix-3: user-voice questions, cases a keyword search fails, a sealed holdout (Claude's third review, 12-05)

The review passed `currency-eval-1-fix-2`. The banned-term check fails all four old questions. The split
reproduces byte for byte (8 groups). All 54 quotes are on their pages under three readers, and all 21 verdict-linked
cases agree with the currency review. What is left:

1. **Ask as a user would.** `hypothermia-intake` restates TB MED 508 p115's sentence ("They're hypothermic but
   awake. Can I give them something warm to eat or drink?" is the user's form); `hypothermia-severity` ("Is that
   severe hypothermia?"; its gold quote must include the row label "Moderate"); `eye-shield` ("cover", not "rigid
   shield"). Tuning: `fire-site`, `signal-fire`, `lost-hiker` restate NPS p11 ("park", "high fire risk",
   "wildland fire season"); `rabies-pet` says "soldier". Askers are lay civilians unless the case is about a
   clinician.
2. **Cases a keyword search fails.** A plain BM25 ranking over the cited pages already puts the gold page first in
   6/7 holdout and 14/23 tuning cases, so the eval cannot tell currency from word matching. Commit the BM25 baseline
   as a script, and make at least half of the cases in each split ones where the older passage matches the question's
   wording better (the standard way to make a test discriminate: a baseline must fail it). Report the baseline's score
   on each split.
3. **The term check**: no exemptions for gold-title words (guideline, management, clinical, manual); match word forms
   ("instruction", "advice", "recommend", "differ"); add "national park"; a test for each.
4. **Whole sentences**: TB MED 508 p50 ("...until area"), TB MED 577 p39, TC 4-02.3 p34; the HHS p44 quote must include
   the criteria that were superseded. Commit a test for `normalize_quote`.
5. **Sealed holdout.** The current holdout was read in review: retire it and record its hash. Choose the seed before
   drawing and write why in the report; draw once. The report and reviews never show holdout questions or their
   gold sources: report only topics, counts, the baseline score and the hash. From now on Claude's reviews check the
   holdout by code only (term check, near-duplicate check, quote checks, topic list).
6. Say why each of the 9 cases has no review verdict (water x4, CPR x2, shock drink, snake fang, eye shield).
