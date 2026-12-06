# When may the pipeline approve cards? Three-way consensus (2026-12-06)

**ADOPTED by the owner 2026-12-06:** "Adopt it" (rounds 1 and 2), then "Adopt all" (round 3: the relaxed major
option and all seven additions in the round 3 table). The rules are in CLAUDE.md. The owner is to recruit the clinicians
and the lay testers.

The owner asked "Is my rule too harsh?", then: "determine what the best method to do this is between the 3 of you,
s-tier". Claude (Opus 5.5), Gemini 4 Neon (agy, AI Ultra) and GPT (Codex, ChatGPT sign-in) answered.

Method: Delphi.
- **Round 1:** each wrote a proposal from the same brief, independently. Claude sealed its proposal before reading the
  others.
- **Round 2:** each saw all three proposals unlabelled, plus the real constraints, then checked the statistics,
  criticised and revised.

Every brief and all six answers are in `card-gate-delphi/`. All statistics were checked by all three, and by code.

## Verdict on the owner's rule (100% of planted errors, at least 60 per class, two fresh rounds)

- **Zero misses on critical errors: right, unanimous.** That covers wrong dose or unit, wrong population, missing
  contraindication, hospital-only or outdated step, unsafe order, and a citation that does not support its line.
  Failing while the gate is imperfect is the point: every miss is a cause to fix, and failing costs only time, because
  the phone shows source pages instead.
- **Too harsh on non-critical errors: 2 of 3.**
  - Gemini and Claude would allow at most 1 miss per class on major (non-critical) defects, within a pooled bound of
    1%. With a human audit of every approved card behind the gate, one such miss does not change safety, but it
    restarts weeks of work.
  - GPT keeps 100% for all classes, out of deference to the owner's rule rather than on statistical grounds.
  - The arithmetic behind "harsh": a gate missing 1 plant in 1,000 passes both rounds only 24% of the time.
- **Too weak where it matters: unanimous.**
  - Nothing measures the cards that are actually approved.
  - Severity is not graded per defect.
  - Planted defects are not checked before the round.
  - Flagging clean cards is not treated as a safety risk.
  - Revocation on offline phones is missing.

## The consensus method

1. **Pilot first.** All five gates run on about 60 plants (5 per class) plus 20 to 30 clean cards, unsealed. Fix the
   misses and the clean-card flags before spending the plant allowance on sealed rounds. This takes about 4 hours per
   family per gate.
2. **Validate plants before sealing.**
   - Judges blind to the gates check that every plant is a real material defect and grade its severity for that card,
     not by class.
   - Invalid plants are dropped before sealing, or replaced from a sealed per-class reserve before scores are
     revealed. They are never voided after a miss.
   - More than 5% invalid voids the round.
   - Plants are spread across scenario families, and repeated variants are recorded. The library is small (about 13
     plants per card), so the stated bounds are nominal and somewhat optimistic.
3. **Qualification:** two fresh sealed rounds, frozen and version-pinned, with no feedback between them. Each round
   has 720 validated plants (60 per class) and 100 adjudicated-clean controls, about 82 hours per frontier family per
   gate.
   - **Critical plants: 0 misses.**
   - Major plants: owner's choice. Either 0 misses (the current rule; GPT), or at most 1 per class with a pooled 95%
     upper bound of 1% or less (Gemini and Claude).
   - A catch counts only when the deployed gate blocks the card **with a finding on the planted line**.
   - **Clean holds: at most 15 of 100 per round, timeouts included.** That is a 22% upper bound per round and 20% over
     both. The ceiling is a safety limit: at a 40% draft defect rate and 1% misses, approved cards stay at or below
     about 0.9% defective. A gate flagging 95% of clean cards would leave about 12% of approved cards defective.
