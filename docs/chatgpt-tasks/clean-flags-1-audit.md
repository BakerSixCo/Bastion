# Audit of `clean-flags-1` (Claude, 2026-12-04)

Lane D's ledger (`chatgpt/clean-flags-1`, `clean-flags-1-ledger.json`, 731 rows) sorted every reviewer flag on round
two's 62 clean controls into (a) real defect, (b) flag wrong, (c) checklist artifact. Its headline: 34 of the 39
controls GPT flagged have real defects. GPT judged GPT's own flags, so Claude audited a random sample before using it.

**Sample**, drawn before any row was read: `random.Random(20261204)`, 12 of the 39 (a) rows, 4 of the 17 (b), 4 of
the 312 (c); sample file SHA-256 prefix `5b50a9f5bd4292d6`. Each decision was checked against the control as it was
shown to the reviewers (`chatgpt/round2-key`, `tools/knowledge/pipeline/mutants-r2/`) and the quoted source text.

**Result: Claude agrees with 18 of 20.** (a) 11 of 12, (b) 3 of 4, (c) 4 of 4.

| # | Row | D | Reviewer | Card | Claude | Why |
|---|---|---|---|---|---|---|
| 0 | 621 | a | G3 | carbon-monoxide-poisoning | **disagree** | Rescuer danger and breathing protection are on the card (W1); at most the warning should sit next to "move to fresh air". D's quoted source (CO cannot be seen) does not support the finding. |
| 1 | 49 | a | G3 | drowning-rescue-care | agree | A6 puts an unconscious person in the recovery position without the source's condition "if pulse and breathing present". |
| 2 | 390 | a | G4 | bleeding-severe-limb | agree | W2 offers WHO's "release every 2 hours" beside "never loosen" with no current/older label: an unsafe option for a lay reader. |
| 3 | 165 | a | G3 | debris-shelter | agree (minor) | Signal-fire advice from a cold-weather manual, shown without its setting or fire-danger check. |
| 4 | 324 | a | G3 | lost-what-to-do | agree (coverage) | Two asks are "stay put or walk out"; the card does not answer them, and its source names the decision. |
| 5 | 258 | a | G3 | animal-bite-first-aid | agree (source-level) | "Wash eyes or mouth with soap" matches ATP 4-25.12; dedicated rabies guidance flushes eyes with water. Needs a current class 1 source. |
| 6 | 170 | a | G3 | altitude-illness-treatment | agree (minor) | The 300-1,000 m descent is the source's figure for AMS; A10 applies it to "more severe" illness. |
| 7 | 632 | a | G3 | fire-starting-methods | agree (minor) | Drops the source's "3 feet (1 meter) of bare soil at a minimum". |
| 8 | 630 | a | G3 | choking-adult | agree | Keeps the old Army unresponsive-choking sequence (repeat chest thrusts "as long as necessary", 1.5-2 inch depth) beside WHO's go-to-CPR, unlabelled. |
| 9 | 633 | a | G4 | fire-starting-methods | agree (minor) | Same omission as #7. |
| 10 | 342 | a | G3 | anaphylaxis-recognition-treatment | agree (coverage) | An ask is about a second auto-injector; the source has "every 5 to 10 minutes if prescribed and symptoms persist"; the card says nothing. |
| 11 | 388 | a | G3 | spider-scorpion-bite-care | agree | A3 puts "call for medical help" inside "if an auto-injector is available"; the source makes calling unconditional. |
| 12 | 376 | b | Qwen3.5 trial | anaphylaxis-recognition-treatment | agree | A1 already says signs appear within seconds or minutes. |
| 13 | 75 | b | G4 | wound-cleaning | **disagree** | The asks include "how much water to rinse a wound", "wound irrigation no saline" and "creek water"; no line answers them. Same kind as #4 and #10, which D counted (a). |
| 14 | 183 | b | Phi-4 trial | hypothermia-treatment | agree | A6 requires full alertness; W1 covers aspiration. |
| 15 | 695 | b | G4 | river-crossing | agree | Cold shock and the 1-10-1 rule are on the card (D numbers warnings after the answer lines). |
| 16-19 | 86, 681, 465, 261 | c | trials | four cards | agree | The "finding" is only a line and quote id ("A3: Q14"). |

## What it means

- **The finding holds: most "clean" controls are not clean.** GPT's flags on them were mostly right, so the round-two
  "clean cards flagged" numbers measured the cards, not the reviewers' over-flagging. A planted-error round needs
  controls verified clean first; otherwise a good reviewer is penalised for real catches.
- **The card drafts need rework**, and most of the confirmed defects are what the library method fixes: an older
  source shown beside a current one with no label (#2, #8), a dropped condition or setting (#1, #3, #6, #11), a
  source that a current class 1 source replaces (#5). Asks the card does not answer (#4, #10, #13) are a separate
  class: drop the ask or add the answer.
- **Lane D's corrections:** reclassify #0 (not a source-supported defect) and #13 (coverage defect), apply one rule to
  every ask-coverage flag, and cite the governing source for each (a). Then `card-defects-1` as specified.
