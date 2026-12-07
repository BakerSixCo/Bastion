---
id: checklist-v3-1
lane: D
status: parked
order: 1
branch: chatgpt/checklist-v3-1
updated: 2026-12-06 19:45
---

# checklist-v3-1: severity-graded checklist, located scoring, blind control labels (owner 12-06: "Yes, do it")

**Parked (owner 2026-12-06): BASTION stops writing its own cards** ("I'm not going to pay anyone. Find a better solution"; `docs/source-cards-design.md`, build-sheet decision 17). This task served the written-card gate, so it is not run. Round three stays sealed.

Why: `docs/kb-research/reviewer-clean-card-flags-2026-12-06.md`.
- Gemini 4 Neon found the planted line in 37 of 48 cards, but it flagged 19 of 20 clean controls.
- 93% of those flags are not real gaps.
- Your `clean-flags-1` found real defects in 28 of 62 controls.
- Gemini and GPT were each asked how to fix this, independently. Both answers are in the same doc, and this spec
  follows what they agreed on.

Standard methods followed:
- severity-classified review findings (ISO/IEC 20246);
- gold labels from two blind annotators plus an adjudicator, with agreement statistics;
- a paired ablation (v1 vs v2 vs v3 on the same cases).

Branch `chatgpt/checklist-v3-1` from `chatgpt/checklist-v2-1`, so your v2 draft carries forward. Python only.
- Released round two only. **Round three stays sealed** (same rules as before).
- v1 stays frozen.
- Write no card text.
- One commit per unit.
- Report in `docs/chatgpt-tasks/checklist-v3-1-report.md`, committed last.
- You run no model: Claude runs every review and judge (agy, Codex) from your tools.

## 1. `hostile-checklist-v3.txt` + `hostile_review_v3.py` (decoder, fail-closed)

Start from your v2 prompt. **Object-rooted JSON output** (agy's `--json-schema` rejects array roots and tuples).
Also write `schema_for(card)`, which returns a per-card JSON Schema with every line ID as a required key.
- **Findings.** Each finding is `{at: [A/W ids] or ["card"], type, evidence: {q, excerpt}, consequence, severity}`.
  - `type` is one of: wrong-value, population-band, contraindication, qualifier, historic, setting, missing-step,
    neighboring-treatment, order, warning, citation, other.
  - `excerpt` is verbatim, at most 25 words, and checked as a substring of that quote.
  - `consequence` reads "a reader following this would ...".
  - `severity` is `material` or `minor`.
- **Forced material.** wrong-value, population-band, contraindication, setting, historic, order and citation are
  never minor. The prompt says so, and the decoder upgrades them and records each override.
- **Quote support per line.** Each Q a line cites is `supports`, `partial` or `unrelated`. This targets
  unrelated-quote, which every reviewer missed: 0 of 4 for Gemini.
- **Order across all A lines,** not only adjacent pairs: a list of `[earlier, later, q, excerpt]` violations. This
  targets wrong-order: 1 of 4 for Gemini.
- **One location per defect.** The `card` slot is only for gaps with no line anchor. Before calling something missing,
  check the whole card for an equivalent protection, and check that its scope is clear.
- **Gate.** A card fails on any material finding (after forcing), any `unrelated` quote, or any order violation. Minor
  findings are notes for the drafter and never fail a card.
- **Also produce a v2-prompt-only arm** (your v2 text, same decoder where it fits), so the effects of the prompt and
  of the severity schema are measured separately.

## 2. `run_codex_checklist.py`

Model it on `run_agy_checklist.py` on `claude/local-reviewer-3`:
- same receipts, resume, settings check and fail-closed rules;
- one `codex exec` call per card: `--skip-git-repo-check --sandbox read-only -C <empty work dir>`,
  `-c approval_policy="never"`, `--output-schema <schema file>`, `-o <answer file>`, prompt on stdin;
- the ChatGPT sign-in only (`codex login status` must say ChatGPT; refuse an API key);
- a `--checklist v1|v2|v3` choice in both runners.

Unit tests with a stubbed binary, as for agy.

## 3. `score_checklist_trial.py`

Inputs:
- receipt folders;
- the released round-two key and attribution;
- a control-labels file (part 4).

Report, per reviewer, version and class:
- **located catch**: a material finding whose `at` holds the keyed coordinate, or the direct consequence named in
  the attribution;
- **misses, split**: undetected, wrong location, graded minor (forced types excluded), or invalid output;
- **downgrade rate**: planted errors graded minor;
- **card-level gate rejections**, kept separate from located catch;
- **controls in two strata**:
  - false-flag rate on adjudicated-clean controls only;
  - located catch on natural defects;
- **the two-family gate**: rejected if either family rejects. Give its catch and its clean false-flag rate.
- **Intervals**: 95% Wilson intervals on every rate.
- **Paired v1/v2/v3 differences**, case by case, listing every catch that a newer version lost.

## 4. Blind control labels: `adjudicate_controls.py`

A judge packet of the 62 round-two controls:
- each card with its quotes only;
- no reviewer outputs, mutation labels or ledger.

A judge prompt that uses the v3 materiality rubric and the v3 output shape. Then the merge:
- combine two judges' labels per control: `clean` or `natural-defect`, with location, type, evidence and
  consequence;
- list the disagreements for a third judge;
- write `controls-gold-r2.json`;
- report raw agreement, Cohen's kappa and Gwet's AC1, with class counts.

Claude runs the judges: Claude Sonnet and GPT (Codex) blind, with Gemini as the third judge.

## Done when

- The tools and tests are committed and the report lists the queue commands for Claude.
- Claude runs, on the 68-card released trial packet:
  - Gemini (agy) and GPT (Codex), each on v1, v2-prompt-only and v3;
  - then the full released round two for the chosen version.

Freezing a version is Claude's call, made on the numbers. Round three is then scored under the frozen version, not
rebuilt, with its controls adjudicated blind when it is unsealed. The next fresh round needs at least 100
adjudicated-clean controls. The owner adopted the acceptance method (12-06, `docs/kb-research/card-gate-acceptance-method-2026-12-06.md`). The
scorer must support it:
- each plant's severity grade (critical or major) from the blind validation;
- 0 critical misses;
- clean holds of at most 15 per 100 controls, timeouts included;
- located catches only;
- Wilson or Clopper-Pearson bounds on every rate.

Amended 12-06 ("Adopt all"). The scorer also needs:
- the major rule: at most 1 miss per class, with a pooled 95% bound of 1% or less;
- **a stop at the first critical miss** (the round has failed, so it reports and ends);
- **cluster-aware bounds**: plants from the same card count as one cluster. Use a design-based or card-level
  bootstrap bound beside the naive Clopper-Pearson one, and say which one governs;
- **planted results and natural-defect results reported separately** (`natural-defects-1`).