4. **Release census by a qualified human: unanimous after round 2.**
   - An independent clinician (paramedic, EMT or wilderness-medicine instructor) audits **every** approved,
     phone-rendered card for applicability, omissions and current sources. About 10 to 14 hours covers today's 55
     cards.
   - Release needs 0 unresolved material defects, and new or revised cards get the same audit.
   - Model audits cannot stand in for this, because the gates, the plants and the judges share blind spots.
   - The gates keep approval authority: this is the process, not the owner approving cards.
   - Without a clinician, medical cards do not ship and the phone shows source pages.
5. **Offline validity.**
   - A signed validity manifest covers each card's hash, gate version and source editions.
   - Revocations ship in the next kit or phone-to-phone share, and a revoked card falls back to source pages.
   - **Not adopted: GPT's 90-day expiry.** BASTION is built to work for months or years without updates, and expiry
     would remove cards exactly when they are needed. An age banner linking to the sources is used instead (Gemini).
6. **Change control.**
   - Any change to a model, prompt, checker, threshold or source policy triggers a drift check: 120 fresh plants (10
     per class), 0 critical misses.
   - The clinician re-audits the cards that change touches.
   - Each release runs the same drift check.
   - A confirmed defect in a shipped card pulls the card, suspends approval in its topic and triggers a root cause.
7. **The claim stays honest.** Release notes state what was tested: the gates and rounds passed, the clinician audit,
   and nominal bounds such as 0/1,440, which allows at most 0.21% misses. They make no numeric claim about field harm;
   GPT notes that plants may differ from natural errors.

## Fit with work in flight

`checklist-v3-1` (Lane D) is the step before the pilot: located findings, forced severity, and blind control labels.
Round three stays sealed and is scored under the frozen version.

## Round 3 (12-06): the relaxed option, and proven methods we had not used

The owner asked for a suggestion that at least 2 of the 3 agree on: is this the right way, or is there a better proven
method? The brief and the three answers are in `card-gate-delphi/round3-*` and `r3-*`. Claude sealed its answer
first. **No one proposes replacing the method. All three say: keep it, and amend it.**

| Suggestion | Agree | Proven basis |
|---|---|---|
| Major errors: allow at most 1 miss per class (pooled bound ≤1%) | 3/3 | ISO 2859 operating-characteristic curves; the clinician census is the backstop |
| A hazard register per card (what happens if a line is wrong or missing) sets each defect's severity and the clinician's focus | 3/3 | ISO 14971:2019, FMEA |
| Simulated-use tests: about 15 lay users act on the phone cards in the highest-harm scenarios, plus the shared card layout (wrong card picked, warning missed, finding the source page) | 2/3 (Gemini, GPT) | IEC 62366-1; FDA human-factors guidance (2016) |
| A blind holdout of real draft defects, adjudicated and reported apart from planted ones | 2/3 (Gemini, GPT) | FDA/MHRA Good Machine Learning Practice (2021) |
| Capture-recapture: estimate the real defects both reviewers missed from the overlap of independent reviews | 2/3 (Claude, Gemini) | Software inspections: Eick 1992; Briand 2000; Chao's estimators |
| Clinicians blind to gate results, about 10% known defects seeded in their queue, two clinicians for the highest-severity cards | 2/3 (Claude, Gemini) | AGREE II; IOM 2011; automation-bias literature |
| Stop a round at its first critical miss (it has already failed); keep the fixed round size for passing | 2/3 (Claude, Gemini; GPT keeps the fixed design) | Wald's SPRT; curtailed sampling (ISO 2859) |
| Bounds that respect clustering: variants of the same card counted together | 2/3 (GPT, Gemini) | Clopper-Pearson for independent trials; cluster-aware design otherwise |

Raised by only one of the three, so not suggested: smaller targeted plant rounds instead of 720 per round (Gemini);
rehearsing offline revocation as part of release (GPT); treating the drift check as an investigation trigger (GPT).
Conformal risk control (Gemini named it and Claude considered it) is not suggested: it adds little with a fixed
fail-closed gate and about 55 cards.
