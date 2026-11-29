# Card approval pipeline

Implemented the five-gate card runner and connected its verdicts to the review export. The original-card run marked **0 of 55 ready**. The separate approval command requires the version-specific owner release stamp. No card or approval metadata changed during this task.

## Changes

- `tools/knowledge/pipeline/run.py` runs the existing Perl verifier on isolated card copies and reads fingerprinted G2–G5 results. It writes G1 evidence and a five-gate verdict per card. Missing, failed, stale or malformed gates yield `needs-fix`. G3 and G4 must identify different non-GPT families independent of the recorded drafter.
- `tools/knowledge/pipeline/evidence_gate.py` binds the existing Lane D ledger to the matching card fields and installed kit manifest. The 55 checked-in G2 records cite the ledger and its evidence snapshot `f06fc0d`. Each result carries the official fingerprint and a hash of the kit manifest.
- `tools/knowledge/review/sync.pl` exposes its existing fingerprint calculation to the runner and exports `gate.status` and `gate.notes`. The export also checks the hash of the exact card file examined by the runner. This catches edits to verifier inputs such as routing or radio fields that fall outside the owner-facing fingerprint.
- `tools/knowledge/pipeline/approve.py` reads the standalone version-specific stamp from the tracked owner queue, then reevaluates the gates for explicitly selected original cards. It records the complete verdict with approval metadata when the stamp and current gates authorize it. The owner queue currently has no qualifying stamp.
- `tools/knowledge/README.md` documents the gate result format, exit statuses, evidence import and review integration. `tools/knowledge/pipeline/test_pipeline.py` covers the gate contract and isolated end-to-end flow.

## Original-card run

The run used the installed kit and the exact `build.pl` blob from fetched origin `d26e946` in a temporary workspace. Its SHA-256 was `d4aab7953064493c4314bfdb1180b5b235bc5d8568b0136d3b095aa2d754a9fc`. The card directory matched the tree reviewed by Lane D. The installed manifest matched the evidence snapshot, and all 55 original card files were byte-identical before and after the run.

| Gate or result | Passed | Needs attention |
| --- | ---: | --- |
| G1 quote and number verifier | 55 | 0 |
| G2 matched evidence | 0 | 55 |
| G3 first hostile reviewer | 0 | 55 result files pending from Lane B |
| G4 second hostile reviewer | 0 | 55 result files pending from Lane B |
| G5 line fact checker | 0 | 55 result files pending from Lane C |
| Combined verdict | 0 | 55 |

G2 findings overlap across cards. The ledger recorded scope findings on 49 cards, protected items on 21, stale findings on 10, unresolved findings on 9, and mismatches on 8. Quote provenance needed review on 51 cards. The importer requires a supported disposition for every reviewed field and resolved provenance for every quote. These are evidence-review dispositions, and scope or provenance alone does not establish a wrong claim.

## Verification

- **Compile.** Python parsed all four pipeline modules. The installed Perl interpreter reported `sync.pl syntax OK`.
- **Run tested.** `python -I -B -m unittest discover -s tools/knowledge/pipeline` passed five tests. The tests exercise the real Perl verifier with a correct fixture and a wrong-number mutation, plus passing and stale review exports. The installed G2 manifest binding was also checked through the final runner on an original card.
- **Correctness checked.** The full run produced 55 current fingerprints, complete G1–G5 verdicts and no G2 coverage errors. The tests check rejection of missing or stale evidence, malformed gate results, reused reviewer families and an absent or wrong-version release stamp.
- **Regression run.** `python -I -B -m unittest discover -s tools/safety-audit` ran 85 tests with 81 passing and four live-kit fixtures skipped.
- **Pending measurement.** The planted-error test is the next Lane D task. G3–G5 results and detection rates remain pending. The local review export was tested. The private review page, live approval and device behavior were outside this run.
