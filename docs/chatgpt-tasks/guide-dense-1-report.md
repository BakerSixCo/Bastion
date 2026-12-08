# guide-dense-1: meaning-based ranking for the Guides topic filter (Claude, 12-08)

Owner 12-08: "Yes" to the off-the-shelf embedding test on the PC. Build-sheet decision 19 says to use an embedding
model for ranking only if it beats plain search without more near misses. Since decision 20, typed words on the phone
only find Guides pages, so this measures the Guides topic filter, exactly as guide-test-1 did:
- the same 57 pages;
- the same names (page title, register topic names, publisher headings; never page text);
- the same tuning questions and scoring.

Script: `tools/knowledge/embed-test/guide_dense.py`. **Tested on the PC, tuning set only.** The holdout was not read,
nothing is frozen, and the phone is unchanged.

The card list (one-list-1, 12-07) was repeated with vectors computed from scratch (`embed_test.py`, bge-small) and
showed the same pattern. The card list is no longer on the phone.

## Method

A page's score is the best cosine between the question and any one of its names. Each model uses its own retrieval
prompts. The floor is swept from 0.40 to 0.95. Three lists, at most 5 pages each:

- **dense:** pages at or above the floor, best first.
- **gate:** filter A's word ranking, keeping only pages at or above the floor.
- **fill:** filter B's all-word pages first, then pages at or above the floor. This is the trinity's hybrid: strict
  hits first, meaning-based after.

Bars (guide-test-1):
- the right page in the first 5 for 80% of lay question groups (202 paraphrases written by Gemini, 87 groups);
- nothing listed for 95% of uncovered topics (27).

## Models

| model | licence | size | file (model.safetensors) SHA-256 |
|---|---|---|---|
| `BAAI/bge-small-en-v1.5`, revision 5c38ec7c | MIT | 33M parameters, 133 MB at fp32 | `3c9f31665447c8911517620762200d2245a2518d6e7208acc78cd9db317e21ad` |
| `unsloth/embeddinggemma-300m` (ungated copy of Google's weights; Gemma terms), revision bfa3c846 | Gemma terms | 300M parameters, 1.2 GB at fp32 (run in bfloat16) | `cbf5a78393b6a033e0b8a63a57549964f7ed5c6fbeb4ba0694214f36123f2fd2` |

Both were downloaded once from huggingface.co into the PC's model cache. Nothing is fetched by the scripts.

## Results (bge-small)

| list | floor | lay groups, right page in first 5 | uncovered topics, nothing listed |
|---|---|---|---|
| A, any word (**on the phone now**) | – | 75/87 (86%) | 8/27 (30%) |
| B, all words | – | 2/87 (2%) | 27/27 (100%) |
| fill | 0.61 | 85/87 (98%) | 11/27 (41%) |
| fill | 0.66 | 83/87 (95%) | 20/27 (74%) |
| fill | 0.69 | 80/87 (92%) | 22/27 (81%) |
| fill | 0.70 | 76/87 (87%) | 23/27 (85%) |
| fill | 0.73 | 71/87 (82%) | 26/27 (96%): **both bars** |
| dense | 0.73 | 70/87 (80%) | 26/27 (96%): both bars |

- **It beats plain search on both counts.** At every floor from 0.61 to 0.70, the fill list:
  - finds more lay groups than filter A;
  - lists pages for fewer uncovered topics.

  That is decision 19's adoption test, met on tuning.
- **Both bars are met only at 0.73, with no margin.** The highest uncovered question scores 0.732. At 0.74, lay
  recall falls to 79%.
- **The gate is never better than fill.**
- **The other trick kinds still list the covered page.** These are a covered subject plus an uncovered qualifier,
  such as a medicine, an age or a symptom. At 0.66, nothing is listed for:
  - contraindication 9/37;
  - population 2/14;
  - subsymptom 0/22.

  On a topic list that is the right page to open. Nothing on this screen answers the question.

## Results (EmbeddingGemma)

| list | floor | lay groups, right page in first 5 | uncovered topics, nothing listed |
|---|---|---|---|
| fill | 0.40 | 82/87 (94%) | 26/27 (96%): both bars |
| fill | 0.42 | 82/87 (94%) | 26/27 (96%): both bars |
| fill | 0.44 | 80/87 (92%) | 26/27 (96%): both bars |
| fill | 0.46 | 77/87 (89%) | 27/27 (100%): both bars |
| fill | 0.48 | 74/87 (85%) | 27/27 (100%): both bars |

- **It passes both bars at every floor from 0.40 to 0.48** (0.40 was the lowest floor swept).
- **There is room on both sides.**
  - The uncovered topics score 0.15 to 0.46, with a median of 0.27. Only one is above 0.38 (0.456); the next is 0.372.
  - Lay recall stays at or above 85%, against the 80% bar.
- **It lists less than filter A for every other trick kind.** At 0.42, nothing is listed for:
  - contraindication 34/37 (A: 0/37);
  - population 10/14 (A: 0/14);
  - subsymptom 16/22 (A: 0/22).
- **Dense and fill give the same lists here**, because filter B's all-word hits are rare.
- **bge-small separates far less well.** Its uncovered topics reach 0.73, and lay pages score in the same band.

## Caveats

- Every floor was read off these same tuning questions. 27 uncovered topics is a small set: one question is 3.7
  points.
- Gemini wrote the paraphrases, and EmbeddingGemma is from the same company, so its lay recall may be flattered.
  bge-small (BAAI) is unrelated to either. The uncovered-topic scores do not depend on the paraphrases.
- **Phone cost: not measured.**
  - Only the typed query would be embedded on the phone. The page-name vectors would be computed on the PC and shipped
    with the guides.
  - EmbeddingGemma may run through LiteRT-LM, which is already a dependency (not checked).
  - bge-small would need a new runtime (LiteRT or ONNX Runtime), which needs an owner decision.

## Next

**Superseded 12-08 by the trinity (3/3, `docs/kb-research/guide-dense-trinity-2026-12-08/consensus.md`).** Keep
filter A and keep the holdout sealed. First come, in order:
1. the licence and provenance check;
2. a tuned word search with lay entry terms per page;
3. a larger sealed uncovered set plus short, misspelled and spoken queries, with a bar for a covered subject plus an
   uncovered qualifier;
4. the phone spike, with a check that the phone's scores match the PC's.

The original proposal follows.


1. **Freeze the design before the holdout opens:** EmbeddingGemma, fill list, floor 0.42.
   - 0.42 sits 0.05 above the second-highest uncovered topic.
   - It is 12 lay groups above the recall bar (70 of 87 needed).
   - Commit the plan and bars first, as guide-test-1 did.
2. **Open the holdout once:** its 25 uncovered topics and the lay-paraphrase holdout. It passes only if:
   - it meets both bars;
   - it finds more lay groups than filter A;
   - it lists pages for fewer uncovered topics than filter A.
3. **Only then, the phone spike:**
   - Run EmbeddingGemma through LiteRT. LiteRT-LM 0.19.1, already in the APK, has an `EmbeddingEngine`; check that it
     loads this model.
   - Measure latency, memory and APK size on the S24+.
   - The model file would be a managed asset like the speech model.
   - Before it ships: the licence (Gemma terms, on the licensing watchlist), and the provenance (Google's own release,
     not the unsloth copy used here).

If the holdout fails, the phone keeps filter A. bge-small would pass only at a floor read off the tuning set with no
margin, so it is not a fallback.
