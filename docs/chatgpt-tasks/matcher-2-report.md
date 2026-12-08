# matcher-2: relaxing the matcher's all-terms rule for lay wording (PC side, tuning set only)

Every number below is **measured on the PC** on the tuning set (87 positive units, 142 negative units) and the tuning
paraphrases (`paraphrases-tuning.jsonl`, 202 items in 87 units, 162 items in 79 units whose section has a card). The
sealed holdout and its paraphrases were not opened. `measure.py`, its criteria, the question sets and the frozen
protocol are unchanged, and `--freeze` was not run.

**Result: no variant meets the goal.** Every variant that lists more paraphrases also lists a wrong-topic card
(paraphrase wrong above right ≥ 1) or answers a negative (false match ≥ 1). Only matcher-1 keeps both at 0, so
**the product default stays matcher-1** (`stopList: null, cutoff: null, slack: 0`). The new options are in the code
for measurement only. With these settings they change nothing (coord does nothing when no term may miss).

## Method (standard IR practice, nothing chosen from the miss list)

- **Stop list:** the Snowball project's published English stop list (BSD). It is vendored unchanged as
  `tools/knowledge/source-pilot/stopwords-en-snowball.txt` (SHA-256 `c8d811c2…a24f8`), copied from the
  `snowball/english_stop.txt` resource of an Apache Lucene jar already on the PC (nothing downloaded; Lucene's header
  names the source and licence). It is read as Lucene's `getSnowballWordSet` reads it and added to `FUNCTION_WORDS`.
  The variant "+ its commonest words" also adds the 42 words that the same file lists, commented out, as "among the
  commonest in English" (get, go, see, take, way, first, still…). No word was picked by hand. No sklearn, SMART or NLTK
  list was on the PC, and nothing was downloaded.
