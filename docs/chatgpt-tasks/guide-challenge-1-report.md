# guide-challenge-1 and the source-questions holdout: the one opening (report, 12-08)

Both sealed sets were opened once on 2026-12-08, under the committed freeze `guide-challenge-freeze.json` (commit
1aee9847), with the plan's changes made before opening (`guide-challenge-1-plan.md`, last section). **Tested on the
PC.** The model was EmbeddingGemma 2 on LiteRT-LM 0.19.1, CPU. Only aggregates were read; they are in
`guide-challenge-1/results.json`. Nothing is retuned on these sets, and both are now spent.

## guide-challenge-1 (188 uncovered topics, 166 lay situations, 83 covered subjects with an uncovered detail)

A unit passes only if its keyword, question and spoken shapes all pass.

| Candidate | Uncovered honest (bar: upper bound ≤ 5%) | Uncovered, nothing listed | Lay (bar 133/166) | Detail (bar 67/83) |
|---|---|---|---|---|
| phone (on the phone now) | 182/188, bound 6.2% (fail) | 34 | 70 (fail) | 80 (pass) |
| words (Snowball stemmer) | 182/188, bound 6.2% (fail) | 33 | 69 (fail) | 80 (pass) |
| **hybrid** (words + EmbeddingGemma 2) | 182/188, bound 6.2% (fail) | **105** | **80** (fail) | 78 (pass) |

The misspelled shape is reported only:
- uncovered honest: 125, 125, 155 of 188;
- lay: 84, 84, 103 of 166;
- detail: 73, 74, 74 of 83.

## Holdout (source questions; 199 lay paraphrase groups, 334 covered subjects, 25 uncovered topics)

| Candidate | Lay, same-topic page counts (bar 80%) | Lay, exact page | Covered subject listed (bar 80%) | Uncovered honest / nothing listed |
|---|---|---|---|---|
| phone | 187/199 (pass) | 157 | 291/334 (pass) | 25/25 / 0 |
| words | 191/199 (pass) | 159 | 291/334 (pass) | 25/25 / 0 |
| **hybrid** | **195/199** (pass) | **192** | **296/334** (pass) | 25/25 / 1 |

## Decision, by the pre-registered rules

1. **No candidate is certified.** All fail the challenge set's lay bar and its uncovered bound.
2. **words does not replace the phone's filter.** It is one lay unit and one nothing-listed unit behind. The Snowball
   stemmer made no measurable difference on fresh data, though it gained 3 lay groups on tuning and 4 on the holdout.
   The phone's plain filter keeps its light stemmer.
3. **The hybrid beats plain search with no more near misses**, so it replaces it once the phone-vs-PC parity check
   passes (trinity step 4).
   - Lay: 14 units better and 3 worse than words (exact McNemar p = 0.006).
   - Uncovered honest: equal (182).
   - Nothing listed: 105 against 33. The meaning floor keeps most uncovered topics quiet.
   - Detail: 78, within the 2-unit margin of 80.
   - The rule was written against words. The hybrid is also ahead of the phone's filter on every part except detail
     (78 against 80, inside the same margin). That paired test was not run, so this is a description, not a
     result.

## What it shows

- **Lay situations are the gap.** Even the hybrid passes under half (80/166). Examples are someone describing what
  happened without naming it ("grandma swallowed some meat and her lips are turning blue"). Pages are found by their
  names only (title, topic names, headings; owner decision 20). Those names hold no such words, and meaning scores
  over names do not separate the right page from the others.
- **The honest screen almost holds.** For 182 of 188 uncovered topics, either nothing is listed or the screen names
  the topic's word as in no guide. The 6 failures need 2 fewer to meet the bound. They are topics whose words all
  appear in some page's names.
- **Details are fine.** A covered subject with an uncovered detail lists the subject's page 94–96% of the time.
- **The holdout (publisher-style questions and Gemini paraphrases) passes easily for all three.** Lay recall measured
  on paraphrases overstates real lay use. The challenge set's situations are the harder, truer test.

## Phone parity (trinity step 4, 12-08)

The rule was written into the golden file before any phone ran: every case lists the PC's pages in the PC's order (a
case may differ only where a page's PC score is within 0.005 of a floor, at most 1% of cases), and the phone's question
vectors have cosine at least 0.999 with the PC's.

- Golden: 578 cases (tuning questions, paraphrases, the Guides filter extras and the pilot; no sealed question), built
  by `tools/knowledge/source-pilot/guide_hybrid_build.py` from the frozen `guide_hybrid.py` (its pinned hash is
  unchanged). Page vectors: 867 names of 57 pages, `assets/knowledge/guides-vectors.bin` (2.6 MB).
- JVM (`GuideHybridTest`): the Snowball word part gives the PC's rare-word pages and unknown words for all 578 cases;
  with the PC's question vectors the phone lists the PC's pages in order, scores within 1e-5.
- Device (`GuideMeaningParityTest`, **tested on emulator**, x86_64, CPU): **578 of 578 identical, worst cosine
  1.000000**. Engine opens in 16 s; median 320 ms per question, 90th percentile 470 ms.
- The Guides screen uses the hybrid once the model is ready (about 30 s the first time, including the one-time SHA-256
  check), and word search before that or without the model, with a line saying which. On the emulator, "snake bite"
  listed the PC's pages in the PC's order; "my buddy got bit by a rattler" listed nothing on both (the known lay gap:
  "bit" and "rattler" are in no page name, and the best meaning score, 0.693, is under the 0.73 floor).
- Not yet tested on a physical phone (S24+ timing and memory).

## Next

- Time and memory on the S24+ when the owner next provisions it (`provision.ps1` now copies the model;
  `phone-check.ps1` checks it).
- Lay situations need a new lever, measured on fresh sealed data. Candidates:
  - official plain-language names per topic, such as MedlinePlus "also called" names (guide-entry-1 found few lay
    phrasings there);
  - meaning scores over the page's own opening text. This changes owner decision 20 (names only), so it needs the
    owner's decision first.
