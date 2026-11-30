# G2 review of card factory batch four

All five drafts at `f7d7af9caa11308892dd24afd7d4e9eda311b97a` passed G1. Insulin storage and smoke alarms cleared G2. Three drafts need scope review, and the six-gate runner reported zero ready.

| Draft | G2 | Evidence finding |
| --- | --- | --- |
| Incident triage awareness | Flagged at A4 | Both CHEMM definitions make expected survival depend on injury severity, available care, or both. The color distinctions are accurate, and the draft omits the available-care condition. |
| Infection prevention and outbreak reporting | Flagged at A4 | The UKHSA adult social care source calls for immediate reporting of suspected outbreaks. The draft identifies the recipient and reporting details while omitting the timing for enrolled active outbreaks. |
| Insulin storage and backup planning | Passed | Installed FDA sources support product-specific storage, advice before switching, and a prepared pump backup plan with physical contact information. |
| Seizure preparedness | Flagged at A1 | The WHO clinical source supports rapid transfer for continued seizures or failure to wake between them. The installed MedlinePlus public guidance also provides a duration trigger and treats a first seizure separately. The draft has enrolled active-event questions without those thresholds. |
| Smoke alarms | Passed | Installed USFA handouts support placement, testing, replacement, interconnected alarms and the exit response. The enrolled questions stay within that scope. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** Validated all five exact Git blobs with the validator from origin `5fb4c09` and checked G2 verdicts against the installed manifest. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-factory-evidence-4-ledger.md) covers 25 positions and 47 submitted quotations. Both PDF extractors matched 17 quotations and 30 matched the installed Markdown directly. All 11 source hashes matched. The CHEMM captures have no recorded edition and the CDC preparedness capture is marked archived. The [results](card-factory-evidence-4-results.json) preserve the draft hashes, source locations and gate outcomes.
- **Pending.** G3, G4, G5 and G6 receipts were absent for all five drafts. Device matching was outside this review.
