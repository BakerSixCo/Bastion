# G2 review of card factory batch seven

All five revisions at `225c73ef1a6129d7ced37dd073b276e815ed01ae` passed G1 and cleared G2. The six-gate runner reported zero ready while G3–G6 receipts are pending.

| Revised draft | Follow-up result |
| --- | --- |
| Electrical fault and shock safety | A1 restores the immediate emergency call during possible live contact and retains the injury and fall branches. |
| Incident triage awareness | A4 restores the available-care qualification for expected survival. Both expanded CHEMM excerpts matched, and SALT black remains distinct. |
| Infection prevention and outbreak reporting | A4 restores immediate reporting and retains the local arrangements and reporting details. |
| Maternal emergency care and escalation | A2 restores explicit immediate emergency contact for fainting, difficulty breathing and inability to wake. The severe-pain branch remains in A3. |
| Pediatric emergency recognition | A3 restores urgent care for marked sleepiness, and A1 retains the separate emergency response to sudden difficulty waking. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** The installed manifest and the validator at the draft’s origin `5fb4c09` verified the five exact Git blobs. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-factory-evidence-7-ledger.md) covers 26 positions and 43 quotations across 13 manifest-matched documents. Each draft changed one answer position. Only the two triage quotations changed, and all 130 enrolled questions matched their prior draft arrays. The Navy source is historic and has no recorded edition or source URL. The two CHEMM captures have no recorded edition. The [results](card-factory-evidence-7-results.json) preserve the exact fingerprints, source locations and gate decisions.
- **Pending.** G3, G4, G5 and G6 receipts and device matching were outside this G2 review.
