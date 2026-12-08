# guide-tuned-1: licence check, tuned word search, and the covered-subject bar (Claude, 12-08)

Owner 12-08: "Yes" to the guide-dense trinity's next steps (`docs/kb-research/guide-dense-trinity-2026-12-08/`). This
report covers steps 1 and 2: the licence check and the tuned word search. **Tested on the PC, tuning set only.** The
holdout is sealed and the phone is unchanged.

Scripts:
- `tools/knowledge/source-pilot/guide_tuned.py`: the word search;
- `tools/knowledge/embed-test/guide_dense.py`, which now also scores the covered subject and has a `--both` hybrid.

## 1. Licence and provenance (read 12-08 on the publishers' pages)

**EmbeddingGemma 300M, the model measured in guide-dense-1:**
- It is under the Gemma Terms of Use, not Apache.
- Google's copies are gated: `google/embeddinggemma-300m`, and LiteRT's `litert-community/embeddinggemma-300m`
  (`.tflite`, about 179–196 MB). Getting them takes a Hugging Face login and accepting the terms. It does not take a
  Google sign-in.
- Anyone who passes it on must:
  - include the use restrictions as an enforceable term;
  - give every recipient a copy of the terms;
  - ship a NOTICE file.

  That is a poor fit for a kit that phones pass on to each other.

**EmbeddingGemma 2 (Google, 2026-10-06):**
- Apache-2.0, not gated: `google/embeddinggemma-2`, and LiteRT-LM's `litert-community/embeddinggemma-2-740m-litert-lm`
  (485 MB download).
- 740M parameters in all: a 270M text encoder, plus image and audio encoders. 8,192-token input, 768-dimension output.
- Google's LiteRT-LM documentation shows a Kotlin `EmbeddingEngine` for it. LiteRT-LM is already in the app.
- Published text latency: S26 Ultra CPU 27 ms, 334 MB RAM.
- One inconsistency: the card's licence link points to the Gemma 4 licence page while its tag says Apache-2.0. Gemma 4
  itself is Apache-2.0.

**So:** if a model is used, EmbeddingGemma 2 removes the licence and gate blocker. It is a different model, though,
and none of the numbers below carry over to it. **Not downloaded and not measured.**

## 2. Tuned word search

All standard lexical methods, on the same pages and names as guide-test-1:
- a document-frequency stop list;
- minimum-should-match;
- an IDF-weighted coverage floor;
- Elasticsearch's common-terms rule (`cutoff_frequency`: a page is listed only if it holds a rare query word, and a
  word no page holds counts as rare);
- every combination of the above.

New bar, from trinity point 5: for a covered subject with an uncovered qualifier ("nosebleed on warfarin"), the
subject's page should be in the first 5. There are 95 such groups across six trick kinds; `check.heldBy` names the
pages. **This bar is reported, not gated,** because it was not set before measuring.

| list | lay groups, right page in first 5 (bar 80%) | uncovered topics, nothing listed (bar 95%) | covered subject's page listed |
|---|---|---|---|
| A, any word (**on the phone now**) | 75/87 | 8/27 | 86/95 |
| common-terms rule, cutoff 0.2 | 75/87 | 13/27 | 86/95 |
| minimum-should-match 34% + common terms 0.2 | 68/87 | 24/27 | 36/95 |
| IDF coverage ≥ 0.5 | 41/87 | 25/27 | 3/95 |
| common terms + the 2,000 commonest English words counted as common | 55/87 | 22/27 | 82/95 |
| EmbeddingGemma, fill list, floor 0.42 (guide-dense-1's proposal) | 82/87 | 26/27 | **10/95** |
| EmbeddingGemma, floor 0.40 | 82/87 | 26/27 | 20/95 |
| **hybrid:** meaning score ≥ 0.42–0.46, or a rare word matched and meaning score ≥ 0.30 | **85/87** | **25/27** | **84/95** |

The English word list: `first20hours/google-10000-english`, `google-10000-english-usa.txt`, SHA-256
`981c776dc7e8996accb256e5fea9d241331b9602efe0c977285734890e1ae729`. It is research use only, so it was used once in the
scratchpad and is not committed.

## What it shows

1. **Word search alone cannot keep quiet on uncovered topics without losing the rest.** Every gain on uncovered
   topics costs lay recall or the covered subject's page.
   - The uncovered questions that still list pages share a real subject word with a page: fish (a fish hook in a
     finger), solar (a solar still), cave, battery, poison and rash (poison ivy), tree.
   - Words cannot tell those apart from covered questions.
   - Lay entry terms (synonyms per page) were not built. They raise lay recall, which already passes (86%). The bar
     that fails is uncovered silence, and synonyms cannot fix it.
2. **The common-terms rule is a free gain over filter A.** Lay recall and covered pages are unchanged, and uncovered
   topics with nothing listed rise from 8 to 13. It needs no model and is a small code change.
3. **The trinity's worry was right.** At the proposed floor 0.42, EmbeddingGemma lists the covered subject's page for
   only 10 of 95 groups. It stays quiet on uncovered topics partly by staying quiet on any question with an extra
   uncovered word.
4. **A word-plus-meaning hybrid comes close to all three bars on tuning.** A rare word match lowers the meaning bar
   from 0.42 to 0.30. Result: 85/87 lay, 25/27 uncovered (one question short of the 95% bar), 84/95 covered.
   - Its two floors were read off these 27 questions, so this is a candidate, not a result.
   - It needs the larger sealed set the trinity asked for, and a model that can ship.

## Next (the rest of the trinity's order)

1. **Re-measure with EmbeddingGemma 2**, the only shippable candidate. Run the same `.litertlm` file through Google's
   `litert-lm` Python package on the PC. That is the same file and runtime as the phone, which also gives the
   phone-versus-PC check the trinity asked for. Needs a 485 MB model download and one pip package.
2. **Seal a larger set**, with the covered-subject bar fixed in advance:
   - about 60–90 uncovered questions;
   - short, misspelled and spoken-style queries;
   - lay wording not written by Google's model.
3. Freeze, then open the holdout once.
4. Independent of the above: **the common-terms rule** can replace filter A on the phone now, with no model.
