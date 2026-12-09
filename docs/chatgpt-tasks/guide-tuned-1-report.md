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

## 3. EmbeddingGemma 2, the file the phone would load (owner 12-08 "Yes" to the download)

**Tested on the PC (CPU), tuning set only.**

**The file:** `embeddinggemma-2-740m.litertlm`.
- Source: `litert-community/embeddinggemma-2-740m-litert-lm`, at commit 2a07a303.
- Licence Apache-2.0; not gated.
- 484,622,336 bytes, SHA-256 `e7a8a2204b91e0f96e92960e84a09a89212e1633dcb7575a9bf3378b4df77f4c`, matching the
  published hash.
- Kept in the PC's model folder (`~/.cache/bastion-models/`), never in git.

**How it ran:**
- Google's `litert-lm` 0.19.1, the app's version, in its own venv (`tools/.venv-litert`).
- `tools/knowledge/embed-test/litert_embed.py` checks the file's hash, then writes the vectors that `guide_dense.py`
  reads.
- Prompts from Google's model card, the same as the 300M model.
- Load 4.6 s; about 0.14 s per text on the busy PC (1,393 texts in 195 s).

| list | lay groups | uncovered, nothing listed | covered subject's page listed |
|---|---|---|---|
| A, any word (on the phone now) | 75/87 | 8/27 | 86/95 |
| common-terms rule, cutoff 0.2 (no model) | 75/87 | 13/27 | 86/95 |
| EmbeddingGemma 2, fill, floor 0.73 | 81/87 | 26/27 | 19/95 |
| EmbeddingGemma 2 hybrid, high 0.73, low 0.72 | 83/87 | 26/27 | 39/95 |
| EmbeddingGemma 2 hybrid, high 0.73, low 0.63 | 85/87 | 20/27 | 84/95 |
| EmbeddingGemma 2 hybrid, high 0.73, low 0.67 | 85/87 | 23/27 | 79/95 |
| (EmbeddingGemma 300M hybrid, for comparison; cannot ship) | 85/87 | 25/27 | 84/95 |

- **Its scores sit on another scale.** Uncovered topics score 0.62 to 0.78, with the top five at 0.713, 0.713,
  0.715, 0.723 and 0.779. Floors do not carry over between models.
- **It separates less well than the 300M model.** At the covered level of filter A it keeps 20 of 27 uncovered
  topics quiet; the 300M model keeps 25.
- **It still beats word search on tuning.** At high 0.73, low 0.63 it finds 10 more lay groups and keeps 7 more
  uncovered topics quiet, for 2 fewer covered pages.
- **No setting meets all three bars**, and every floor here was read off the tuning set.
- **Not checked:** the same file on a phone. The same runtime version on Android should give the same vectors; the
  phone spike has to show it.

## 4. The flagship ceiling: Qwen3-Embedding-8B (owner 12-08 "Yes", "You clear space then go", "You can run it go")

How far can meaning-based ranking go with the best open model there is? This is a PC ceiling test, not a phone
candidate: an 8B model does not fit on the phone.
- **Model:** Alibaba's Qwen3-Embedding-8B, Apache-2.0. It ranked first on the RTEB retrieval leaderboard in
  late-November 2026 snapshots.
- **Runtime:** Qwen's own 4-bit file (`Qwen3-Embedding-8B-Q4_K_M.gguf`, SHA-256 `3fcd3feb…0b85`), run on the CPU by
  llama.cpp b13083's official Windows build (zip SHA-256 `0401bb6f…304c`), through `embed-test/gguf_embed.py`.
  - Last-token pooling; the server adds the end-of-text token itself (checked).
  - Queries use the card's default retrieval instruction, not tuned here.
  - 4-bit because the library conversion held most of the PC's memory.
- **Same test as sections 2–3:** 1,393 texts (the 867 page names, the tuning questions and the lay paraphrases),
  embedded in 41 minutes on 4 threads.

| Variant (tuning set; floors read off it) | Lay groups | Uncovered quiet | Covered subject listed |
|---|---|---|---|
| Phone's word filter (common terms) | 75/87 | 13/27 | 86/95 |
| Qwen3-8B alone, floor 0.48 | 84/87 | 24/27 | 80/95 |
| Qwen3-8B alone, floor 0.52 | 81/87 | 27/27 | 66/95 |
| **Qwen3-8B hybrid, high 0.51, low 0.43** | 84/87 | 25/27 | 85/95 |
| Qwen3-8B hybrid, high 0.51, low 0.37 | 84/87 | 24/27 | 87/95 |
| (EmbeddingGemma 300M hybrid; cannot ship) | 85/87 | 25/27 | 84/95 |
| (EmbeddingGemma 2 hybrid; the file the phone would load) | 85/87 | 20/27 | 84/95 |

- **The ceiling is the same place as the 300M model.** With the covered subject still listed (85/95), the best open
  model keeps 25 of 27 uncovered topics quiet, one short of the bar.
- **It does separate more cleanly.** Its uncovered topics score 0.28–0.52, so a single floor of 0.52 keeps all 27
  quiet with 81/87 lay. But it then drops 29 of the 95 covered subjects with an added detail.
- **So the limit is the questions, not the model size.** "Snake bite while on warfarin" and an uncovered topic look
  alike to every model tried: a subject near the pages plus words no page holds.
  - Raising the model from 300M to 8B parameters moved the trade-off very little.
  - The remaining lever is the one Gemini named: build-time entry terms per page (controlled vocabulary), or an owner
    decision on whether a covered subject with an uncovered detail should list its page.
- **EmbeddingGemma 2 sits well below this ceiling** (20/27 at the same covered level). A phone model would gain from
  a better small model, but no model reaches all three bars on this set.
- **Not checked:** full precision (4-bit may cost a little), and anything outside the tuning set. The sealed sets
  stay closed.

## Next (the rest of the trinity's order)

1. **Done 12-08 (section 3).** EmbeddingGemma 2 was re-measured on the PC with the shipping file and runtime.
2. **Done 12-08 (`guide-challenge-1-plan.md`):** seal a larger set, with the covered-subject bar fixed in advance:
   - about 60–90 uncovered questions;
   - short, misspelled and spoken-style queries;
   - lay wording not written by Google's model.
3. Freeze, then open the holdout once.
4. **Done 12-08 (owner "Yes"):** the common-terms rule replaced filter A on the phone (`guide/GuideFilter.kt`, tested on the emulator).
