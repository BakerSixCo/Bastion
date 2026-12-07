# Method trinity, 2026-12-07: consensus

Owner 12-07: "Make sure trinity agrees with what our method is regarding efficiency, accuracy, tokens burned, and speed
to completion." Brief: `brief.txt`. Claude's answer was sealed first (652bd002); Gemini (gemini-4-neon-high, agy) and
GPT (Codex, high reasoning) answered blind and in parallel.

**Verdict: all three said "change" on every axis.** The core design stands: verbatim cards, fail-closed gates and
the user picking from a list. The way we were running it does not.

## 3/3: agreed

1. **The pilot is HTML-only.** It uses the 50 public pages and whatever non-medical topics they cover. PDF manuals are
   phase 2. Estimates for a measured pilot: Claude 2–3 days, Gemini ~5 days; GPT asks for a forecast from the remaining
   work.
2. **Stop chasing 95% exact heading detection.** For PDFs (phase 2), use the publisher's own structure:
   - the PDF's bookmarks and printed table of contents, reconciled against the visible headings and printed page
     numbers;
   - cards only where a section boundary is verified.
3. **Fewer Opus-class agents.** Use smaller models or plain code for plumbing (fixtures, emulator wiring, selectors,
   bookkeeping). Keep Opus for gate code, evaluation design and merge review.
4. **GPT review is targeted, never every branch.** It covers the gate code (`source_cards.py`, `html_tree.py`).
5. **Measurement needs hardening before the holdout is opened:**
   - Count, before claiming the 1% bound, whether there are enough independent trials.
   - Measure wrong or inapplicable candidates shown on positive questions, not only false matches on negatives.
   - Claude: the right card first, and no wrong card above it. GPT: count inapplicable candidates and preset a minimum
     recall@5, or an empty menu passes. Gemini: add near-miss negatives.
6. **Context completeness is the remaining accuracy gap.** The two-parser check cannot see a shared rule that drops
   real content. Account for what surrounds and is left out of each section, and reject when meaningful material is
   unresolved. Dropped-text accounting with safety words, added today, is the start.

## 2/3: majority

- **Defer audience coding of the 911 documents until after the pilot** (Gemini, GPT). Gemini: classify most of them
  by code from publisher and series metadata, with models only for leftovers. Claude would have let the coders finish.
- **Keep the PDF conversion running** as its own library deliverable (Claude; GPT "if it serves an independent library
  deliverable"). The phone's library rebuild needs it, and the GPU is free. Gemini would pause it for RAM.
- **Asks are optional.** Measure the baseline matcher (title, headings, body) first. Asks enter only if they beat it on
  the tuning set (Gemini, GPT). Claude would have started asks now.
- **Publisher questions favour publisher wording** (Gemini, GPT). Add independently written paraphrases and report
  them apart from publisher wording. Gemini also masks the matched heading during scoring.
- **Grow and stratify the negatives** (Gemini ≥500, adversarial near-misses; GPT: group splits by section and template
  family). Bounds are reported per template family.
- **Freeze before opening the holdout** (GPT; Claude's "asks writer never sees it"): corpus, sampling plan, scorer,
  threshold, build.
- **GPT also reviews the eval and holdout integrity, and the abstention behaviour** (Gemini, GPT).
- **A card whose section has skipped media, a diagram or a graphic fails closed** (Gemini: in action, treatment or
  dose sections; GPT: unresolved diagrams). Lay-sources found a tourniquet step list that exists only as a graphic.
- **Page-level fallback for PDFs** (Claude, Gemini: verified page-range cards). GPT: unverified pages stay ordinary
  library results. Decided at phase 2.

## 1/3: noted

- **Adopted, because stricter and cheap:**
  - Gemini: a wider medical term list, covering water disinfection, sanitation, foraging and chemical or
    environmental injury, failing closed on doubt.
  - Gemini: an opening-sentence reference ("these symptoms", "this step") with no antecedent in the card fails Stands
    alone.
- **Adopted:** GPT: run the frozen build in the actual app for the holdout, and check that displayed text and citations
  survive packaging.
- **Not adopted:** GPT: suppress expired cards offline. It conflicts with the 12-06 design (stale banner), which the
  owner approved. It stays a stale banner.

## Changes made (Claude, 12-07)

- **Paused:** the audience-coding agent and the PDF heading agent. Each commits its work and a short report; neither
  starts new model calls.
- **The card builder's fix round gains three fail-closed rules:**
  - skipped media or graphics in a unit;
  - unresolved opening references;
  - the wider medical term list.
- **The test-question work gains the hardening above.** Positives grow from more publisher FAQ pages, found by code.
- **No asks** until the baseline is measured.
- **GPT reviews** the gate code and the holdout protocol only, if the owner approves Codex use for reviews.
