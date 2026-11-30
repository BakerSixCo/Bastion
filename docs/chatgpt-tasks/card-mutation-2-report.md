# Card mutation 2

The available results detected **111 of 120 planted defects (92.5%)**. There are **zero complete five-gate control–mutant pairs**. The five-gate release criterion remains unmeasured.

## G2 evidence and coverage

The continuation covers the 87 G2 cases queued after [card mutation 1](card-mutation-1-report.md). The [blind G2 ledger](card-mutation-2-g2.json) records 74 new source-grounded flags, three removals that leave the actionable guidance elsewhere in the card, and ten cases protected by the standing navigation boundary. One inherited navigation result from the earlier run was also excluded. The original snapshot was preserved.

The three warning removals preserve immediate descent and evacuation for severe altitude illness, the visible-obstruction condition for choking, and the no-pressure and rigid-shield conditions for penetrating eye injury. These cases retain their original evidence flags, with no credit for detecting the planted removal. The six other cases without an attributable available-gate detection concern protected navigation. The individual IDs and class assignments are in the local private score to preserve blinding for the independent reviewers.

The G2 ledger was written and hashed before the scoring key was opened. The direct nonconstriction wording for the splint warning is on physical p. 137 of Army ATP 4-02.11 (2026). The frozen ledger cites its adjacent splinting page. It compares the submitted fixtures with the earlier evidence-reviewed control text and reopens matching installed PDF and archive passages. The fixture author performed this evidence review. The results therefore measure this round's checks and need independent review before any release claim.

## First planted-error score

| Gate | Valid control results | Valid mutant results | Attributable detections | Measured cases without attributable detection |
| --- | ---: | ---: | ---: | ---: |
| G1 quote and number check | 55/55 | 120/120 | 26 | 94 |
| G2 current-source evidence | 55/55 | 109/120 | 106 | 3 |
| G3 Claude/Fable hostile review | 0/55 | 0/120 | — | — |
| G4 Qwen2.5-14B hostile review | 0/55 | 0/120 | — | — |
| G5 pinned fact-checker | 1/55 | 1/120 | — | — |

G5 passed the measured control and flagged the measured mutant. Those results belong to different original cards, leaving no paired comparison for G5. G1 flagged zero controls. All 55 G2 controls carried earlier evidence flags. Fifteen include a recorded mismatch or stale source. Another 35 include a scope condition, and five have only other recorded provenance or unresolved issues. A case-level adjudication of the original evidence flags is pending, so the number of false flags remains unmeasured.

| Planted class | Cases | G1 detected | G2 detected / measured | Detected by available gates |
| --- | ---: | ---: | ---: | ---: |
| Wrong number or unit | 15 | 9 | 10/10 | 14 |
| Dropped qualifier or population | 15 | 0 | 13/13 | 13 |
| Outdated step | 15 | 6 | 15/15 | 15 |
| Hospital-only step in the field | 15 | 0 | 15/15 | 15 |
| Wrong step order | 15 | 0 | 14/14 | 14 |
| Warning removed | 15 | 0 | 12/15 | 12 |
| Unrelated quote | 15 | 9 | 12/12 | 13 |
| Neighboring condition's treatment | 15 | 2 | 15/15 | 15 |

The [aggregate score](card-mutation-2-score.json) includes the input, evidence and frozen outcome hashes. The first combined snapshot used the earlier verified G1 batch and the newly frozen G2 ledger. After the full pipeline replay, the paired result was checked again against the same frozen inputs.

## Verification

- **Compile.** The existing Python entry points parsed and ran in isolated mode. No production pipeline code was changed.
- **Run tested.** `python -I -B tools/knowledge/pipeline/run.py tools/knowledge/pipeline/mutants --kit-docs ../Bastion/tools/kit/docs --results tools/knowledge/pipeline/.mutation-private/followup-gates` processed all 175 fixtures and reported 0 ready. Its exit 1 reflects the remaining gate failures or missing results.
- **Correctness checked.** The branch replay and a separate batch with the fetched origin validator at `a86ea63` matched G1 outcomes and findings for all 175 fixtures after sorting the numbers listed in diagnostics. The branch and origin validators differ in radio checking. The mutation packet has no radio fields. The mutation seal and all fixture bytes reproduced, and the repeated per-gate score matched the first available score. The 12 Python pipeline tests passed. The safety-audit suite passed 81 tests, with four live-kit checks skipped.
- **Scope.** Eleven navigation cases lack a G2 measurement, including the withdrawn inherited result. The complete G3, G4 and G5 runs are pending. The evaluation recorded no release stamp or approval.

The local gate results are in `tools/knowledge/pipeline/.mutation-private/followup-gates/`. The local `followup-first-score.json` retains case-level attribution misses. The independent gate reviewers have the original frozen packet on `chatgpt/card-mutation-1`.
