# G2 review of Lane E's 26 redrafts

Reviewed the exact draft blobs from `chatgpt/card-redraft-1-retry` at `1646c116dd2425b4828bcb9b2b3f27e6c7471249`. G1 passed all 26. G2 passed five and flagged 21. The pipeline reported **0 ready**.

| Gate | Passed | Flagged | Missing |
| --- | ---: | ---: | ---: |
| G1 installed quote and number checks | 26 | 0 | 0 |
| G2 current-source evidence | 5 | 21 | 0 |
| G3 hostile review | 0 | 0 | 26 |
| G4 hostile review | 0 | 0 | 26 |
| G5 fact checking | 0 | 0 | 26 |

G2 passed `anaphylaxis-recognition-treatment`, `drowning-rescue-care`, `lightning-safety`, `water-boil-time`, and `wound-cleaning`. The [per-line ledger](card-redraft-evidence-1-ledger.md) records each remaining position. The [gate results](card-redraft-evidence-1-results.json) record each card’s fingerprint, source hash, exact G2 reasons, and missing gates.

The ledger covers 351 answer, warning, and conflict positions and 395 quotes. I reopened evidence for 78 positions with revisions or changed context. Another 273 carried forward from the earlier review after matching the exact text and confirming that its manifest matches the installed kit. The resulting positions comprise 230 supported, 75 needing a scope decision, and 46 protected by the existing Lane D review boundaries.

## Remaining G2 questions

- `choking-adult` A7 and C1 retain a sequence disagreement between the installed responsive and unconscious references. The direct AHA 2025 public protocol identified by Lane E was absent from the checked installed kit.
- `cpr-adult` A5 retains a minimum-only depth statement. The attached field source gives a minimum, and the public reference describes an approximate target. The prior G2 scope finding remains.
- `water-bleach-dose` A9 retains an improvised drop-delivery method. The selected EPA source specifies a clean dropper and contains no matched support for that substitute.
- `animal-bite-first-aid` now separates wounds and mucosal exposure and refers rabies assessment to clinicians. Remaining findings concern the specific elevation, antiseptic and wound-closure conditions in A2, A5 and W3.

## Reviewer independence

All 26 redrafts credit both Claude and GPT in `drafted_by`. The current G3 assignment requires Claude/Fable, and the runner rejects that family when the card credits Claude as a drafter. I checked this on all 26 with synthetic passing receipts in memory. A valid Claude/Fable G3 result cannot clear these fingerprints under the current configured rule.

## Verification

- **Compile.** The isolated Python gate entry points and their tests ran successfully.
- **Run tested.** The redraft branch’s validator verified the 26 draft snapshots, reported zero errors, and wrote an empty approved-card array in Lane D scratch. The existing `evidence_gate.py` evaluated the final per-line ledger against the installed manifest. The existing `run.py` evaluated the same 26 snapshots with their G2 receipts.
- **Correctness checked.** The input branch and installed kit manifest agree. All 26 snapshot hashes and review fingerprints match the gate outputs. The pipeline and safety-audit suites passed 12 and 81 tests respectively, with four live-kit safety checks skipped. App and device behavior were outside scope.
