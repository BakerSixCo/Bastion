# G2 review of card factory batch one

All five submitted drafts at `41a261fff425c58e00c103a0df140f9f4e75a07b` passed G1. Flood evacuation and opioid overdose cleared G2. Three drafts need scope review, and the six-gate runner reported zero ready.

| Draft | G2 | Evidence finding |
| --- | --- | --- |
| Flood warning and evacuation | Passed | NWS Flood Safety physical p. 2 supports the higher-ground, route, news and all-clear statements. MedlinePlus first aid supplies emergency escalation. |
| Maternal emergency care and escalation | Flagged at A3 | Two enrolled questions ask about severe late-pregnancy pain without reporting bleeding. The answer links the pain escalation to vaginal bleeding. WHO obstetric complications physical pp. 166 and 286 distinguishes severe pain and bleeding that can be internal or retained. |
| Monitoring low blood sugar | Flagged at A4 | Nine enrolled questions explicitly lack a confirmed reading, meter or supplies. The measured-low and severe branches have evidence. The alert, symptomatic, unconfirmed branch has no action in the draft. |
| Overdose recognition and emergency response | Passed | WHO Basic Emergency Care physical pp. 31, 135 and 145 supports recognition, reversal, recurrent effects and handover. Installed MedlinePlus Opioid Overdose lines 152–162 provides the public response context. |
| Pediatric emergency recognition | Flagged at A1 | Two enrolled questions concern a baby who is hard to wake. Installed MedlinePlus child emergency guidance lines 52 and 59 treats suddenly being hard to wake as an emergency sign. The card’s explicit emergency branch uses being unable to wake. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** The pipeline validated the five exact Git blobs with the validator from origin `5fb4c09` and consumed the fingerprint-bound G2 results against the matching 301-entry installed manifest. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-factory-evidence-1-ledger.md) maps all 26 answer, warning and conflict positions and all 38 attached quotations to the installed sources. All seven cited source hashes matched. The [results](card-factory-evidence-1-results.json) preserve the exact draft hashes, supplemental source locations and gate outcomes.
- **Pending.** G3, G4, G5 and G6 receipts were absent for all five drafts. Device matching was outside this review.
