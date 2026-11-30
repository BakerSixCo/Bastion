# G2 evidence review of Lane E’s 46-card matching revision

G1 passed all **46** drafts. G2 passed **24** and flagged **22**. No draft had a complete five-gate result. The source verdicts are bound to `dbecb5d787ca4da95d5f6fd126a5723f0abddedb`, the submitted commit on `chatgpt/card-redraft-5`.

| Card source in the combined deck | Drafts | G1 passed | G2 passed | G2 flagged |
| --- | ---: | ---: | ---: | ---: |
| Revised-card branch `04e1c6f` | 34 | 34 | 13 | 21 |
| New-card branch `24408e8` | 6 | 6 | 6 | 0 |
| Round-four redraft `bce2824` | 6 | 6 | 5 | 1 |
| **Total** | **46** | **46** | **24** | **22** |

The revision updates questions on all 46 cards and titles on 14. Twenty-one cards return to draft with cleared reviewer signoffs. Every answer, warning, conflict note, quotation and card kind matches its source review. I carried forward those position and provenance dispositions and checked the revised titles and questions against the displayed scope. The [position ledger](card-redraft-evidence-4-ledger.md) covers 532 positions and 680 attached quote records.

## Evidence decisions

- **Heat-exhaustion C1 clears on this submission.** At the submitted fingerprint, the companion heat-stroke card's A9 and heat-exhaustion W2 both select the public FEMA fluid guidance. FEMA P-2064 physical p. 11 and Army TB MED 507 physical pp. 56–57 preserve the public and medical-setting distinction. The prior G2 finding was accurate for the paired branch reviewed in round four. [Previous evidence review](card-redraft-evidence-3-report.md)
- **Campfire C1 remains open against the installed kit.** Army ATP 3-50.21 physical p. 125 supports the fuel distinction. Lane E’s staged NPS *Wildland fire safety for park visitors* line 23 confirms the fully extinguished, cold-to-touch endpoint. The staged article is absent from the installed manifest reviewed here. [Staged source audit](kit-audit-14-report.md)
- **Twenty-one legacy cards retain their earlier G2 flags.** The new fingerprints preserve the substantive passages. The existing findings include source-scope limits, original quote provenance and earlier protections on material outside the evidence review. The ledger links each position to its original review. [Original evidence review](cards-evidence-1-report.md)

## Matching observations

The official reviewer fingerprint changed for the 14 title edits. The other 32 cards kept their prior fingerprint despite changing their question strings because `sync.pl` leaves `asks` out of its fingerprint. The results include the raw SHA-256 of every reviewed card and identify all 32 version matches. The G3–G5 results were absent from this run’s receipt directory.

Lane E’s 298-case offline replay reports 98 correct automatic matches and zero wrong automatic matches. The exact sampled cards agree with its remaining scope observations. The avalanche draft covers planning and a companion’s post-burial response. It still reaches the model picker for `x04`, which asks about being caught in the slide. The tinder draft supplies definitions and still reaches the picker for `f03`, which asks for examples. These are picker options. Lane E ran no model selection for them.

The new packaged-ORS, wet-match, food-handling and condensate titles fit their displayed evidence. The first dry-country question still asks broadly about supplies. Its displayed scope is drinking-water preparation and selection. The legacy plant card’s new title and asks describe historical material, while its procedural fields and prior G2 disposition are preserved.

## Verification

- **Compile.** Loaded the existing Python gate entry points. No production code changed.
- **Run tested.** The exact 46 draft blobs passed the validator at `7014819` with zero problems and zero approvals. The evidence importer issued 46 fingerprint-bound G2 receipts. The runner evaluated all 46 and reported zero ready. Pipeline tests passed 12 of 12. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** Reopened the heat and campfire comparators, verified every carried position against the prior review’s exact blob and checked the existing quote provenance counts. The installed manifest digest is `7f6ac91e85b0780b326922f3e9ebe0bd6c734d71fbf69d4bc7874ea7be453934`. The [results](card-redraft-evidence-4-results.json) include the per-card fingerprints and gate verdicts. Device behavior was outside scope.
