# G2 review of card factory batch three

All five drafts at `f07f47cd07c2645ad0f789d25c8b0c4379351c8a` passed G1. Hurricane preparedness cleared G2. Four drafts need scope review, and the six-gate runner reported zero ready.

| Draft | G2 | Evidence finding |
| --- | --- | --- |
| Chemical exposure response | Flagged at A2 and A3 | Enrolled pesticide or inhalation questions lack the severe signs required by A2. Installed Poisoning first aid includes prompt advice before severe signs, and installed Eye emergencies links chemical eye contact to both immediate rinsing and emergency assessment. |
| Cold-weather warnings and sheltering | Flagged at A1 | Several enrolled questions ask where to stay during an active heating outage. The draft covers advance planning and conserving warmth at home. Installed FEMA guidance gives separate refuge and public-shelter cases for an active outage. |
| Hurricane preparedness | Passed | NWS evacuation, planning, inland surge, and wind shelter guidance supports the separate conditions. FEMA supports including prescriptions in the emergency kit. |
| Infectious diarrhea and escalation | Flagged at A1 | The severe watery-diarrhea scenario falls outside the draft’s explicit urgency list unless another sign is present. Installed MedlinePlus Cholera lists severe watery diarrhea as a separate reason for medical contact. |
| Knocked-out tooth | Flagged at A1 | An enrolled question reports that emergency dental contact is unavailable. The cited NHS article gives a separate access branch for this situation. The permanent and baby-tooth handling distinctions have evidence. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** Validated all five exact Git blobs with the validator from origin `5fb4c09` and confirmed the G2 decisions against the installed manifest. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-factory-evidence-3-ledger.md) covers all 32 positions and 55 submitted quotations. Both PDF extractors matched 28 quotations and 27 matched the installed Markdown directly. All 13 cited source hashes matched. The NWS extreme cold page is undated and records retrieval on November 28, 2026. The [results](card-factory-evidence-3-results.json) preserve exact draft hashes, source locations and gate outcomes.
- **Pending.** G3, G4, G5 and G6 receipts were absent for all five drafts. Device matching was outside this review.
