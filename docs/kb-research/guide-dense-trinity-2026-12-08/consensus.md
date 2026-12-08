# Guide-dense trinity, 2026-12-08: consensus

Owner 12-08: "Ask trinity", on Claude's proposal to freeze EmbeddingGemma (fill list, floor 0.42) for the Guides topic
filter and open the sealed holdout once (`docs/chatgpt-tasks/guide-dense-1-report.md`). The brief is `brief.txt`.

Claude's answer (Fable 5.2) was sealed first, in commit 5ff08c2d. Gemini (gemini-4-carbon-high, agy) and GPT
(gpt-6.2-astra, ultra reasoning, Codex) then answered blind and in parallel.

The panel's arithmetic was checked by code. Every figure below holds:
- 0 of 25 listed gives a one-sided 95% upper bound of 11.3%.
- A bound of 5% needs 59 questions with none listed, or 93 with at most one.
- At a true rate of 1/27, 25 questions fail the bar 23.6% of the time. At 8%, they still pass 39.5% of the time.
- Gemini's acceptance risks: P(at most 1 of 25 | 10%) = 27.1%; P(2 or more | 5%) = 35.8%.
- GPT: 82 − 75 = 7 lay groups gained, 26 − 8 = 18 more uncovered topics empty, a gap of 0.048.

**Verdict (3/3): the proposal is premature.** Keep filter A on the phone and keep the holdout sealed. EmbeddingGemma
is a reasonable candidate (GPT) or a promising direction (Claude). Gemini goes further: it calls the proposal wrong and
a 300M model the wrong tool for 57 titles.

## 3/3: agreed

1. **Do not open the holdout now.** Spending the one-use test comes last, not first.
2. **25 uncovered questions cannot certify the 95% bar.** They also come from the same two templates the floor was
   read off.
   - Seal more uncovered questions, in new shapes: short, misspelled and spoken-style, not template sentences.
   - Seal lay wording not written by Google's model. GPT prefers real public lay questions with checkable labels.
3. **Test what would ship, first.**
   - Check that Google's official weights can be obtained without a Google sign-in, and that the Gemma terms suit the
     kit.
   - Run the quantised model on the S24+ and compare its scores and rankings with the PC's. Freeze only after that.
   - The bfloat16 PC scores are provisional.
4. **Compare against a tuned word search, not only "any word" and "all words".**
   - Claude and Gemini name the same fix: drop template phrases ("first aid", "how to"), add a score or IDF floor,
     and attach build-time lay entry terms to each page (controlled vocabulary, like MeSH entry terms).
   - GPT asks for a thresholded lexical baseline and an ablation.
   - The model ships only if it beats that baseline.
5. **Covered subject plus an uncovered qualifier needs its own bar.** At 0.42, "...on warfarin" lists nothing, where
   filter A lists the covered page. That page is a useful one to browse. Claude: list the covered page and show the
   unplaced words. Gemini: an empty list there is a regression ("dangerous silence"). GPT: define near misses by the
   titles shown, and predeclare which pages are acceptable.
6. **If the frozen candidate fails:** the phone keeps filter A, the opened holdout is spent, nothing is retuned on
   it, and any new candidate needs fresh sealed data.

## Split

- **A 300M model in release.**
  - Claude and GPT: not proven yet; only if it beats the tuned word search on the frozen tests.
  - Gemini: no. It cites economy of mechanism and Zinkevich's rule #1, and asks for controlled vocabulary plus lexical
    gating instead.
- **Pass rule if the 25 are used as they are.**
  - GPT: at most 1 listed, and strictly better than filter A on both counts.
  - Gemini: 0 of 25, or expand the set to 60–100 first.
  - Claude: expand to at least 93 first.

## Errors found in the answers

- **Gemini:** "adjacent" hits at 0.42 (5 of 6) "violate without more near misses". This is wrong: filter A lists
  something for all 6, so the model lists fewer.
- **Gemini:** "embedding bare subheadings without page titles". This does not apply. Each name was embedded with its
  page title ("title: … | text: …"), but the brief did not say so.
- **Gemini:** "official weights require Google sign-in". Not verified. Hugging Face's gate needs a Hugging Face
  account; checking this is the licence step in point 3.
- **Gemini:** "bge-small led raw recall, 85/87 vs 82/87". The 85 comes at a floor where bge lists pages for 16 of 27
  uncovered topics, so it is not comparable.

## Next, in the panel's order (steps 1–2 done 12-08: `docs/chatgpt-tasks/guide-tuned-1-report.md`; step 3 sealed 12-08: `docs/chatgpt-tasks/guide-challenge-1-plan.md`)

1. The licence and provenance check: a web lookup, cheap.
2. Tune the word search on the tuning set: template stop-phrases, a floor, lay entry terms per page.
3. Seal a larger uncovered set and a challenge set of short, misspelled and spoken queries.
4. The phone spike, and a check that the phone's scores match the PC's.
5. Freeze, then open the holdout once.
