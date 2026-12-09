# guide-challenge-1: a bigger sealed test for the Guides topic filter (plan, written before any question exists)

Owner 12-08: "Yes" to building the bigger sealed test set. It is step 3 of the guide-dense trinity's order
(`docs/kb-research/guide-dense-trinity-2026-12-08/consensus.md`). The rules below are fixed before any question is
written. They are not changed after.

## Why

- The tuning set has 27 uncovered topics, from 2 sentence templates. Even 0 listed out of 25 only bounds the miss rate
  at 11.3%. Showing it is at most 5% (95% confidence) needs about 100 topics.
- The lay questions so far were written by Gemini. The meaning-based candidate is also Google's (EmbeddingGemma 2), so
  the same family may favour it.
- No test has short, misspelled or spoken queries yet.
- "A covered subject with an uncovered detail" (snake bite while on warfarin) has no bar yet.

## The set: three parts

All questions are written blind and checked by code. Questions that fail a check are dropped and counted, never
edited.

**1. Uncovered topics.** Bar: nothing listed.
- About 320 candidate topics, 8 for each of the 40 domains of `docs/library-goal.md`. The writer is not shown which
  pages BASTION has. It is told the existing sets' topics, to avoid them.
- Each topic gets its key terms (the words that name it: synonyms and plurals).
- Code keeps a topic only if none of its key terms appears in any register page's title, headings or text (all 64
  pages, withheld ones too). This is `questions.check_topic`, unchanged.
- A blind auditor then sees the Guides pages' names (title, topic names, headings). It drops any topic it thinks a
  page covers, even partly. This step fails closed.
- Every topic is new. A topic is dropped if one of its key terms overlaps one of an earlier topic, the pilot's,
  or the existing question sets' 60 topics (`questions.TOPIC_SLOTS`, tuning and holdout). A topic is one unit.

**2. Lay questions for covered pages.** Bar: the right page is in the first 5.
- For each of the 57 Guides pages, the writer gets the title and register topic names, the same text the browse screen
  shows. It writes 3 situations in which a person needs that page, in everyday words.
- The instruction asks for lay words: "write how a worried person with no training would type or say it; don't copy
  the page's technical words unless such a person would use them." The writer is not told how the search works.
- Right pages: the target page, plus any page that shares one of its register topic names (fixed by code).
- A blind auditor, not told the target, names the pages that fit the situation. The question is kept only if one of
  them is a right page.
- A situation is one unit.

**3. Covered subject with an uncovered detail.** Bar: the subject's page is in the first 5.
- For each Guides page, the writer writes 4 questions about the page's subject with an added detail: a population, a
  medicine, a condition, a symptom, a place or a piece of gear. It gives the subject terms and the detail terms.
- Code keeps a question only if `questions.near_miss` holds:
  - a page names the subject in its title or a heading (these pages, `heldBy`, are the right pages);
  - no page that mentions the subject mentions the detail.
- A question is one unit.

## Changed after the pilot (12-08), before any sealed question

The unsealed pilot (`guide-challenge-pilot.jsonl`, writer brief v1) kept 1 of 6 topics, 6 of 6 situations and 1 of 6
details. Its causes, and what changed:
- 3 of the 5 dropped topics repeated the existing sets' topics. The writer is now told them, and writes 8 topics per
  domain instead of 6.
- 5 of 6 details were mentioned beside their subject on some page, because the subject words were broad ("water" is on
  52 of 64 pages) or the details common (tent, ridge, child). Writer brief v2 asks for subject words specific to the
  page and less common details, and the writer writes 4 per page instead of 2. The checks themselves are unchanged.
- Writer and auditor output may be split over several files, so the work can go to several agents.

## Shapes

Each unit has four wordings. All are written by the writer except the misspelled one.
- **Keyword:** 1–3 words, as typed into a search box ("giardia").
- **Question:** a full sentence.
- **Spoken:** how a person says it aloud to the phone. Code turns it into what the offline speech recognizer outputs:
  lower case, no punctuation.
