# Tags fix trinity, 2026-12-09: consensus

The owner asked (12-09): "How do we fix it? Ask trinity flagship". "It" is the tag search, which failed
guide-challenge-2's near-miss rule. The brief is `brief.txt`.

Claude's answer (Fable 5.2) was sealed first, in commit 984cd612. Gemini (`gemini-4-carbon-high`, agy) and GPT
(`gpt-6.2-astra`, ultra reasoning, Codex) then answered blind and in parallel. All arithmetic below was checked by code:

- McNemar: 6/0 gives 0.0156, 5/0 gives 0.0312, 4/0 gives 0.0625, 7/1 gives 0.0352, 6/1 gives 0.0625, 5/1 gives 0.109.
- 54/120 = 45%.
- Zero failures need 59 units for a 5% bound; 0 in 300 bounds at 0.99%.

## 3/3: agreed

1. **Why the tags leaked.**
   - Each page's best cosine is now a maximum over about 25 more vectors, so it rises for any question, including
     uncovered ones.
   - The tag-word door drops the bar to 0.63 on words that uncovered topics share with covered pages (symptoms).
   - Ranking evidence was used as listing evidence.
2. **Why honesty fell.**
   - Tag words were added to the "Words not in any guide" vocabulary, which silenced the warning on exactly the topic
     words that let a wrong page in.
   - That vocabulary must be the official page names and text only, never tags.
3. **Why decoys failed.** 199 decoys tuned on 60 lines from one writer cannot cover fresh topics (open-set recognition).
4. **Why details were lost.** A detail word (a medicine, a piece of gear) pulls the question toward a decoy, which
   excludes the subject's page, or toward another page, which displaces it.
5. **The method.** Decide listing and order separately: selective prediction with a reject option (Chow; Geifman and
   El-Yaniv). Tags are document expansion (doc2query, Nogueira 2019): good for ordering, not proof that a page covers
   the topic.
6. **"revised" (the hybrid lists, the tags order) is partial.**
   - It is safe on uncovered by construction.
   - It leaves the lay cases where the hybrid lists nothing: 66 of the 120 dev lines of gain.
7. **Thresholds.**
   - Any future threshold is set by risk control (Learn then Test, Clopper-Pearson bounds), not by best accuracy.
   - Splits hold out whole writer families and topic families.
   - Scoring is done in units.
   - Many more hard negatives are needed, such as uncovered siblings of covered conditions.
8. **Check power before opening a sealed set.**

## 2/3

- **A second, conjunctive door for questions the hybrid leaves empty** (Claude, Gemini). This is where the rest of the
  lay gain is. GPT: freeze the hybrid gate this round, and reopen empty questions only in a later, separately tested
  rule.
  - Claude: no unknown word, plus the tag ranking and situation meaning agree on the top page, plus the owner's
    "5/5" as a coverage fraction of the question's IDF weight with at least 2 matches; at most 2 pages.
  - Gemini: tag cosine plus a peak-over-background specificity z-score (query-performance prediction, NQC), with the
    decoys removed.
- **Keep every page the hybrid lists; tags only fill spare slots** (Claude, GPT).
- **RRF k = 60, not 5** (Claude, Gemini).
- **Spend guide-challenge-3 on "revised"** (Claude: yes, sets cost only model time; GPT: yes, after a dev rehearsal).
  Gemini: no, it is underpowered (about 6 better and 1 worse gives p = 0.0625).

## Checked after the answers (tested on the PC, dev set, 12-09)

- **Keeping the hybrid's pages** (`revised("protect")`):
  - Dev covered: 218 of 342 lines, against 229 for "revised" (tags order) and 175 for the hybrid.
  - Uncovered: identical by construction.
- **Lines against the hybrid:**
  - "revised", tags order: 54 better, **0 worse**.
  - "revised", protected: 43 better, 0 worse.
- **So the displacement the trinity warned about did not occur on dev.** Protection costs 11 lines and buys nothing
  measured. guide-challenge-3 keeps its frozen primary, `revised("tags")`, unchanged. The protected order stays a PC
  option.
- **Power:**
  - "revised" passes with 5 better and 0 worse (p = 0.031); 4 and 0 fails (p = 0.0625).
  - The dev run shows no "worse" lines, so the guess is a pass near the 45% kept, if the lay part has as many hybrid
    misses as guide-challenge-2 (17 of 158).
  - That is marginal. It is stated before opening, not after.

## What happens

1. **guide-challenge-3 continues as planned** (3/3 that "revised" is safe; 2/3 to spend the set). Nothing changes
   before its freeze.
2. **Next, the second door** (2/3), for questions the hybrid leaves empty. It is built on the PC and tested on a fresh
   sealed set (guide-challenge-4) under a rule fixed before writing. The build:
   - Uncovered negatives from three model families: Gemini, Qwen, and one more local model. At least 500, weighted to
     siblings of covered conditions and to topics described without their name.
   - Leave-one-writer-out folds.
   - Thresholds by Learn then Test.
   - Unknown words from the official vocabulary only.
   - A power check in units before sealing.
