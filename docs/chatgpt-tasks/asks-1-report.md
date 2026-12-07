# asks-1: question wordings per card (asks) and an independent paraphrase set (PC side)

Every number below is **measured on the PC** on the tuning set. The sealed holdout and its paraphrases were never
printed, logged or read outside `paraphrase.py holdout`.

**Status: the pipeline, the paraphrase sets and the frozen pins are done; the asks themselves are not written yet.**
The NPU job `asks-1` is queued in the live NPU queue behind the running WikiMed enrichment
(`zim-enrich-wikipedia-medicine-npu`, started 12-06, 28k+ articles done at ~15 s each; its remaining count is not
recorded). Stopping that job to run asks first was refused by the session's permission check, so the owner decides
whether to reorder. Once it starts, 486 cards take about 2 hours. **Asks do not enter yet:** there is nothing to
measure, so the product matcher keeps `asks: null`.

## Asks pipeline

- `tools/knowledge/source-pilot/asks.py export` writes one prompt per card (486, from `matcher.build_cards` at the
  pinned card date). The model sees **only the card's title path (page title, heading path) and its own text**; no
  question set is read.
- `tools/npu/write_asks.py` (the queue job) runs Qwen3-8B int4 (OpenVINO) on the NPU, greedy, `/no_think`, at most
  240 new tokens. It stores raw output per card with the model, card hash and prompt hash, and resumes per card.
- `asks.py check` keeps an ask only if every code check passes:
  - a question: ends with `?`, starts with a letter, holds a content term;
  - at most 15 words;
  - no number (digits or a number word) that is not in the card's title path or text;
  - names no other card's subject: a term the card lacks that is in another card's heading path;
  - not a repeat.
  
  It writes `asks.jsonl` (tracked): card id, section, card hash, model, prompt hash, kept asks each with the terms it
  adds that the card lacks (logged), and rejected lines with the reason. Output made for another card text or
  prompt is ignored.
- Prompt SHA-256 `6420d235144e6f6ed0c23fec159d67a8aa6c15407e8eafb59c03161387f41aca`.

## Matcher with asks (`matcher.py`)

- A card is also listed when one of its asks holds every content term of the question (same stemming and spelling
  slack). Two rules for the ask path are measured:
  - `askRule: "title"`: the question needs a title hit, as on the text path.
  - `askRule: "cover"`: the question covers at least `askCover` of that ask's terms.
- Ranking: title hits, then the best-covered ask, then focus and BM25.
- With the heading masked, an ask equal to the masked heading is hidden too. Asks are still written from the heading,
  so the masked number with asks is not independent; the paraphrase set is the measure.
- With no asks (`PARAMETERS["asks"]: null`) every list is the same as before.

## Paraphrase sets (`paraphrase.py`)

- Gemini (`gemini-4-neon-high` through the AI Ultra CLI, agy; no API key) rewrites each positive's publisher question
  as 2 lay paraphrases, **from the question alone**: never a card, its text or its asks. The asks writer never sees
  a paraphrase.
- Code checks: a question; not the source (case, spacing and punctuation folded); not the other paraphrase.
- Each paraphrase is an item with the source's answer, alternatives, topics, kind and unit, and a label (source qid,
  model, prompt hash). It is never scored masked.
- Tuning: `paraphrases-tuning.jsonl`, 202 paraphrases of 101 positives in 87 units, 0 dropped.
- Holdout: `paraphrase.py holdout` read the sealed holdout (after checking its SHA-256 against the manifest), sent
  only its positive questions to Gemini, and wrote `.sealed/paraphrases-holdout.jsonl` beside it: 402 paraphrases of
  201 questions, 0 failed. It printed and recorded only the file's SHA-256
  (`b39bcd707163ec76695733eeff66d1bf2b6fa87caa77019282f6c3aac0362ef2`, in `paraphrases-manifest.json`) and counts.
  No holdout text was printed, logged or read outside that script. It opens like the holdout, under the frozen
  protocol: recall reported, not gated; wrong above right gated at 0.

## Tuning (units; 95% bounds: lower for recall, upper for failures)

| matcher | publisher recall@5 | publisher wrong above right | masked recall@5 | paraphrase recall@5 (items) | paraphrase wrong above right | false match |
|---|---|---|---|---|---|---|
| baseline: no asks | 79/87 (84.0%) | 0/87 (3.4%) | 6/86 (3.1%) | 0/87 (0.0%) (4/202) | 0/87 (3.4%) | 0/142 (2.1%) |
| asks (each rule) | not yet: no asks written | | | | | |

The paraphrase baseline is the gap asks are for: 4 of 202 lay paraphrases find their card, and no unit is whole.
`matcher.py --paraphrases paraphrases-tuning.jsonl` prints this table, with a row per ask rule once `asks.jsonl` exists.

