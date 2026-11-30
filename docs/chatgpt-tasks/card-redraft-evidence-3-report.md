# G2 review of the 14 round-four card drafts

The quote and number validator passed all 14 drafts. G2 passed **11 of 14**. Three findings remain, and **zero drafts are ready** because G3, G4 and G5 have no results for the reviewed fingerprints.

| Cohort | Drafts | G1 passed | G2 passed | G2 flagged | Ready |
| --- | ---: | ---: | ---: | ---: | ---: |
| Revisions | 6 | 6 | 4 | 2 | 0 |
| New-draft revisions | 8 | 8 | 7 | 1 | 0 |
| **Total** | **14** | **14** | **11** | **3** | **0** |

Reviewed `bce2824a3f641dcc22dd9e7b1434d467949c7183` on `chatgpt/card-redraft-4`. All 14 reviewed card blobs match `640cc739c6da6e3b80cd386d864757cf4e75dddc` on `chatgpt/card-redraft-3` byte for byte. The [position ledger](card-redraft-evidence-3-ledger.md) covers 72 existing positions, including 18 directly rechecked and 54 carried from the earlier evidence review. One previously flagged wet-fire line was removed. All 127 attached quotes from 25 installed documents matched normalized source text. [Previous G2 review](card-redraft-evidence-2-report.md)

## G2 findings

| Draft | Position | Finding |
| --- | --- | --- |
| `heat-exhaustion-treatment` | C1 | The note says both heat cards select the public FEMA fluid guidance. At `bce2824`, the paired heat-stroke card's A9 still displays the FEMA and Army branches. The separately reviewed paired card at `04e1c6f` does select FEMA. The finding is about which paired text accompanies the submitted branch. |
| `phone-battery-fire-risk` | A1 | Navy NEETS Module 01 physical p. 97 gives the precautions in its primary lithium-cell section. The submitted title and matching phrases apply them to phone batteries. The installed PNNL lithium system material covers stationary storage. The phone-cell scope is unverified in the installed evidence set. |
| `fire-starting-methods` | C1 | The revised note accurately describes the displayed fire-hazard and extinguishing scope. Army ATP 3-50.21 physical p. 125 supports the fuel distinction. The National Park Service public campfire guidance named in the note could not be reopened in the reviewed installed source set. |

The chemical-burn line now includes early decontamination with responder protection and dry versus liquid handling. The generator, snow-blindness and dislocation drafts now supply the distinct escalation found in installed MedlinePlus articles `002804.htm`, `003029.htm`, `003040.htm` and `000014.htm`. The unfamiliar-animal card now grounds the spider avoidance claim in the Army arthropod passage and keeps the photo clause specific to snakes.

## Question coverage

Several drafts now give a narrower, evidence-supported answer. The backup-power draft covers planning, while two of its phrases ask for vehicle compatibility or runtime. The sanitation draft covers hand hygiene, while its phrases ask for toilet construction and waste handling. The dry-terrain draft covers bringing and treating water, while its title asks where to find it. The ORS draft covers packets and pharmacist referral, while its title advertises a homemade recipe. The fire-related drafts now cover wet-match storage, fire hazards or terminology. Their current titles also advertise ignition methods or quantities. These are matching observations from the submitted fingerprints.

## Verification

- **Compile.** Loaded the existing Python gate entry points. No production code changed.
- **Run tested.** The batch validator at `18487b8a60178f83b5ece17f75aa47e00ed21e0f` verified all 14 exact draft blobs against installed documents. It reported zero problems and wrote an empty approved-card array to scratch. The evidence importer issued 14 fingerprint-bound G2 receipts and the runner evaluated all 14 exact drafts. The pipeline tests passed 12 of 12. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The installed manifest fingerprint is `7f6ac91e85b0780b326922f3e9ebe0bd6c734d71fbf69d4bc7874ea7be453934`. The [results](card-redraft-evidence-3-results.json) record the card fingerprints, verdicts and scope of review. PDFium and Poppler located all submitted quotations. Installed ZIM articles supplied specific escalation evidence. Staged sources await kit promotion and were outside this installed-evidence review.
- **Reviewer eligibility.** A synthetic Claude/Fable receipt was rejected for the six revisions that retain Claude as drafter and accepted for the eight GPT drafts. This verified reviewer eligibility only. Device behavior was outside scope.