- **Minimum-should-match** (the Lucene/Elasticsearch common-terms query): a term on at least `cutoff` of the
  486 cards is *common*. Every other term must be on the card, and at most `slack` common terms may be missing. A
  question made only of common terms needs every term (that query's conjunction case). The title-hit requirement and
  `rank="title"` are kept. With slack, **coord** (Lucene's classic coord factor) ranks cards with fewer missing terms
  first. Grid: cutoff 1, 2, 5, 10, 20% × slack 1, 2.
- **Combined:** Snowball (the only stop list with no false match) with 5% (the lowest cutoff with no false match),
  then with the kept asks (`tools/npu/out/asks-1/asks.jsonl`, 1,121 asks), and without coord.

## Table

Recall columns give the 95% lower bound. Wrong above right and false match give the one-sided 95% upper bound
(as `matcher.py` prints them). Run:
`matcher.py --files <snapshots> --paraphrases tools/knowledge/source-pilot/paraphrases-tuning.jsonl --asks <kept asks> --terms`.

| matcher | publisher recall@5 | publisher wrong above right | masked recall@5 | paraphrase recall@5 (items) | paraphrase recall@5, carded units (items) | paraphrase wrong above right | false match |
|---|---|---|---|---|---|---|---|
| **matcher-1: every term (product, recommended)** | 79/87 (84.0%) | 0/87 (3.4%) | 6/86 (3.1%) | 0/87 (0.0%) (4/202) | 0/79 (0.0%) (4/162) | 0/87 (3.4%) | 0/142 (2.1%) |
| stop list: Snowball | 79/87 (84.0%) | 0/87 (3.4%) | 10/86 (6.4%) | 0/87 (0.0%) (7/202) | 0/79 (0.0%) (7/162) | 1/87 (5.3%) | 0/142 (2.1%) |
| stop list: Snowball + its commonest words | 79/87 (84.0%) | 0/87 (3.4%) | 12/86 (8.3%) | 1/87 (0.1%) (17/202) | 1/79 (0.1%) (17/162) | 1/87 (5.3%) | 1/142 (3.3%) |
| min-should-match: common = on 1% of cards, 1 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 8/86 (4.7%) | 1/87 (0.1%) (13/202) | 1/79 (0.1%) (13/162) | 0/87 (3.4%) | 2/142 (4.4%) |
| min-should-match: common = on 1% of cards, 2 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 8/86 (4.7%) | 5/87 (2.3%) (24/202) | 5/79 (2.5%) (24/162) | 0/87 (3.4%) | 2/142 (4.4%) |
| min-should-match: common = on 2% of cards, 1 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 8/86 (4.7%) | 3/87 (0.9%) (19/202) | 3/79 (1.0%) (19/162) | 1/87 (5.3%) | 2/142 (4.4%) |
| min-should-match: common = on 2% of cards, 2 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 9/86 (5.6%) | 7/87 (3.8%) (28/202) | 7/79 (4.2%) (28/162) | 1/87 (5.3%) | 3/142 (5.4%) |
| min-should-match: common = on 5% of cards, 1 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 9/86 (5.6%) | 2/87 (0.4%) (21/202) | 2/79 (0.5%) (21/162) | 2/87 (7.1%) | 0/142 (2.1%) |
| min-should-match: common = on 5% of cards, 2 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 10/86 (6.4%) | 5/87 (2.3%) (30/202) | 5/79 (2.5%) (30/162) | 4/87 (10.2%) | 0/142 (2.1%) |
| min-should-match: common = on 10% of cards, 1 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 9/86 (5.6%) | 1/87 (0.1%) (14/202) | 1/79 (0.1%) (14/162) | 3/87 (8.7%) | 0/142 (2.1%) |
| min-should-match: common = on 10% of cards, 2 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 10/86 (6.4%) | 1/87 (0.1%) (15/202) | 1/79 (0.1%) (15/162) | 4/87 (10.2%) | 0/142 (2.1%) |
| min-should-match: common = on 20% of cards, 1 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 6/86 (3.1%) | 0/87 (0.0%) (4/202) | 0/79 (0.0%) (4/162) | 1/87 (5.3%) | 0/142 (2.1%) |
| min-should-match: common = on 20% of cards, 2 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 6/86 (3.1%) | 0/87 (0.0%) (4/202) | 0/79 (0.0%) (4/162) | 1/87 (5.3%) | 0/142 (2.1%) |
| Snowball + min-should-match 5%, 1 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 12/86 (8.3%) | 2/87 (0.4%) (22/202) | 2/79 (0.5%) (22/162) | 2/87 (7.1%) | 0/142 (2.1%) |
| Snowball + min-should-match 5%, 2 may miss | 79/87 (84.0%) | 0/87 (3.4%) | 13/86 (9.2%) | 5/87 (2.3%) (31/202) | 5/79 (2.5%) (31/162) | 4/87 (10.2%) | 0/142 (2.1%) |
| Snowball + asks (title hit) | 78/87 (82.6%) | 0/87 (3.4%) | 14/86 (10.1%) | 0/87 (0.0%) (8/202) | 0/79 (0.0%) (8/162) | 1/87 (5.3%) | 0/142 (2.1%) |
| Snowball + 5%, 2 may miss + asks (title hit) | 78/87 (82.6%) | 0/87 (3.4%) | 16/86 (12.0%) | 6/87 (3.0%) (35/202) | 6/79 (3.4%) (35/162) | 4/87 (10.2%) | 0/142 (2.1%) |
| Snowball + 5%, 2 may miss + asks (covers half) | 78/87 (82.6%) | 0/87 (3.4%) | 34/86 (30.7%) | 6/87 (3.0%) (35/202) | 6/79 (3.4%) (35/162) | 4/87 (10.2%) | 0/142 (2.1%) |
| Snowball + 5%, 2 may miss, no coord | 79/87 (84.0%) | 0/87 (3.4%) | 12/86 (8.3%) | 5/87 (2.3%) (32/202) | 5/79 (2.5%) (32/162) | 4/87 (10.2%) | 0/142 (2.1%) |

Recommended: **matcher-1** (the only row with false match 0/142 and wrong above right 0 on both sets). `PARAMETERS`
gains the new keys at their off values: `"stopList": None, "cutoff": None, "slack": 0, "coord": True`. Product
behaviour is unchanged.

## Why each relaxation fails (tuning items, read)

- **A dropped word can be the subject.** "How do I make a solar still?" (adjacent-topic negative) lists *Solar
  disinfection* once "still" is a stop word (Snowball's commonest list) or a common term (1%). Snowball's own notes
  warn about such homonyms.
- **Collection frequency is not importance in a small, clustered library.** At 1–2%, "spider" and "tourniquet" count
  as common, so "Should I put a tourniquet on a spider bite?" (negation negative) lists the snake-bite *Know what not to
  do* card. At 5%, "radiation" counts as common because the radiation FAQ has many cards, so "How do you treat someone
  who has radiation sickness?" lists *Acute Mountain Sickness*.
- **With fewer terms, one title hit is weak evidence.** Even the plain Snowball list (which removes only words like
  "during") lets "Can you head into the park during the night?" match *Night Sky Viewing > Star Gazing*. That card holds
  "head", "park" and "night", and its title holds "night".
- Asks add 1–4 paraphrase items and cost one publisher unit, as in asks-1. Turning coord off moves one paraphrase item
  and one masked unit, and the safety columns stay the same.

## Synonym expansion: the numbers say it is needed (owner decision, not built)

The loosest setting tried, 1% / 2 may miss, lets two terms that are on 5 or more cards go missing. Even so, it lists
the right card for only **24 of 162** carded paraphrases. Of the other 138, classified against the right card:

- 65 lack a term that is on fewer than 5 cards, or on none;
- 71 lack three or more terms that are each on 5 or more cards;
- 1 has no title hit, and 1 passes the rule but ranks below 5th.

So almost every miss is vocabulary mismatch: the card does not hold the asker's words (shut/close, watch/view,
mobile/smartphone, exposed/exposure, lay words). Letting more terms miss cannot fix this, since at 2 missing terms the
matcher already answers negatives. Lay-wording recall needs vocabulary mapping instead. That means synonym expansion
(for example WordNet) or a lay-to-publisher term table. Either is a download that would ship to the phone, so it is the
owner's decision, and any mapping must be measured against the same near-miss negatives. Asks are not this mapping:
they need every question term, as asks-1 showed.

## Code, tests, protocol

- `tools/knowledge/source-pilot/matcher.py`: options `stopList`, `cutoff`, `slack` and `coord`, and the asks path
  under the same term rule. `TERM_VARIANTS` and `--terms` print the table above. `stop_words` and `snowball_words`
  read the vendored list.
- `tools/knowledge/source-pilot/stopwords-en-snowball.txt`: vendored, unchanged (BSD notice inside).
- Tests (PC, `tools/.venv-docling`, snapshots via `BASTION_SOURCE_FILES`): `test_matcher.py` 23 (6 new: the vendored
  list and how it is read; stop list before the all-terms check; only common terms may miss; title hit and the
  conjunction case; coord; asks under the same rule). `test_asks.py` 12, `test_questions.py` 46 and `test_register.py`
  7 pass (1 skip). `test_measure.py` 32/33: `test_the_committed_protocol_is_current` fails because the protocol pins
  `matcher.py`'s SHA-256 and `PARAMETERS`, and both changed. Merging this needs a re-freeze
  (`measure.py --freeze --without-holdout`), which this task was told not to run.
