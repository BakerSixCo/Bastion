# Search-list trinity, 2026-12-07: consensus

Owner 12-07: "Ask trinity", on the proposal to show plain word search over the verbatim cards below the strict
matches. Brief: `brief.txt`. Claude's answer was sealed first (3a2595d1). Gemini (gemini-4-neon-high, agy) and GPT
(Codex, high reasoning) answered blind and in parallel. The arithmetic quoted by the panel was checked: 4/158 = 2.5%,
154/158 empty = 97.5%, and 0 of 142 gives a one-sided 95% upper bound of 1 − 0.05^(1/142) = 2.1%.

**Verdict:** plain word search and no model are right (3/3). The two-list screen and building it on the phone now are
not (2/3).

## 3/3: agreed

1. **No model on the finding path for release.** Plain search finds 131 of 158 lay questions in the top 5 with no
   model. Gemini notes that ranking verbatim cards with embeddings is not generation, and says to test it later only if
   it beats plain search without more near misses. GPT would try a small table of unambiguous aliases behind the same
   gates.
2. **Whole cards only.** At most 5, each shown with heading path, publisher, audience, date and inherited warnings.
   No clipped snippets (Gemini: a snippet can drop a "Do NOT").
3. **Labelled as search, never as answers.** The specimen-edibility refusal and the radio restriction stay.
4. **Some minimum match before a card is listed.** Claude: a question word in the heading. Gemini: a calibrated score
   and term-coverage floor. GPT: evidence for the thing asked about and the action.
5. **Freeze before the holdout opens:** search rules, cutoffs and bars. If the frozen build fails, a fresh holdout is
   needed, never re-tuning on the opened one.

## 2/3: majority (Gemini, GPT; Claude had the other view)

- **One list, not two.** A "Matches" tier implies verified answers, which invites automation bias (Parasuraman &
  Riley), and it is empty for 97.5% of lay questions. Gemini: one ranked search list, with strict hits ranked first
  and no "verified" label. GPT: one gated list in Ask; broad search stays behind the library's own Search action.
- **The search list must abstain, and its safety is gated, not just reported.** Unthresholded search always shows
  something, which breaks the "not covered" rule and surfaces near misses (snake bite for a spider question).
  - Gemini: at most 5% of near-miss negatives get any result; no critical medical swap at rank 1; lay recall@5 at
    least 80%; recall@1 at least 50%.
  - GPT: no hazardous card at any rank; no result for high-risk uncovered questions; recall@5 at least 80%.
- **A sealed challenge set for the negatives.** Lay rewordings of the near-miss negatives, plus negation,
  wrong-audience and uncovered questions, sealed like the holdout.
- **Not on the phone yet.** First measure the search list against the negatives on the PC, set the abstention floor on
  tuning, freeze, open the holdout once, and only then build the phone screen. GPT adds a desktop replay harness and a
  clickable mockup.

## 1/3: noted

- **Adopted (stricter, cheap, no model):**
  - Gemini: each result shows which question words it lacks, for example "Not mentioned: spider" on the snake-bite
    card. This follows Hearst's *Search User Interfaces*: show query-term matches. It lets a stressed reader see a
    near miss.
- **Already owner-adopted:** GPT asks for critical-task usability testing with lay users (IEC 62366 / FDA human
  factors). The 12-06 acceptance method already has simulated-use tests with about 15 lay users. It runs at that
  milestone; it is not added here.
- **Not adopted now:**
  - GPT: keep high-risk topics out of Ask until use errors are validated. Revisit after the usability tests.

## Changes made (Claude, 12-07)

- The design changes from two lists to **one list over the verbatim cards**, with:
  - strict hits first;
  - plain search below them, with an abstention floor;
  - "Not mentioned: …" on each entry;
  - no "Matches" label.
- **Next, on the PC (tuning only):**
  1. Measure the one list against the 142 negative units.
  2. Choose the floor on tuning.
  3. Write the bars (recall@5 ≥ 80% on lay, near-miss bars) into the protocol.
  4. Have Gemini write the sealed negative rewordings.
  5. Freeze.
- **Only then:** open the holdout once and build the phone screen.
