# Source cards: the publisher's own words, at library scale

Status: **design, the route for card content** (owner 2026-12-06: "No one is going to spend their time for free to
review and I'm not going to pay anyone. Find a better solution"). Nothing here is built yet.

## Why

Written cards do not scale. Each written card is a short rewrite in our own words, so each needs a person to check
it. That is the owner's rule from 12-06: "Without a clinician, no medical card ships." The owner (12-06): "it's a
small batch, we need a tremendous more". The 55 written cards cover a sliver of the 1,709 documents already converted
to section trees (`tools/library/out/docling/`).

**No reviewers are assumed.** The card gate method adopted on 12-06 needs clinicians for every medical card, 15 lay
users for simulated use, and an expert audit sample. None of that is available unpaid, so written cards cannot ship.
The answer is to **stop writing card text**, not to ship unreviewed text of our own.

Owner (12-06): "We are not giving advice we're providing information." A source card is information in the strict
sense. It shows one section of an official publication **unchanged and whole**, with its source, edition and page.
The publisher already reviewed those words. What BASTION adds is only the choice of which section answers which
question, and that choice can be measured at scale.

## Standard methods this follows

- **Extractive over abstractive for high-stakes text.** Rewriting (abstractive summarization) adds statements that
  are not in the source. Copying the source's own sentences (extractive) does not (Maynez et al., "On Faithfulness
  and Factuality in Abstractive Summarization", ACL 2020). Our own blind reviews agree: they put model-written
  answers at 49–61% wrong, which is why answers moved to build time (the card-first architecture).
- **Reuse whole topics, never fragments.** Technical publishing practice (DITA content reuse): a topic is reused
  whole, so its conditions and warnings travel with it.
- **Risk analysis per hazard** (ISO 14971, already adopted for cards): each remaining way a source card can mislead
  is listed below with the control that covers it.
- **The library method** (`docs/library-method.md`): current sources only, a section tree from the publisher's own
  structure, and the original page shown on the phone.

## What a source card is

- **The text:** one whole unit from the section tree, word for word. A unit is a leaf section, or a whole numbered
  list or table with its heading. It also includes every WARNING, CAUTION, DANGER or NOTE block in that section and
  in its parent's lead-in. Nothing is cut out, reordered or added.
- **Its source:** the publisher, document, edition date, printed page, audience and heading path, all taken from the
  source register (`tools/kit/sources.json`) and the section tree.
- **Its questions (`asks`):** the question wordings it answers, written on the PC by models. These are the only
  words BASTION adds, and the phone never shows them as content.
- **The banner on the phone:** "From <publisher>, <document>, <edition>, page <n>. The publisher's text, unchanged.
  BASTION chose this section for your question." It also has an "Open the page" button that shows the original PDF
  page with the section highlighted, as the library method already does.

## Gates (code, fail-closed; any failure means no card)

| Gate | Check |
|---|---|
| Verbatim | Built from the section tree, never typed. The text equals the section's text after whitespace normalization, and the file's SHA-256 matches the kit. |
| Whole | The unit is complete: no gaps, all list items, the whole table with its headers, and every warning, caution or note in scope. |
| Stands alone | No reference outside the unit ("see paragraph 4-21", "the steps above", "Table 3-2") unless the referenced unit is included too and the whole still passes the length limit. A figure reference opens the page. |
| Current | Only `current` sections (or `only-source` with its label). Never `historic`, `outdated`, a superseded edition, or OCR text that has not been checked against the page image. |
| Audience | Medical source cards come only from `lay` or `trained` audience sources. Clinician-audience sections (drug doses, procedures) stay in the library search and never become a card. Trained-audience cards say so: "Written for trained medics". |
| Length | About two phone screens (300 words to start, measured). Longer sections stay in the library search. |
| Match | Each ask is judged answered by the section by two model families (neither the one that wrote the asks), plus the existing code subject check. |
| Excluded topics | The existing refusals apply: whether one particular wild plant, mushroom or berry is safe to eat is never answered (`CheckedAnswer.isSpecimenEdibility`). |

## What can still go wrong, and the control

| Hazard | Control |
|---|---|
| The right section for a different question (wrong match) | Match gate, plus the existing wrong-card bound: at most 1% wrong automatic matches at 95% confidence on a fresh sealed holdout. Close calls show a menu, as today. |
| A section that depends on text elsewhere | The Stands alone gate. Planted tests include sections with cross-references. |
| A dropped warning | Built from the tree, never cut by hand. The Whole gate checks warning blocks. |
| Old advice | Library-method currency rules. Where a current source disagrees, both are shown side by side, never decided silently. |
| A section written for professionals | The Audience gate and its label. |
| The publisher's text is itself wrong | Not ours to fix. The banner names the source and its date; a newer current source replaces it through the currency rules, and a disagreeing current source is shown beside it. |

The planted-error test is adapted for source cards: wrong-section matches, truncated units, a dropped caution, a
superseded edition and a dangling cross-reference. Every gate here is code, so it must catch **100%** of those
classes before any source card ships. Unlike the model reviewers, code gates can actually reach 100%.

## How it fits with what exists

- **Source cards replace written cards** (see "Without any reviewers" below). Matching on the phone is unchanged:
  `CardRouter`'s code shortlist, the subject check, and a menu for close calls.
- **Radio:** only a whole unit that fits one message (see below).
- **The library search is unchanged.** Source cards are pre-matched sections with measured question wordings, not
  a new search.
- **Licensing:** the kit holds only government works or material free to share. The banner gives the credit, and
  non-commercial licences stay on the build-sheet watchlist.

## Without any reviewers: what replaces people

This is how a reference library works. Kiwix ships WikiMed, and nobody at Kiwix reviews each article. The publisher
is responsible for the words, and the library is responsible for choosing the right shelf. BASTION takes the same
split, with measured checks on its part.

- **We write no medical text.** The rule "without a clinician, no medical card ships" stays true: no card in our own
  words reaches anyone. Medical topics get source cards only.
- **The publisher's review replaces ours.** Only official sources (government, military, public health) and
  free-to-share material from established publishers qualify, through the source register and its audience labels.
- **Code replaces reviewers for the card itself.** Every gate above is code, and code can be tested to 100% on
  planted defects.
- **Measurement replaces case-by-case review for the matching.** The sealed holdout is labelled by three model
  families (Claude, Gemini, GPT) for one narrow question: does this section answer this question? A question they
  disagree on is left out of the holdout and gets a menu on the phone. This is the one judgement models are already
  trusted with (`CheckedAnswer`'s answer judge). They are not trusted with medical correctness, because they are
  never asked it.
- **Agreement between independent publishers is shown.** Where the overlap map finds two current sources that say
  the same thing, the card says so ("Also in: CDC, 2024"). Where they disagree, both are shown side by side. The
  machine never picks a winner.
- **Feedback is welcome but never required.** The review sites closed on 12-06, because they showed the written cards
  (owner: "Offline, hold post"); a later version could ask lay people the easier question of whether a section
  answers a question. The GitHub issue form takes reports. A report against a source card's match removes that match
  until the eval set gains a case for it. Nothing waits for a report.

### What happens to existing work

- **The 55 written cards** are rebuilt as source cards from the sections they already quote, then retired. They stay
  in the repo, unshipped, in case reviewers ever appear.
- **Radio:** a source card goes over the radio only if its whole unit fits in one message (`MeshBridge.MAX_BYTES`).
  Otherwise the reply is the fixed "Not available by radio" notice. A cut-down version would be our own words.
- **Guided flows** (`guide/`) have the same problem and get the same treatment: steps built only from source units.
  That is a separate design.

### The honest limit

The remaining risk is the wrong section for a question. It is bounded (at most 1% wrong automatic matches at 95%
confidence on a fresh sealed holdout), close calls show a menu, and every card names its source and opens its page.
A source card is only as good as its publisher's text, and the banner says whose text it is.

## Phases

1. **P0:** decided (owner 12-06): no reviewers are assumed; source cards are the route.
2. **P1:** a builder on the PC (section tree → candidate units → gates → asks → judges), with every gate unit-tested
   and the planted test for source cards.
3. **P2:** a pilot on first aid, using the current class 1 lay and trained sources. Measure match accuracy on a
   sealed holdout, gate catch rate on planted defects, and how many units pass.
4. **P3:** scale across subjects with the lanes. This runs after `library-coverage-map-1` (Lane B, 12-07), which
   measures what the kit covers.