**Entry rule (trinity 12-07):** asks enter only if paraphrase recall@5 rises on tuning **and** false match stays
0/142 units **and** wrong above right stays 0 (publisher and paraphrase).

## To finish (after the NPU job)

```
tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/asks.py check --files <snapshots> --raw tools/npu/out/asks-1/raw.jsonl
tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/matcher.py --files <snapshots> --paraphrases tools/knowledge/source-pilot/paraphrases-tuning.jsonl
```

If an ask rule passes the entry rule, set `PARAMETERS["asks"] = "asks.jsonl"` and its rule, re-freeze
(`measure.py --freeze`), and commit `asks.jsonl` with the protocol.

## Protocol

- Re-frozen: `protocol.json` SHA-256 `3884ce4fbd5f727feb7bd00c5ce704ea340e90e4a7b66829dd9d39496650a82a`
  (`--without-holdout`: this checkout has no sealed files, so their pins come from the manifests).
- New pins: both paraphrase files (`sets.paraphrases`), the matcher's asks file (`matcher.asks`, null until asks
  enter; checked when the holdout opens), and the criterion `paraphraseRecallAt5` (reported, no bar).
- `measure.py` opens the sealed paraphrase file only under the protocol, like the holdout.

## Tests (PC)

- `test_asks.py`: 12 (new: ask checks, check/pin, paraphrase checks).
- `test_matcher.py`: 17 (5 new for the ask path), including the 2 card-set tests (snapshots given).
- `test_measure.py`: 33 (4 new: paraphrase pins, sealed paraphrases under the protocol, asks pin, committed pins).
- `test_questions.py`: 46. All pass.

## Result (Claude, 12-07, after the NPU run): asks do not enter

The NPU job ran 14:12–15:30 (WikiMed paused for it, owner 12-07 "Pause"; 9.3 s/card, 486/486). `asks.py check`:
3,888 raw asks, **1,121 kept**, 2,767 rejected (2,749 "names another card's subject", 10 "number not in the card",
8 "over 15 words"). Raw `raw.jsonl` sha256 `49e6cede229435141493937e449aa1c7e48fc4ca1816d12a096b70788a577674`; kept `asks.jsonl` sha256 `6136849cfd472c8baa792cda68d3178df27ddcc72422890c1cf835b18766dbc1`. Both stay in
`tools/npu/out/asks-1/` (not tracked): asks did not enter, so the protocol keeps `matcher.asks` null.

| matcher | publisher recall@5 | publisher wrong above right | masked recall@5 | paraphrase recall@5 (items) | paraphrase wrong above right | false match |
|---|---|---|---|---|---|---|
| baseline: no asks | 79/87 (84.0%) | 0/87 (3.4%) | 6/86 (3.1%) | 0/87 (0.0%) (4/202) | 0/87 (3.4%) | 0/142 (2.1%) |
| asks, title hit needed | 78/87 (82.6%) | 0/87 (3.4%) | 14/86 (10.1%) | 0/87 (0.0%) (5/202) | 0/87 (3.4%) | 0/142 (2.1%) |
| asks, covers half the ask | 78/87 (82.6%) | 0/87 (3.4%) | 28/86 (24.2%) | 0/87 (0.0%) (5/202) | 0/87 (3.4%) | 0/142 (2.1%) |
| asks, covers two thirds of the ask | 78/87 (82.6%) | 0/87 (3.4%) | 26/86 (22.1%) | 0/87 (0.0%) (5/202) | 0/87 (3.4%) | 0/142 (2.1%) |
| asks, covers the whole ask | 78/87 (82.6%) | 0/87 (3.4%) | 20/86 (16.0%) | 0/87 (0.0%) (5/202) | 0/87 (3.4%) | 0/142 (2.1%) |

**Entry rule not met:** paraphrase recall@5 stays 0/87 units (items 4 → 5 of 202) and publisher recall@5 drops one
unit. Asks help only when the heading is masked.

**Why paraphrases fail (diagnosis, tuning only):** the matcher needs every content term of the question in the card.
Of 202 paraphrases, 44 point at sections with no card (fda-ki-faq mostly), 4 are listed, and 153 miss because of
uncovered terms: 43 by one term, 51 by two, 59 by three or more. The most common are everyday words the function-word
list lacks (get 17, go 11, allow 10, people 9, inside 9, spot 9, up 6, out 6, see 5, need 5, take 5…), then true
synonyms (shut/close, establish/found, watch/view, indoors/inside, mobile/smartphone) and derivations the stemmer
does not join (exposed/exposure). Asks cannot fix this: an ask is only used when it holds every question term too.
The next round is the matcher's term rule, not more asks (`matcher-2`).
