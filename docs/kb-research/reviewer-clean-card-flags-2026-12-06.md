# Why every reviewer flags the clean cards (2026-12-06)

Data: the 20 unchanged control cards in the released round-two reviewer trial (seed 20261202), with the flags from
Gemini 4 Neon (agy, AI Ultra), Phi-4 and Qwen3.5-9B, plus the round-two card-level flags from GPT (G3) and Qwen2.5-14B
(G4). Round three is still sealed; none of its data was opened.

Method:
- Counts by code (`scratchpad ctl/extract.py`).
- Gemini's 307 flags each sorted into one class by a Claude Sonnet judge (two halves, run blind to each other). There
  was one judge per flag, so these labels are **not yet adjudicated**; see fix 3.

## What the flags are

| Class | Gemini flags | Meaning |
|---|---|---|
| DETAIL | 169 (55%) | True, but the source says more than the card, and the extra would not change what the reader does |
| COVERED | 60 (20%) | Another line of the same card already says it |
| RATIONALE | 40 (13%) | The step is correct; the flag only asks for the reason |
| OUT_OF_SCOPE | 11 (4%) | Clinician or hospital content, or another population or setting |
| WRONG | 5 (2%) | Misreads the card or the quote |
| **MATERIAL** | **22 (7%)** | A real gap: following the card as written could go wrong |

The 22 material flags reduce to about 10 distinct gaps on 8 of the 20 cards.

The two local models are worse in a different way. Most of their flags cite a quote that is not one the line relies on
(Phi-4: 117 of 179; Qwen3.5-9B: 229 of 471). The checklist already forbids this: "do not infer a defect ... from a
contextually independent passage." Gemini did it in 26 of 222.

## Causes

1. **No materiality test.** The checklist asks for "concrete missing condition/warning" and says "check qualifiers,
   ages, weights...". It never asks whether the omission would change what the reader does. Every sentence of a quote
   therefore reads as required, which produces 75% of the flags (DETAIL + COVERED).
2. **Requests for reasons.** "Concrete missing warning" is read as "the card does not say why". Only 4 of 70
   line-warning flags were material.
3. **Duplicates.** Most line flags are repeated in the whole-card slot: 85 whole-card flags, 8 of them material.
4. **The gate turns any flag into a send-back.** One DETAIL flag fails a card just as a wrong dose does.
5. **Some "clean" controls are not clean.** 8 of 20 controls have a real gap that the judge confirmed, and GPT G3
   independently flagged several of the same ones. A reviewer that flags those is right, but the score counts it as a
   false flag. The planted-error key assumes the originals are correct, and they are not.

Examples of the real gaps:
- snakebite: no "no NSAIDs" line; the current card now has one;
- tourniquet: over a holster or bulky pocket;
- tourniquet: covered by blankets, which hides re-checks;
- anaphylaxis: no repeat-dose guidance;
- lost: no stay-put versus move rule;
- CO: people without signs are not told to leave;
- campfire: no clearance distance;
- splinting: "if pulse is good, do not straighten" implies the opposite when there is no pulse.

A keyword check of today's cards suggests at least the tourniquet, anaphylaxis and lost gaps are still open.

## Fix (standard practice: severity-graded review findings + adjudicated gold labels)

1. **Severity in the checklist (pipeline v-next).** Each finding states the consequence ("a reader following this
   would ...") and a grade: material or minor. Only material findings send a card back; minor ones go to the drafter
   as notes. This follows severity classes in work-product reviews (ISO/IEC 20246) and critical/major/minor audit
   findings.
2. **One place per finding.** The whole-card slot is only for gaps not tied to a line.
3. **Adjudicated controls.** Two independent judges from different families than the reviewer under test, with
   disagreements settled by expert review, label every control as clean or as having a natural defect. A natural
   defect a reviewer finds counts as a catch, not a false flag. Report agreement (Cohen's kappa).
4. **Send the confirmed gaps back to draft** through the normal card pipeline. No card text is written here.
5. **Re-run the trials** (Gemini 4 Neon, GPT, Phi-4) on v-next before round three. Changing the checklist restarts the
   "two consecutive rounds with frozen gates" count; no round has passed yet, so nothing is lost.

## Advice from Gemini and GPT (asked independently, 12-06), and what changed

At the owner's request, the same neutral brief went to Gemini 4 Neon (agy) and to GPT (Codex): the data above, v1,
lane D's v2 draft and the five fixes. Neither saw the other's answer. Both called the plan sound. They agreed on these
changes, and all of them were adopted (`tasks/checklist-v3-1.md`):

- **Forced severity.** Some defect types can never be graded minor (wrong value, age or weight band,
  contraindication, setting, historic, order, citation). A planted error graded minor counts as a miss, and the
  downgrade rate is tracked.
- **Located scoring.** Score located catches, not card-level flags. Split each miss into undetected, wrong location,
  graded minor or invalid output, and list every catch that a newer version loses.
- **Structural blind spots.** Add a per-line quote-support field, which targets unrelated-quote (0/4), and an order
  check across all lines, not only adjacent ones, which targets wrong-order (1/4).
- **Blind control labels.** Judges see the cards blind to reviewer outputs and mutation labels. The false-flag rate is
  computed on adjudicated-clean controls only. Repaired cards are verified again before they serve as controls. Report
  Cohen's kappa with class counts and Gwet's AC1, because the defect rate is about 40%.
- **Round three.** Do not rebuild it: score it under the frozen version, with its controls adjudicated blind.
- **Two-family gate.** Measure the gate as deployed: catch and false flags for the two families together.
- **Separate effects.** Measure a v2-prompt-only arm so the prompt and the severity schema are not confounded.
- **More clean controls.** The next fresh round needs at least 100 adjudicated-clean controls (Gemini).

Where they differed: Gemini called the 100%-per-class bar brittle and suggested tiered bars with lower confidence
bounds. GPT said to keep 100% and report what it establishes: 60/60 means at most 4.9% misses at 95%. The bar is the
owner's rule (11-30) and zero-acceptance sampling is the standard plan for critical defects, so it stays, and Wilson
bounds are added to every report.

Answers: `scratchpad ctl/advice-gemini.md`, `ctl/advice-gpt.md` (session scratch); the brief is `ctl/advice-brief.txt`.
