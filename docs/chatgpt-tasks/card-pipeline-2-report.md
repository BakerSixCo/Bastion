# Card pipeline gate reporting

Implemented the Lane D gate-reporting follow-up from the owner queue at `c7bf116`. Each card now has a terminal line and a JSON verdict with `missing_gates` and `flagged_gates`. The result state distinguishes a missing file, stale or invalid evidence, a blocked check, a completed finding, and a completed pass.

## Gate evidence

- `tools/knowledge/pipeline/run.py` accepts Claude/Fable for G3 and Lane B's Qwen2.5-14B for G4. It checks model identity on passing and failed hostile-review submissions and retains the drafter-independence check.
- A completed finding stays in `flagged_gates`. A gate without usable evidence for the current card appears in `missing_gates`. If a card changes during evaluation, every result is stale for that card.
- `tools/knowledge/README.md` documents the new verdict fields, the assigned reviewers, and the measured release prerequisite. The separate pipeline approval command still requires the standalone versioned release stamp and reruns all gates.
- The legacy review-page importer still contains a manual approval branch. The owner queue retires that workflow. The implementation here covers the Python runner and its verdicts.

## Current original-card run

The runner evaluated 55 originals, returning exit 1 with zero ready and 55 needing fixes. Each of the 55 printed lines and JSON verdicts lists G3, G4 and G5 as missing and G2 as a completed finding. G1 passed for all 55. The verification copied existing gate inputs to a temporary results directory.

| Gate | Result on current cards |
| --- | --- |
| G1 | 55 passed |
| G2 | 55 flagged |
| G3 | 55 missing, Claude/Fable |
| G4 | 55 missing, Lane B Qwen2.5-14B |
| G5 | 55 missing |

The owner's queue at `c7bf116` contains no standalone pipeline release stamp. The combined planted-error test still needs complete results from all five gates before release. [Mutation test handoff](card-mutation-1-report.md)

## Verification

- **Compile.** Python parsed the updated runner and test module.
- **Run tested.** `python -I -B -m unittest discover -s tools/knowledge/pipeline` passed 12 tests. It covered missing, stale and invalid evidence, existing valid findings, wrong hostile reviewer models, card changes during evaluation, CLI reporting and the existing review export.
- **Run tested.** `python -I -B -m unittest discover -s tools/safety-audit` ran 85 tests, with 81 passing and four live-kit tests skipped.
- **Correctness checked.** The original-card run used the installed kit and temporary outputs. The first pass exposed a Windows console-encoding issue in the new separator. The runner now prints ASCII output, and the complete rerun decoded it as ASCII. It verified one current verdict and one terminal line per card, each verdict's card hash and the unchanged original-card and kit-manifest hashes.
