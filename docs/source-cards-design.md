# Source cards: the publisher's own words, chosen by the user

Status: **design, the route for card content** (owner 2026-12-06: "No one is going to spend their time for free to
review and I'm not going to pay anyone. Find a better solution"). Method checked by the trinity on 12-06
(`docs/kb-research/source-cards-trinity/consensus.md`; all three said ADOPT WITH CHANGES, and those changes are
folded in here). Nothing here is built yet.

## Why

Written cards do not scale, and they cannot be checked:
- Each written card is a short rewrite in our own words, and the adopted method needs clinicians and lay testers to
  check it. Neither is available unpaid.
- AI reviewers cannot stand in for them. The best one found 37 of 48 planted errors, and it flagged 19 of 20 clean
  cards as defective.

So **BASTION stops writing card text** rather than ship unreviewed text of its own. Owner (12-06): "We are not giving
advice we're providing information." A source card is information in the strict sense: one whole section of an
official publication, unchanged, with its source, edition and page. The publisher already reviewed those words.

## Standard methods this follows

- **Extractive over abstractive.** Rewriting adds statements that are not in the source (Maynez et al., ACL 2020).
  Our own blind reviews put model-written answers at 49 to 61% wrong.
- **Publisher units, reused whole** (DITA/S1000D). Warnings, cautions and notes travel with their unit.
- **Curated, dated, attributed reference.** This follows MedlinePlus's practice of selecting authoritative resources,
  and DISCERN-style provenance (source, date, audience).
- **The library method** (`docs/library-method.md`): current sources, the publisher's own structure, and the
  original page shown on the phone.

## What a source card is

- **The text:** one publisher unit, word for word. That is a leaf section, or a whole list or table with its heading.
  It also carries its **inherited context**: every WARNING, CAUTION, DANGER or NOTE, contraindication, age limit and
  prerequisite stated at its parent or chapter level, and its footnotes. Nothing is cut, reordered or added. There is
  no word limit: a long unit shows in full.
- **Its source:** publisher, document, edition date, printed page, audience, and when the source was last checked
  as current. All of it comes from the source register and the section tree.
- **Its questions (`asks`):** question wordings written on the PC by models. They are used only to put the card in
  the candidate list. They are never shown as content and never certify anything.

## On the phone: the user chooses

**BASTION never shows one card as the answer.** A question gets a short list of candidate cards. Each entry shows
title, source, audience, edition date and "current as of". The user opens the one that fits. If nothing fits, the
phone says "No matching source found" and shows the library search results.

**Plain search, one list (owner 12-07: "just cut them up and use exactly what is there"; trinity 12-07,
`docs/kb-research/search-list-trinity-2026-12-07/`: one list, not two, with an abstention floor and "Not mentioned: …"
on each entry, measured against the negatives before the phone is built).** The first draft below proposed two lists
("Matches" plus "Sections that may help"); the trinity changed it to one list, strict hits first. Draft: plain word search (BM25 over each card's heading path and
text, no model) over the same cut sections, at most 5, shown unchanged and labelled as search results, not answers.
No AI finds or writes anything on this path. Why: questions in everyday words rarely use the publisher's words, and no
change to the strict rule kept it safe (`asks-1`, `matcher-2` reports). Measured on the PC, tuning set, sections that
have a card: the right section is in the search top 5 for 131 of 158 everyday-worded questions (top 1: 86); the strict
list finds 4. Publisher wording: strict 79/79. The strict list keeps its measured bars; the search list is measured as
search (recall@5), like the library search.

An opened card shows a banner: "From <publisher>, <document>, <edition>, page <n>. The publisher's text, unchanged."
"Open the page" shows the original PDF page with the section highlighted (`page-view-1`). If the edition is past its
recheck date, a banner says so.

Dates (Claude 12-07, after `lay-sources-1`: 32 of 50 pages printed a "last reviewed" date over a year old while the
publisher still served them as its current page): a source shows "Checked current <retrieved>", the day we confirmed
the publisher still serves it, and "Publisher last reviewed <date>" when the page prints one. `recheckBy` is
`retrieved` plus 12 months; past it, the banner reads "Not checked as current since <retrieved>". An old printed
review date alone does not make a page outdated: conflicts between sources are decided by the currency rules, and a
source flagged in the register (for example `conflicts-with-newer-source`) gives no cards.

Why a list (trinity 2/3, the top change for both Gemini and GPT): a faithful excerpt can still be the wrong one for
the situation, and no unpaid method can certify an automatic pick. A list the user picks from never claims to be the
answer. That keeps the owner's rule: never show a wrong answer.

## Gates (code, fail-closed; any failure means no card)

| Gate | Check |
|---|---|
| Verbatim | Built from the section tree, never typed. The text equals the section's text, and the file's SHA-256 matches the register. |
| Parse check | The section's text, reading order and table cells agree with an independent extraction of the PDF's text layer. A document that fails is shown only as its original pages, never as cards. Equality with the parser's own output only shows the text was copied correctly, not that the parse was right. |
| Whole | No row of the unit missing or out of order; lists and tables complete; inherited context and footnotes present. |
| Stands alone | No reference outside the unit ("see paragraph 4-21", "the steps above", "Table 3-2") unless its target is included. A figure reference opens the page. |
| Current | Only `current` sections (or `only-source` with its label). Never historic, outdated, superseded, or unchecked OCR. |
| Audience | Medical topics: lay-audience sources only; trained-responder, military and clinician material stays in the library search, labelled. Non-medical topics (fire, shelter, navigation, signalling): trained or military sources are allowed, labelled "Written for soldiers" (or the stated audience) and listed after lay sources. |
| Rights | The register records redistribution rights and required attribution per item, including third-party material inside government documents. Unknown rights mean no card. |

**Planted-defect test:** every gate must catch 100% of its planted defects. The planted classes are:
- a changed word or number;
- a dropped row or warning;
- a dropped inherited warning;
- rows out of order;
- a truncated table;
- parse corruption (shifted table cells, a lost footnote, a merged column);
- a dangling cross-reference;
- a historic label;
- OCR text;
- the wrong audience;
- unknown rights.

These are code checks, so a miss is a bug to fix.

## Measuring the list without human labels (trinity 2/3)

Model labels cannot certify relevance: three model families can share the same errors, so a bound on their labels
measures how often they agree, not whether they are right. Instead:
- **Positives come from the publishers:** their own FAQ questions, and heading-to-section pairs. The publisher wrote
  both sides.
- **Negatives are true by construction:** topics the library does not hold, the wrong age group (a child's question
  where only adult guidance exists), and negated questions.
- **Two measures:**
  - **menu recall:** how often the right card is in the list;
  - **false matches:** how often a question with no answer in the library gets any card at all.

  Both are measured on a sealed holdout.
- **Models only widen the list** (more asks, more candidates), never certify it.

## What can still go wrong, and the control

| Hazard | Control |
|---|---|
| A faithful excerpt for the wrong situation (age, equipment, setting) | The user chooses from a list that shows audience and source. Lay sources only by default. Hard negatives in the holdout. |
| The right card is missing from the list | Menu recall is measured. The library search is always one tap away. |
| Parse corruption | The parse check gate. Otherwise only the original page is shown. |
| A dropped warning or condition | Inherited context is required by the Whole gate and planted in the test. |
| Old advice | Currency rules, the "current as of" date and a recheck banner. Known conflicts are shown side by side with each source's scope. |
| The publisher's text is itself wrong | Not ours to fix. The banner names whose text it is and when it was published. |

## Without any reviewers

This is how a reference library works. Kiwix ships WikiMed, and nobody at Kiwix reviews each article. The publisher
answers for the words, and the library answers for the shelf. BASTION adds code checks on the card and measured
recall on the list.

- **We write no medical text.** The rule "without a clinician, no medical card ships" stays true: no card in our own
  words reaches anyone.
- **Feedback is welcome, never required.** The review sites closed on 12-06 because they showed the written cards
  (owner: "Offline, hold post"). The GitHub issue form takes reports.
- **No agreement badges, no summaries, no triage, no personalized advice** (trinity).

## What happens to existing work

- **The 55 written cards** are rebuilt as source cards from the sections they already quote, then retired. They stay
  in the repo, unshipped.
- **Radio** (3/3: never truncate): a card goes over the radio only if the whole unit fits in one message, counting
  attribution and inherited context, within `MeshBridge.MAX_BYTES`. Almost nothing will fit.
  - **The asker picks:** the radio sends its existing menu of card titles, and the asker chooses by sending a title
    back.
  - **If the card does not fit:** the reply is the fixed "Not available by radio" notice.
- **Guided flows** (`guide/`) get the same treatment, in a separate design: steps are built only from publisher units.

## Phases

1. **P0:** decided (owner 12-06). No reviewers are assumed; source cards are the route; the method is the trinity's.
2. **P1:**
   - pick 20 to 50 current lay publications (CDC, FEMA, WHO and similar), preferring publisher-native HTML or XML
     where it exists;
   - fill in the register: rights, audience, last check and recheck date.
3. **P2:** the builder with all gates, the parse check, and the planted-defect test (`source-cards-1`).
4. **P3:**
   - question sets from publisher FAQs and headings, plus hard negatives;
   - a sealed holdout;
   - menu recall and false matches, measured on the PC.
5. **P4:** on the phone, the candidate list, the page view (`page-view-1`), the no-match state and the banners, all
   tested in airplane mode.
6. **P5:** rebuild the 55 written cards as source cards, then grow the pilot across subjects.