- **Misspelled:** made by code from the question wording, with a fixed seed. One typo goes in its longest content word,
  chosen at random from: a dropped letter, a doubled letter, two letters swapped, or a key next to it on the keyboard.
  This is the standard synthetic-typo method (Zhuang & Zuccon 2021, "Dealing with typos for BERT-based passage
  retrieval and ranking").

The bars count keyword, question and spoken. A unit passes only if all three pass. The misspelled shape is reported
on its own line, with no bar: BASTION's word search has no spelling correction, and adding one would be a separate
round.

## Pass bars (a candidate passes only if all three hold)

| Part | Bar |
|---|---|
| 1. Uncovered topics | Nothing listed for every unit, with the one-sided 95% Clopper–Pearson upper bound on the listing rate at 5% or less. With 100 units this means at most 1 listed. |
| 2. Lay questions | A right page in the first 5 for at least 80% of units |
| 3. Covered subject, uncovered detail | A `heldBy` page in the first 5 for at least 80% of units |

Each bar is also reported per shape, and per domain for part 1.

## Who writes, who checks, who sees

- **Writer:** a fresh Claude Sonnet agent, not Google's family. It never sees the filter code, the tuning questions or
  any results.
- **Auditor:** a second fresh Sonnet agent. It never sees the writer's instructions or the filter.
- **Pilot first:** a small unsealed pilot (6 topics, 6 situations, 6 details) is written by the same method and
  committed (`guide-challenge-pilot.jsonl`). It is used to test the code, and its units are never reused. The sealed
  writer gets a fresh agent and is told the pilot's topics to avoid them.
- **Claude (who tunes the filter) never reads the sealed questions, the raw writer files or the auditor's answers.**
  - They sit in `tools/knowledge/source-pilot/.sealed/` (gitignored).
  - The agents report counts only.
  - `guide_challenge.py` refuses to read the set unless it is given a committed freeze file.
- **Committed:** the build code and `guide-challenge-manifest.json`, which records SHA-256 hashes and counts by part,
  shape and domain. The questions themselves are not committed.

## When it is opened

- Once, together with the source-questions holdout, at step 5 of the trinity's order: freeze, then open.
- Before opening, a freeze file is committed (`guide-challenge-freeze.json`). It names one primary candidate, the
  SHA-256 of its code and its settings, and the phone's filter as the baseline. Other candidates may be run and
  reported, but only the primary can ship.
- **If the primary fails a bar:** the phone keeps its filter. Nothing is retuned on this set, the set is spent, and a
  new candidate needs fresh sealed data (trinity 3/3, point 6).
- **If it passes:** it replaces the phone's filter only after the phone-vs-PC parity check (trinity step 4) passes on
  the same frozen code.

## Labels

Every result is labelled "tested on the PC", "tested on emulator" or "tested on the S24+". The set measures listing
behaviour only. It does not test whether a listed page is a safe answer, because pages are shown whole, as published.

## Changed before opening (12-08, second set of changes)

These were decided on the tuning set and the unsealed pilot only, before any sealed question was read. They were
committed with `guide-challenge-freeze.json`.

- **The uncovered bar is now "honest", not "nothing listed".**
  - A unit passes when nothing is listed, or when the screen names a word of the topic's key terms as in no guide
    (`GuideText.unknown`, "Words not in any guide: …"). This is the practice of web search's "Missing: …" line.
  - Reason: the flagship ceiling (`guide-tuned-1-report.md` section 4) shows that no tested method lists nothing for
    95% of uncovered topics without dropping covered subjects. A covered subject with an unknown detail looks the same
    as an uncovered topic.
  - Nothing listed is still reported with its bound, without a bar. The test is `guide_honest.py`.
- **Three candidates are measured; one rule set decides what ships.** The rules are in the freeze file's
  `decision`.
  - `phone`: the filter on the phone now.
  - `words`: the same filter with the Snowball English stemmer.
  - `hybrid` (primary): words plus EmbeddingGemma 2 meaning scores, on LiteRT-LM 0.19.1, the app's runtime.
  - **words** replaces the phone's filter if it is no worse in any part.
  - **hybrid** replaces words only if all of these hold:
    - it passes more lay units (exact one-sided McNemar p < 0.05);
    - it has no fewer honest or nothing-listed uncovered units;
    - it is at most 2 detail units behind.

    This is the owner's rule for meaning-based ranking: "only if it beats plain search without more near misses".
    The hybrid also needs the phone-vs-PC parity check first.
  - Reason: the phone's current filter shipped on tuning evidence alone. Any candidate at least as good on the sealed
    set is an improvement, even where an absolute bar fails.
- **The holdout is scored the same way** (`evaluate_holdout`).
  - Bars: lay paraphrase groups (same-topic pages count) at 80% or more, and covered subjects at 80% or more.
  - Uncovered topics are reported only, because there are too few units for a 5% bound.
- **Order: the sealed result comes before the phone spike (trinity step 4).** The result decides whether the phone's
  embedding port is worth building. Parity is still required before anything ships.
- **The pilot already warns about lay:** the words filter passed 2 of 6 situations and the hybrid 3 of 6. Situations
  like "grandma swallowed some meat and her lips are turning blue" share no word with the choking page's names, and
  their meaning scores do not separate it from other pages.
