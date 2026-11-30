# G2 review of card factory batch six

All five revisions at `22ab9ef11103fa283be374ed85c23af9b9df67c3` passed G1. Cold-weather sheltering and knocked-out tooth cleared G2. Three drafts still need scope review. The six-gate runner reported zero ready.

| Revised draft | G2 | Evidence finding |
| --- | --- | --- |
| Chemical exposure response | Flagged at A2 | The new poison-center and chemical eye branches address the earlier findings. The revision drops the explicit prompt medical assessment for a chemical skin burn. Army first aid retains that step, and skin-burn questions remain enrolled. |
| Cold-weather warnings and sheltering | Passed | The active outage branch now addresses refuge with family or friends and designated public shelter. FEMA supports those options and NWS supplies the local alert and safe travel context. |
| Infectious diarrhea and escalation | Flagged at A1 | Severe watery diarrhea now has an urgent referral. The revision changes the referral for markedly reduced urination or persistent standing dizziness to generic help. NHS lists both as urgent signs. |
| Knocked-out tooth | Passed | The draft now gives after-hours and alternative urgent dental access when the usual dentist cannot be reached. The permanent and baby-tooth handling distinctions remain supported. |
| Seizure preparedness | Flagged at A1 | The first-seizure and recovery criteria have evidence, and four active-event exact aliases were withdrawn. The ongoing-seizure case when the plan is unknown still uses a generic call for help. WHO and MedlinePlus place continued or prolonged seizures under rapid or emergency escalation. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** Validated all five exact Git blobs with the validator from origin `5fb4c09` and checked their G2 decisions against the installed manifest. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-factory-evidence-6-ledger.md) covers 30 positions and all 59 quotations, including eight newly attached quotations. All 13 cited source hashes matched. Compared the prior and revised alias arrays and verified the four seizure alias replacements. The [results](card-factory-evidence-6-results.json) preserve the draft hashes, source locations and gate outcomes.
- **Pending.** G3, G4, G5 and G6 receipts were absent for all five drafts. Lane E reported that one withdrawn active-event question still returned the preparedness card in a picker. Device matching was outside this review.
