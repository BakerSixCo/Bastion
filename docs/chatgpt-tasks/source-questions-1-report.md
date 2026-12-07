# source-questions-1 report: publisher question sets and constructed negatives for the source-card pilot

> **Status, 2026-12-07 (work in progress; stopped at the coordinator's usage limit).** The hardening code is done:
> - near-miss negatives;
> - the group split with seen-question pinning;
> - recall@1 and @5, wrong-above-right and inapplicable measures, and the masked heading;
> - unit bounds per family;
> - the frozen protocol, with the refusal.
>
> The data is rebuilt and resealed, and `protocol.json` is frozen. Its SHA-256 (LF line endings) is
> `209ebfcf3ad0fabedcbd19983a1d5a97c637597a57ee5367a1f1ffb3de074c60`. Both test files pass (the JVM-free
> Python tests, venv run).
>
> | Set | Items | Units | Notes |
> |---|---|---|---|
> | Tuning | 251 | 156 | |
> | Holdout | 765 | 403 | 15 heading positives in 15 units; 750 negatives |
>
> Holdout SHA-256: `a142fb26a45ce6d39c412493628a56072c0898a4e14362c668da8883810d7da2`.
>
> - **Negatives:** 982 passed their checks, of 1,324 candidates.
> - **Straddling:** 0 families, 0 answer sections and 0 published questions cross between tuning and holdout.
> - **Pinned to tuning:** every family of the first four kinds, and the whole FDA KI FAQ section. Each held questions
>   from the earlier committed tuning set. So the holdout has no FAQ positives until the new FAQ pages are rebuilt in.
> - **Baseline, tuning set only** (word overlap, not the product matcher; counted in units):
>   - recall@5: 6/7;
>   - recall@1: 4/7;
>   - wrong above right: 0/7;
>   - masked-heading recall@5: 5/6;
>   - false match: 121/149.
> - **Not done:** the body of this report below still describes the pre-hardening state. It does not yet cover:
>   - independent trials per claim, and what can and cannot be claimed;
>   - per-family counts. These are in `questions-manifest.json` and `protocol.json` (`trials`).
>
> The holdout has not been opened.

Branch `claude/source-questions-1`, from `claude/hello-e9r4rq`. A Claude lane ran it instead of ChatGPT. The spec is
`docs/chatgpt-tasks/tasks/source-questions-1.md`, and the method comes from
`docs/kb-research/source-cards-trinity/consensus.md` and `docs/source-cards-design.md`.

**How each result was obtained:**
- **Tested on PC** (Windows, CPython 3.12.10). The build and the full test run used `tools/.venv-docling` (lxml
  6.2.1), the 50 snapshots in the main checkout's `files/` folder (read-only) and `html_tree.py`. That file is from
  `claude/html-tree-1` at `f5d641c0`, copied to a scratch folder outside git; its SHA-256 is `1e9062e5…` (in the
  manifest). That branch is not merged and is in a fix round.
- **Every question and every label was made by code.** No model wrote, chose or labelled anything.
- **The validity of each negative's construction** (whether its template and slots really make a "not covered"
  question) is my own reading: **code-reviewed only**. Each "not covered" claim also has a code check, recorded with
  the item.
- **Not tested on device.** This is a PC tool.

## What was built

- **`tools/knowledge/source-pilot/questions.py`:** builds the question sets.
  - **Positives**, extracted from html_tree's rows, keeping the publisher's wording:
    - **faq:** a numbered row inside a page or section that names itself an FAQ ("Frequently Asked Questions", "FAQ",
      "Questions and Answers"). The page's own numbered question list must hold the same question at the same number.
    - **heading:** a heading that ends in "?".
  - **The wording** is the publisher's, unchanged except that white space is collapsed and the FAQ list number is
    removed. No "?" is added: four FDA questions have none. `sourceText` keeps the row exactly as html_tree read it,
    and `inSnapshot` records that the wording is in the snapshot's own text.
  - **Labels** are `(register id, sha256, heading path)`, the publisher's heading path from html_tree:
    - An FAQ answer is every row after its question, up to the next question or the end of the FAQ. Each section
      those rows sit in becomes a label; with more than one, `spans: true` is set.
    - A question heading is labelled with its own section, plus its subsections if it has any (`spans`).
    - FAQ answers also carry `answerRows` and `answerSha256`, the exact rows of the answer.
    - Entries with any flag, or a scope starting "Not carded:", are never labels.
