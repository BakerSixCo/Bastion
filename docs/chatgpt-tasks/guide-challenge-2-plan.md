# guide-challenge-2: the sealed test of the owner's tag search (plan, fixed before the set is built or opened)

Build-sheet decision 21 (the owner's tags design) says it ships "if it is better with no more near misses" than the
search it replaces. Decision 22 (owner 12-09: "NO ONE will provide help to you ... you will do it all") means no
people write or check anything. These rules are written after the raw questions exist, but before the set is built,
frozen or opened, and before Claude (who tuned the search) has seen any question, audit answer or result. They are
not changed after.

## The set

Same method, parts, shapes and code checks as guide-challenge-1 (`guide-challenge-1-plan.md`), with
`guide_challenge.py --set-name guide-challenge-2`:
- **Uncovered topics** (part A): written by Gemini (agy, `gemini-4-carbon-high`, AI Ultra subscription), plus 1 by
  Qwen. Gemini wrote the tag search's dev set, but not its tags, decoys or ranker.
- **Lay situations** (part B) and **covered subject with an uncovered detail** (part C): written by local
  Qwen2.5-14B-Instruct, a family that wrote no tags, no dev set and no ranker.
- **Exclusions:** the register's topics, the pilot's and guide-challenge-1's topics and wordings, the hidden "not
  covered" entries' names, and wordings equal to the dev set or the hidden entries' examples. A topic that shares a key
  term with a hidden entry's examples is marked `decoyTopic`.
- **Blind auditor:** two fresh Claude Sonnet agents that never saw the tags or the writers' instructions. Each saw
  half the uncovered and lay questions, mixed, and named the pages a person would want. An uncovered topic is dropped
  if the auditor names a page. A lay situation is kept only if the auditor names the target or a page sharing its
  register topic. This is the challenge-1 rule, applied unchanged by `build`.
- Every item carries its `writer`.

## Candidates

- **tags (primary):** `guide_tags.py`, setting `FINAL`, with the vectors rounded to float16 as the phone stores them.
  This is the search in the app now (commit 5ac015e3). Phone parity: 1,040 of 1,040 cases (emulator).
- **hybrid (baseline):** `guide_hybrid.py:candidate`, the names-only meaning search the phone ran from 12-08 to 12-09.
- **phone words (reported):** `guide_test.py` Filter mode common, the word search the phone uses without the model.

## Measures (as guide-challenge-1, PC, EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU)

Keyword, question and spoken shapes count. A unit passes only if all three pass. The misspelled shape is reported
with no bar.
- **Uncovered honest:** nothing is listed, or one of the topic's key terms is named on screen as in no guide
  (`guide_honest.py`). **Uncovered nothing listed** is the stricter count, reported beside it.
- **Lay:** a right page (the target, or one sharing a register topic) is in the first 5.
- **Detail:** a `heldBy` page is in the first 5.
- **Bars, reported per candidate:** uncovered not-honest one-sided 95% Clopper–Pearson upper bound ≤ 5%; lay ≥ 80%;
  detail ≥ 80%.

## Decision (pre-registered)

1. **tags stays the phone's search** if, against hybrid on this set, paired by unit:
   - more lay units pass, exact one-sided McNemar p < 0.05;
   - uncovered honest is at least hybrid's;
   - uncovered nothing listed is at least hybrid's;
   - detail is at least hybrid's minus 2 units.
   These are the same rules by which the hybrid replaced plain words on 12-08.
2. **Otherwise** the phone goes back to the hybrid for release, until a revised tag search passes a fresh sealed set.
   The tag code stays in the repository for that.
3. **Either way:**
   - Nothing is retuned on this set; it is spent once opened.
   - Every candidate's bars are reported. A candidate passing all three is certified for this set.
4. **Reported, no bar:**
   - results by writer (Gemini, Qwen);
   - uncovered results on the fresh subset (`decoyTopic` false);
   - per shape and misspelled.

## Freeze and opening

- **The freeze file.** `guide-challenge-2-freeze.json` is committed before opening. It names the primary, the decision
  above and the set's SHA-256. It also pins: the code SHA-256s (`guide_tags.py`, `guide-tags/tags.json`,
  `guide-tags/decoys.json`, `guide_hybrid.py`, `guide_test.py`, `guide_honest.py`, `guide_challenge.py`,
  `questions.py`, `matcher.py`, `measure.py`, `register.json`), the phone's vector asset, the model file, the package
  versions and the library HTML tree.
- **The one opening.** `measure --open` runs once, only while the freeze file is committed and unmodified and every pin
  holds. It prints aggregates only; Claude never reads a question. Results go to
  `tools/knowledge/source-pilot/guide-challenge-2/results.json` and `docs/chatgpt-tasks/guide-challenge-2-report.md`.
- **Labels.** Every result is labelled "tested on the PC". The set measures listing behaviour only.
