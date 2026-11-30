# G2 review of card factory batch five

The five revisions at `81ea90f69fb72881ed497ef9211b7b661ea389b9` address the initial findings. Asthma and low blood sugar cleared G2. Three revisions weakened a separate safety instruction. All five passed G1, and the six-gate runner reported zero ready.

| Revised draft | G2 | Evidence finding |
| --- | --- | --- |
| Asthma action plan | Passed | The revised A2 now gives an escalation path when the written plan is unavailable. EPA and installed MedlinePlus evidence supports the emergency boundaries. |
| Electrical fault and shock safety | Flagged at A1 | The revised answer covers a fall after electrical shock. Its explicit emergency call for someone who may still be in contact with a live source was removed, although those questions remain enrolled. |
| Maternal emergency care and escalation | Flagged at A2 | The revised A3 covers severe pain without visible bleeding. A2 changes the call for emergency help to a generic call for help for fainting, breathing problems and inability to wake. |
| Monitoring low blood sugar | Passed | The revised answer covers a missing reading through the person’s plan or urgent advice, with the alertness and safe-swallow conditions retained. |
| Pediatric emergency recognition | Flagged at A3 | The revised A1 covers sudden difficulty waking. A3 removes the explicit urgency for marked sleepiness while retaining it for feeding difficulty and vomiting. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** Validated the five exact revised Git blobs with the validator from origin `5fb4c09` and matched the G2 receipts to the installed manifest. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-factory-evidence-5-ledger.md) covers 28 positions and all 47 quotations, including five new quotations. All 11 cited source hashes matched and all 128 enrolled questions matched their previous card’s question array. The historic Navy source is marked with an unrecorded edition and source URL. The [results](card-factory-evidence-5-results.json) preserve the exact draft hashes, comparisons, source locations and gate decisions.
- **Pending.** G3, G4, G5 and G6 receipts were absent for all five revisions. Device matching was outside this review.