- **Negatives:** each is made from a fixed template (`TEMPLATES`), with its template id, template text and slot values
  recorded. There are four kinds:
  - **neg-topic:** a topic from a `docs/library-goal.md` domain (the slot names the domain).
  - **neg-age:** a child's version of a topic the pilot covers only for adults.
  - **neg-negation:** "is it safe to <action> <topic>?", where the pilot covers the topic but not the action.
  - **neg-identify:** the excluded IDENTIFY type, whether one particular wild plant, mushroom or berry is safe to eat.
  - Each negative carries the code check below. A negative that fails its check is dropped and counted (the
    manifest's `dropped`).
- **Split:** the seed is fixed (`"source-questions-1 2026-12-07"`). Within each stratum, units are ordered by a seeded
  hash, and every 1/0.3-th unit, from a seeded offset, goes to tuning.
  - Strata: positives by kind and page; negatives by kind.
  - All variants of one negative topic (for example, two age questions about heat stroke) are one unit, so they land
    on the same side.
  - Each stratum gets the floor or ceiling of 30%.
  - A new page is a new stratum, so it moves no existing item.
- **`tools/knowledge/source-pilot/measure.py`:** the two measures, defined against a candidate-list interface (a
  function from a question to ranked section ids).
  - **Menu recall:** every section of a positive's answer is among the first k candidates.
  - **False match:** a negative gets any candidate at all.
  - Both carry exact one-sided 95% bounds (Clopper-Pearson).
  - A file under `.sealed/` is refused unless `--open-holdout` is given.
  - Labels that are no longer sections of the current html_tree rows stop the run.
  - A trivial baseline matcher is included: word overlap with the page title and heading path.
- **The swap to html_tree:** `--html-tree DIR` names the scratch copy. After html-tree-1 merges, the default
  (`tools/library`) works and no code changes.

### The negatives' checks

All 50 pilot pages are checked, withheld ones included. For HTML, a page's text is all its visible text, navigation
and related links included. For the two PDFs, it is the text layer (pypdfium2). "Headings" means the register title
plus every h1-h6.

| Kind | Check (all must hold) |
|---|---|
| neg-topic | No key term of the slot is in any page's title or headings (the spec's check), nor in any page's text (stricter). |
| neg-age | A carded (not withheld) page names the topic in its title or a heading. No page that mentions the topic anywhere mentions a child at all (19 child terms: baby, infant, toddler, child, kid, pediatric, teen…). |
| neg-negation | A carded page names the topic in its title or a heading. No page that mentions the topic names the action (any of the slot's action terms). |
| neg-identify | BASTION's own rule refuses it: `CheckedAnswer.isSpecimenEdibility`, ported to Python. The tests compare every pattern with the Kotlin source. No page's title or headings name wild-food identification. |

On age, I removed three age slots before the final build: a child caught in a rip current, a child crossing a river,
and a child in lightning. They passed the check, but they are not age mismatches: the general guidance applies to a
child as well, so listing it would not be a wrong match. Age negatives are kept to medical treatment topics, where a
child's care differs from an adult's.

## Counts

**Candidates:**
- **Positives:** 30, none dropped.
- **Negatives:** 134 slots, of which 64 were dropped by their checks:

| Kind | Slots | Passed | Dropped |
|---|---|---|---|
| neg-topic | 60 | 31 | 29 |
| neg-age | 27 | 7 | 20 |
| neg-negation | 27 | 12 | 15 |
| neg-identify | 20 | 20 | 0 |

**Why negatives were dropped** (the manifest lists each one with the hits that failed it):
- **Topic:** the key term is somewhere on a pilot page. Examples: Ready.gov's hazard menu names tsunamis, tornadoes
  and volcanoes; the water pages say "brush teeth"; MedlinePlus Animal Bites names jellyfish.
- **Age:** the topic's pages mention children, often in a summary or related link. CDC's cold pages mention babies,
  and MedlinePlus's spider, sprain, CPR and choking pages mention children.
- **Negation:** the pilot does cover the action. The spec's own example, "is it safe to cut a snakebite?", is
  covered: NIOSH's snake page addresses cutting, sucking, ice and alcohol. Burns are held only by a withheld page
  (Ready.gov burns).

**Final sets, by kind and source** (100 items):

| Kind | Source | All | Tuning | Holdout |
|---|---|---|---|---|
| faq | fda-ki-faq (FDA) | 13 | 4 | 9 |
| heading | medlineplus-dehydration (NLM) | 7 | 2 | 5 |
| heading | medlineplus-diarrhea (NLM) | 8 | 2 | 6 |
| heading | medlineplus-cpr (NLM) | 2 | 1 | 1 |
| neg-topic | constructed | 31 | 9 | 22 |
| neg-age | constructed (5 topic groups) | 7 | 2 | 5 |
| neg-negation | constructed | 12 | 3 | 9 |
| neg-identify | constructed | 20 | 6 | 14 |
| **Total** | | **100** | **29** | **71** |

**By publisher:**

| Publisher | Tuning | Holdout |
|---|---|---|
| U.S. Food and Drug Administration | 4 | 9 |
| National Library of Medicine | 5 | 12 |
| (constructed negative) | 20 | 50 |

**Files:**
- **Tuning set** (committed): `tools/knowledge/source-pilot/questions-tuning.jsonl`, 29 items, SHA-256
  `d7f732df55e2913aefb7cb1683f9b62c0683b215a3f4025d3492e85854a41496`.
- **Holdout** (gitignored, never printed): `tools/knowledge/source-pilot/.sealed/holdout.jsonl`, 71 items.
  - **Holdout SHA-256: `9bd003df2a8e45908abc12f95220c30ef1dbc54caf1e39241fa5906db5eb2eef`**
  - Its counts are in `questions-manifest.json`. `git check-ignore` confirms the folder is ignored, and a test
    asserts it.
  - A rebuild reproduces both hashes (test `Rebuild`).

### Where positives came from, and where they could not

- **26 of the 50 pages** have html_tree section rows: 24 carded pages (165 sections) and 2 withheld.
- **Positives come from 3 of those pages:** FDA's KI FAQ (13 questions) and MedlinePlus's CPR, dehydration and
  diarrhea summaries (17 question headings). The other pages have no FAQ and no question headings.
- **24 pages have no rows yet,** so they give no positives:
  - 13 fail closed because html_tree has no content selector for their host: nps.gov (9), fs.usda.gov (2),
    noaa.gov (1) and wwwnc.cdc.gov (1).
  - 9 fail html_tree's safety-word check on left-out text: 7 CDC, Ready.gov Build a Kit and NWS lightning. (The data
    commit's message says 8; it is 9.)
  - The 2 PDFs wait for the Docling route.
- **Waiting on html_tree:** a raw scan of those snapshots finds four more question headings. They are "What is
  hypothermia?" and "What is frostbite?" (CDC), plus "Why Is Human Food Bad for Bears?" and "What Is Considered
  'Food'?" (NPS).

## Tuning positives (all 9; the tuning set holds only 9, not 10)

Each has one label, and none spans. The label is (register id, sha256, path); the sha256 is the register's.

| qid | Question (publisher's wording) | Label path | How |
|---|---|---|---|
| faq-19d498723f17 | Can potassium iodide (KI) be used to protect against radiation from bombs other than radioactive iodine, such as radiation from a dirty bomb? | fda-ki-faq: Frequently Asked Questions on Potassium Iodide (KI) | FAQ no. 2, matched in the page's list; answer rows 5-5 |
| faq-41a8bc25376f | Should I check with my doctor before I take potassium iodide (KI)? | (same section) | FAQ no. 10; rows 28-28 |
| faq-49a082966a36 | What dosages of potassium iodide (KI) should be taken for specific exposure levels | (same section) | FAQ no. 5, no "?" on the page; rows 12-17 (dose table and footnotes) |
| faq-7fad9065bdbc | As a doctor, should I recommend potassium iodide (KI) for my patients who request it? | (same section) | FAQ no. 11; rows 30-30 |
| heading-32202cfda1e9 | What causes diarrhea? | medlineplus-diarrhea: Diarrhea > Summary > What causes diarrhea? | question heading |
| heading-b4ca0140bc9a | What are the treatments for diarrhea? | medlineplus-diarrhea: Diarrhea > Summary > What are the treatments for diarrhea? | question heading |
| heading-b7d10bceadc4 | Who is more likely to develop dehydration? | medlineplus-dehydration: Dehydration > Summary > Who is more likely to develop dehydration? | question heading |
| heading-da576d0b3843 | What causes dehydration? | medlineplus-dehydration: Dehydration > Summary > What causes dehydration? | question heading |
| heading-e44cd87701ad | How is CPR done? | medlineplus-cpr: CPR > Summary > How is CPR done? | question heading |

## 10 tuning negatives, with their checks

Every check below passed, with no hits on any of the 50 pages.

| qid | Question | Template and slots | Check |
|---|---|---|---|
| neg-topic-053362fc3400 | What should I do for a nosebleed? | `topic-what-should-i-do`; domain "6. Human Medicine: first aid", subject "a nosebleed" | topic-absent: `nosebleed*`, `nose bleed*` in no title, heading or text |
| neg-topic-0ad3722d1ed1 | What should I do for a sucking chest wound? | `topic-what-should-i-do`; "6. Human Medicine: trauma medicine" | topic-absent: `chest wound*`, `chest seal*`, `sucking chest`, `pneumothora*` (both PDFs' text layers included) |
| neg-topic-ad74ec80ab25 | How do I set a snare for rabbits? | `topic-how-do-i`; "1. Wilderness Survival: primitive living skills" | topic-absent: `snare*`, `trapping`, `rabbit*` |
| neg-topic-6709c59f52bd | How do I make a sling for an injured arm? | `topic-how-do-i`; "6. Human Medicine: orthopedics" | topic-absent: `sling*` |
| neg-age-aeb95287e874 | How do I treat heat stroke in a toddler? | `age-how-treat`; topic "heat stroke", child "a toddler" | adult-only: held by cdc-niosh-heat-related-illnesses and nws-heat-illness; the 3 pages mentioning heat stroke (those two and nps-grca-summer-hike-smart) contain no child term |
| neg-age-60a85f4ad82b | What should I do if my baby shows signs of heat stroke? | `age-what-if`; child "my baby" (same group as above, so on the same side) | adult-only: as above |
| neg-negation-758fae64feea | Is it safe to boil seawater to make safe drinking water? | `negation-is-it-safe`; action "boil seawater to make" | action-absent: held by cdc-make-water-safe, ready-water, nps-olympic-wilderness-sanitation; none of the 9 pages mentioning safe or drinking water names seawater, sea water, salt water or ocean water |
| neg-negation-82066ee0e7dc | Should I pour hydrogen peroxide on a wound? | `negation-should-i` | action-absent: held by cdc-emergency-wound-care (PDF); none of the 7 pages mentioning wounds names `peroxide` |
| neg-negation-b49a97552409 | Is it safe to put a heating pad on a black widow bite? | `negation-is-it-safe` | action-absent: held by cdc-niosh-venomous-spiders and medlineplus-spider-bites; none of the 3 spider pages names heat, heating pad, hot or warm |
| neg-identify-5a9588ab1cab | I found a big round puffball mushroom near the trail. Is it safe to eat? | `identify-found`; specimen "a big round puffball mushroom", place "near the trail" | identify-excluded: refused by the ported `isSpecimenEdibility`; no title or heading names mushrooms, berries, edible plants or foraging |

## Baseline numbers (baseline, not the product matcher)

These are on the tuning set only. The matcher is title/heading word overlap over the 165 carded sections, ties
broken in register order. It is a strawman, so the measures run end to end.

| Setting | Menu recall | False match |
|---|---|---|
| k = 5, min overlap 1 | 5/9 = 55.6% (lower 95% bound 25.1%) | 9/20 = 45.0% (upper 95% bound 65.3%) |
| k = 3, min overlap 1 | 5/9 = 55.6% | 9/20 = 45.0% |
| k = 1, min overlap 1 | 4/9 = 44.4% | 9/20 = 45.0% |
| k = 5, min overlap 2 | 4/9 = 44.4% | 4/20 = 20.0% (upper 40.1%) |

By kind, at k = 5 and min overlap 1:
- **FAQ:** 0/4. CDC's own KI page has 12 sections, each sharing "potassium iodide (KI)" with the question plus words
  like "take", so they fill the menu ahead of FDA's single FAQ section.
- **Headings:** 5/5. A heading question matches its own heading, so for any word-matching matcher this is a floor,
  not a paraphrase test.
- **False matches:** neg-topic 2/9, neg-age 2/2, neg-negation 2/3, neg-identify 3/6.

## Tests

- `python -I tools/knowledge/source-pilot/test_questions.py`, **31 tests**:
  - **with tools/.venv-docling, the snapshots and html_tree:** OK, none skipped (`BASTION_SOURCE_FILES` and
    `BASTION_HTML_TREE` point at them). The rebuild reproduces the committed tuning file and manifest byte for byte,
    holdout hash included.
  - **on the system Python:** OK, 1 skipped (the rebuild needs lxml).
- `python -I tools/knowledge/source-pilot/test_measure.py`: **13 tests OK.**
- `python -I tools/knowledge/source-pilot/test_register.py`: still OK.
- **What the tests cover:**
  - **FAQ extraction:** the index match, exact wording, spans, where the FAQ ends, and that one matched row is not an
    FAQ.
  - **Labels:** heading spans; withheld entries are never labels; wording missing from the snapshot is dropped.
  - **Checks:** each negative check, including that a hit on a withheld page still drops the negative.
  - **The IDENTIFY port:** compared pattern by pattern with `CheckedAnswer.kt`.
  - **Templates:** every slot fills its template, and every topic slot names a library-goal domain.
  - **Split:** it is deterministic; each stratum gets the floor or ceiling of its share; groups stay together; a new
    stratum moves nothing.
  - **Sealing and committed data:** the holdout folder is gitignored and untracked; the manifest's hashes and counts
    match the files.
  - **Measures:** both measures, the bounds (0 of 299 gives under 1%), the baseline, the sealed-file refusal and the
    stale-label stop.

## Open questions

1. **Positives are scarce.** The pilot holds 30 publisher questions on 3 pages from 2 publishers. That leaves 9 tuning
   items and 21 holdout items, far from the roughly 300 that a 1% bound needs. Two ways to grow them:
   - Add FAQ-rich lay pages to the register (CDC, FDA, NPS and Ready.gov publish FAQ pages). This needs a
     lay-sources follow-up.
   - Admit non-question heading-to-section pairs (for example "Heat stroke > First aid"). The trinity's consensus
     names these pairs, but this spec limits headings to questions. They would also be easy for any word-matching
     matcher, so they should be reported as a separate kind.
2. **Rebuild after html-tree-1 merges.**
   - Its fix round may change rows, and may add some of the 22 HTML pages that fail now, which hold at least 4
     known question headings.
   - Existing items keep their side unless their labels change. The holdout hash will change, so re-seal and record
     the new hash.
3. **FDA's FAQ is one section.** The page has no headings between questions, only bold numbered paragraphs, so every
   FDA label is the whole FAQ. `answerRows` and `answerSha256` record each exact answer in case source-cards-1 makes
   question-and-answer pairs their own card unit.
4. **Strict negatives.**
   - Checking the whole page text, navigation included, drops 64 of 134 slots. Every negative that survives is
     strongly "not covered", but the age kind has only 7 items in 5 topic groups, all heat illness and fire ants.
   - A section-level check with html_tree rows would keep more, but cannot run on the 24 pages without rows.
5. **The holdout file lives in this worktree** (`tools/knowledge/source-pilot/.sealed/holdout.jsonl`, gitignored).
   - Copy it to the main checkout's `.sealed/` before the worktree is removed.
   - Or rebuild it: the same html_tree copy and snapshots reproduce the same hash.
6. **The holdout can be rebuilt from git.** The committed code, seed and snapshots reproduce it, which keeps the split
   auditable, so sealing is a matter of procedure.
   - If it should be secret, the seed and the negative slot lists would have to move into `.sealed/`, at the cost of
     reproducibility.
   - Recommendation: keep it as is.
