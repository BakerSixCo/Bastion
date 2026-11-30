# G2 review of Lane E’s 21 revisions and 52 new drafts

G2 passed **15 of 21 revised drafts** and **44 of 52 new drafts**. The quote and number validator passed all 73. The pipeline reported **0 ready** because G3, G4 and G5 were missing for the exact reviewed fingerprints.

| Cohort | Reviewed commit | G1 passed | G2 passed | G2 flagged | Ready |
| --- | --- | ---: | ---: | ---: | ---: |
| 21 revisions | `04e1c6fd1f7187cf2dcb4c4b519cece14165206d` | 21 | 15 | 6 | 0 |
| 52 new drafts | `24408e810a70eb81ba44bab6012bb29ee5d06f7e` | 52 | 44 | 8 | 0 |

The [revision ledger](card-redraft-evidence-2-ledger.md) covers 239 answer, warning and conflict positions. I carried forward 173 exact positions with their evidence intact and reopened 66. The [new-draft ledger](card-redraft-evidence-2-new-ledger.md) covers 104 positions reviewed directly. The two ledgers record 327 supported positions, 15 scope findings and one stale position. All 523 attached quotes were located in the installed sources after the validator’s text normalization. The [verdicts](card-redraft-evidence-2-results.json) bind the two ledgers to the reviewed commit, the installed manifest and the individual card fingerprints.

## Revised drafts with G2 findings

| Draft | Positions | Finding |
| --- | --- | --- |
| `burn-first-aid` | A6 | The chemical-burn branch directs escape and immediate help. The installed Army and WHO–ICRC references also distinguish early decontamination by material and exposure. The remaining draft care sequence does not provide that handoff. |
| `fire-in-wet-conditions` | A2 | The combined wind and snow siting advice comes from military survival guidance. The checked installed public comparison did not corroborate that combined condition for ordinary campfires. |
| `fire-starting-methods` | C1 | The conflict note still refers to field methods after the displayed content was narrowed to hazard avoidance and extinguishment. |
| `heat-exhaustion-treatment` | C1 | The conflict note still says the public-versus-clinical fluid decision is pending. Both updated cards now select the public FEMA branch. |
| `oral-rehydration-solution` | A1, C1 | The draft selects one litre-based formulation on JTS Nursing Interventions physical p. 9. A separate formulation on the same page remains unaddressed, and the exact public measurements were not established in the installed source set for this task. |
| `tinder-kindling-fuel` | A1–A2 | The two setup lines are drawn from military field practice. The installed public comparison covers surrounding fire precautions, with the ordinary-campfire scope of those steps still open. |

## New drafts with G2 findings

| Draft | Positions | Finding |
| --- | --- | --- |
| `backup-power-for-prescribed-equipment` | A1 | FEMA supports a backup and relocation plan. The installed evidence supplied no vehicle battery compatibility or runtime for the exact device. |
| `emergency-toilet-and-sanitation` | A1 | Current hand-hygiene evidence supports the hygiene step. The container instruction relies on a 1979 source without matched current public waste handling and disposal evidence. |
| `finding-water-in-dry-terrain` | A1 | The installed sources support taking safe water and warn that natural sources vary. They do not establish a public replenishment or route-specific water-location claim for the scenario. |
| `phone-battery-fire-risk` | A1 | The attached source warns about generic lithium cells. Its cell type and setting leave the modern phone-specific claim unverified in the installed material. |
| `portable-generator-carbon-monoxide` | W1 | The symptom response ends at fresh air. The installed carbon monoxide article also calls for immediate medical help. |
| `snow-blindness-after-uv-exposure` | W1 | The draft groups reduced vision with persistent or worsening discomfort. Installed eye guidance gives a distinct emergency threshold for sudden loss or compatible acute changes. |
| `suspected-shoulder-dislocation` | A1 | The installed dislocation article supports immobilizing the joint in the found position and gives emergency assessment for suspected dislocation. The draft’s urgent assessment wording is less specific about escalation. |
| `unknown-snakes-and-spiders` | A1 | The attached photo and identification advice applies to snakes. The broader spider scope lacks a matched installed reference. |

## Reviewer independence

The 21 revisions still credit Claude as a drafter. The synthetic Claude/Fable G3 receipt was rejected on all 21 by the existing independence rule. The 52 new drafts accepted the synthetic receipt’s reviewer identity. The synthetic check measured reviewer eligibility only.

## Verification

- **Compile.** Loaded the existing Python gate entry points. No production code changed.
- **Run tested.** The validator at `c2094d98aee7dfcffd89a73b0d089b2ee0801a7c` checked the two exact draft cohorts against the installed documents. Both batches reported zero validator problems and emitted empty approved-card arrays in scratch. The G2 importer consumed the two ledgers, and the existing evaluator processed each exact cohort with its G2 receipts.
- **Correctness checked.** The installed manifest equals both pinned branch manifests. Every evaluated card byte hash and review fingerprint matches its source snapshot and receipts. The Python pipeline suite passed 12 tests. The safety-audit suite passed 81 tests and skipped four. App and device behavior were outside scope.
