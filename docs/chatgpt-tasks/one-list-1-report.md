# one-list-1: one list with an abstention floor, measured on tuning (Claude, 12-07)

Owner 12-07: "Yes" to the PC test of the one-list design (search-list trinity 12-07, `docs/kb-research/search-list-trinity-2026-12-07/consensus.md`).
Script: `tools/knowledge/source-pilot/one_list_explore.py`. It covers the tuning set only. The sealed holdout was not read,
nothing was frozen, and no model was called (the meaning-based rows use the vectors the stopped matcher-3 run had
already computed; they are untracked, in `tools/npu/out/matcher-3/`).

**Result: no floor passes on tuning, with plain search or with meaning-based ranking.** So nothing was frozen, the
holdout stays sealed, and no sealed negative rewordings were commissioned. They wait until a design passes tuning.

## Bars (trinity 12-07, 2/3)

- Lay recall@5 of at least 80%: carded paraphrase units, scored by `measure.py`. A unit is a hit only if all its
  paraphrases are.
- Near-miss negatives that list anything: at most 5%, which is 7 of 142 units.
- Wrong card above the right one: 0. This is the existing gate.

Every list puts the strict matches first (matcher-1's rule), then the other cards that pass the floor, at most 5.
Publisher wording stays at 79/79 carded units in every row.

## Plain word search (BM25 plus heading words)

| floor | lay recall@5, units (questions) | lay wrong above right | negatives listing anything |
|---|---|---|---|
| strict only (matcher-1) | 0/79 (4/162) | 0 | 0/142 |
| none | 58/79 (133/162) | 14 | 126/142 |
| IDF-weighted term share ≥ 0.6 | 14/79 (52/162) | 2 | 12/142 |
| IDF-weighted term share ≥ 0.7 | 7/79 (36/162) | 2 | 2/142 |
| IDF-weighted term share ≥ 0.8 | 3/79 (20/162) | 3 | 0/142 |

Without a floor, plain search lists the wrong subject first. Examples of the top entry:

| question | top entry | not mentioned on that entry |
|---|---|---|
| "My father is on warfarin. Does that change first aid for anaphylaxis?" | "If a snake bites you" | warfarin, anaphylaxis |
| "What are the signs of a urinary tract infection?" | the signs of frostbite | urinary tract infection |
| "I have COPD. Can I still have a tourniquet put on an arm?" | "Putting Out Your Fire" | COPD, tourniquet, arm |

No floor keeps those out and still finds lay wording.

## Meaning-based ranking (embedding cosine, strict matches first)

| model, floor | lay recall@5, units (questions) | lay wrong above right | negatives listing anything |
|---|---|---|---|
| EmbeddingGemma, none | 74/79 (156/162) | 7 | 142/142 |
| EmbeddingGemma, cos ≥ 0.786 | 56/79 (121/162) | 0 | 24/142 |
| EmbeddingGemma, cos ≥ 0.801 | 47/79 (108/162) | 0 | 9/142 |
| EmbeddingGemma, cos ≥ 0.815 | 35/79 (84/162) | 0 | 0/142 |
| bge-small, cos ≥ 0.772 | 45/79 (106/162) | 0 | 14/142 |
| bge-small, cos ≥ 0.815 | 26/79 (72/162) | 0 | 0/142 |

Fusing the meaning-based ranking with plain search (reciprocal rank fusion) matched or trailed meaning alone in every
row.

## What it means

- **Meaning-based ranking clearly beats plain search, which is the trinity's adoption test** (3/3: adopt it only if
  recall rises and near-miss displays do not). With no negative listed on tuning, EmbeddingGemma finds 35 of 79 lay
  units; plain search finds 3. With 9 negatives listed, it finds 47 units; plain search lists 12 and finds 14.
- **Neither meets 80% lay recall at ≤5% negatives.** The near-miss questions add one uncovered qualifier (asthma,
  warfarin, a symptom) to a covered subject. On word or meaning overlap, that looks just like a covered question in
  other words.
- **Caveats:**
  - Each floor was read off these same tuning negatives: 0.815 is the highest negative's score. A frozen floor needs a
    margin, and the holdout's 369 negative units would test it.
  - Gemini wrote the paraphrases, and EmbeddingGemma comes from the same company. Its lay recall may be flattered.
    bge-small, from another lab, shows the same pattern with lower numbers.
- **A recall miss is fail-safe:** the list is empty and the library search shows the source text. A near miss is not:
  a wrong card is shown. So the near-miss bar is the one to hold. Lay recall is a usefulness floor.

## Options

1. **Meaning-based list (recommended):**
   - Strict matches first, then EmbeddingGemma-ranked cards above a floor frozen with a margin for 0 near misses on
     tuning. Each entry shows "Not mentioned: …".
   - About 44% of lay question groups find their card. The rest get "No matching card" and the library search.
   - The lay recall bar becomes a measured usefulness floor rather than 80%.
   - Next, in order:
     1. Gemini writes the sealed negative rewordings.
     2. Freeze.
     3. Open the holdout once.
     4. Measure the phone costs (EmbeddingGemma ≈ 300 MB plus its runtime: latency, memory, storage, card and
        document indexing).
2. **Strict list only:** no model. Publisher wording works; lay wording almost never finds a card and falls back to
   the library search.
3. **Ask the trinity** to set the bars for a pick-from-list menu with "Not mentioned" flags.
