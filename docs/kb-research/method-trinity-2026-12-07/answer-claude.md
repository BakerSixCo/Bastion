# Claude's answer (sealed before Gemini and GPT were asked), 2026-12-07

## 1. Verdict per axis

- **Accuracy: agree, with three gaps.** Verbatim units, two independent parses, fail-closed gates and plants at 100%
  are the right core. Gaps:
  - a wrong card ranked first in the list;
  - shared configuration (selectors, drop rules, the medical term list) that no independent check sees;
  - a holdout that may be too small for the 1% claim.
- **Efficiency: change.** Too much runs that the pilot does not need. Audience coding, the full-library conversion and
  PDF heading trees are scale-up work, yet they compete for attention and review with the pilot's critical path.
- **Tokens: change.** Seven Opus-class agents is more than needed. Mechanical work (question extraction, register
  bookkeeping, coding runs) can use a smaller model or plain code. Long agent contexts are reused through fix rounds,
  which is good. A GPT review of every branch duplicates Claude's review.
- **Speed: change.** An HTML-only pilot can be measured in about 2–3 days, not 1.5–2 weeks.

## 2. Critical path

Pilot = public HTML pages only:
1. html rows;
2. card builder HTML path;
3. asks;
4. matcher;
5. tuning;
6. one holdout run.

PDFs are phase 2. Do not tie the pilot to 95% exact heading detection. For PDFs the established order is: the PDF's
own outline (bookmarks), then the printed table of contents, then layout headers, each cross-checked. Where none
agree, fall back to page-level cards (a whole page, verbatim, with its printed page number), which the Whole and
Stands-alone gates already handle. "95% exact on every heading" is the wrong gate. The gate that matters is "no unit
is cut mid-section or merged across sections". Measure that directly, by whether unit boundaries agree with the
outline or table of contents.

## 3. Tokens

- **Plain code:** FAQ and heading extraction, negative templates and their checks, register checks, the matcher's
  shortlist.
- **Local NPU models:** asks drafting (paraphrases of the publisher's own headings and FAQs), many per card. Gemini only
  adds diversity on a sample.
- **Opus-class:** design-heavy builds and safety-gate code (card builder, html parser, heading method) and the final
  review.
- **Smaller model:** question-set assembly, audience adjudication, the phone UI port.
- **GPT:** one blind review of the two gate modules (`source_cards.py`, `html_tree.py`) only. That costs a few percent
  of the 22%, not each branch.

## 4. Accuracy gaps and cheapest fixes

1. **List order.** Measure "the right section is first" and "a wrong-subject card is ranked above the right one", not
   only recall@5. Show the subject words that matched on each entry.
2. **Shared config.** Keep the dropped-text safety-word rule. Add a periodic diff of each site's selector output
   against the full visible page text. Audit 30 sections that the medical term list cleared.
3. **Holdout size.** Publisher FAQs on 50 pages may give fewer than 300 automatic matches. Count before claiming the
   bound. If short, report the observed rate ("0 of N") and grow negatives from templates. Never call a small sample
   certified.
4. **Asks contamination.** Whoever writes asks must never see the holdout. Generate asks from card text and the tuning
   set only, and log that.
5. **Partial coverage.** A partly covered topic shows the card plus "this source does not cover X" when the gap is
   known. Otherwise the user may assume the card is complete.

## 5. Now or later

- **Audience coding:** it runs on the Google subscription, so let it finish, but defer Opus adjudication until the
  pilot passes.
- **Full-library conversion:** keep the GPU busy (it is free), with card-usable documents first, as now.

## 6. Top 5 changes, by impact

1. **HTML-only pilot, PDFs as phase 2.** Time: about −1 week. Tokens: fewer. Accuracy: the same or better (simpler
   structure).
2. **Start asks plus the matcher now, against the tuning set,** in parallel with the builder fixes. Time: −2 days.
3. **Replace "95% exact headings" with a boundary-correctness gate plus an outline/TOC-first method and page-level
   fallback.** Unlocks PDFs in days, not weeks. Accuracy: stronger, because it measures what matters.
4. **Smaller models for mechanical agents; GPT only on the two gate modules.** Tokens: roughly −40%. Accuracy:
   neutral.
5. **Add first-rank and wrong-above-right measures, and count holdout size before claiming the 1% bound.** Accuracy:
   honest claims. Tokens: negligible.
