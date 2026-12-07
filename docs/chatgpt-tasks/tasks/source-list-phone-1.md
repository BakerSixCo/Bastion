---
id: source-list-phone-1
lane: A
status: parked  # Claude is building this on claude/source-list-phone-1 (owner 12-07: "as quickly and as accurately as possible")
order: 2
branch: claude/source-list-phone-1
updated: 2026-12-07 06:55
---

# source-list-phone-1: Ask shows a list of source cards and the user picks (owner 12-06, trinity 2/3)

After `page-view-1`. Design: `docs/source-cards-design.md`, section "On the phone: the user chooses". **BASTION never
shows one card as the answer.**

Branch from `origin/claude/hello-e9r4rq`. Build against the card format in `source-cards-1`'s spec, using **test
fixtures only**. No real source card ships until the pilot passes its measures. Put the feature behind a debug
switch, like the other unreleased paths.

## Build

**Candidates.** A question gets up to 5 candidate cards, chosen by the existing shortlist and subject check
(`CardRouter.candidates`, applied to the cards' `asks`). Nothing is opened automatically, even when only one candidate
is left.

**Each entry** shows:
- the title;
- the publisher;
- the audience ("For the public", "Written for soldiers");
- the edition date;
- "Current as of <lastReviewed>".

**An opened card** shows:
- every row verbatim (lists and tables whole) and its inherited context, in a visually separate block labelled with
  its own heading path;
- the banner "From <publisher>, <document>, <edition>, page <n>. The publisher's text, unchanged.";
- "Open the page" (`page-view-1` for PDFs; for HTML sources, the saved snapshot's text with its headings).

**States:**
- **No candidates:** "No matching source found", with the library search results under it.
- **Past `recheckBy`:** a banner on the list entry and on the card: "Not checked as current since <date>".
- **Airplane mode:** everything works.

## Tests

- JVM tests:
  - no candidate is ever auto-opened;
  - the no-match state;
  - the stale banner, around its date boundary;
  - a non-lay medical fixture is never listed.
- An instrumented UI test with 3 fixtures.
- Unchanged: `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` 14/14, and the radio responder's behaviour.

Report what was tested on the emulator. One commit per unit; never push or merge; check in with `checkin.py`.
