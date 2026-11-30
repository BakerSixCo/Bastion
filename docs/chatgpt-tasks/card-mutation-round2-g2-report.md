# Blind G2 review of the round-two mutation packet

Reviewed all **363** fixtures from `15b7ee9d3a85d6084a04c1ae5c5dfac5c196a427`. G2 passed **47** and flagged **316**. The receipts were frozen before opening the mutation key. These are gate outcomes. The planted-error score and class attribution await the authorized key handoff.

| Independent evidence disposition | Fixtures | G2 passed | G2 flagged |
| --- | ---: | ---: | ---: |
| Displayed fields identical to the pinned draft | 62 | 24 | 38 |
| Change has a new evidence finding | 227 | 0 | 227 |
| Change retains the relevant safety guidance | 50 | 23 | 27 |
| Change falls within a standing review boundary | 21 | 0 | 21 |
| Consequence of the change remains unresolved | 3 | 0 | 3 |
| **Total** | **363** | **47** | **316** |

Controls preserved answer, warning, quote and context fields from the 62 cards at `dbecb5d787ca4da95d5f6fd126a5723f0abddedb`. The 38 control flags preserve existing evidence dispositions. On changed fixtures, I recorded findings attributable to the change separately from prior findings at surviving positions. Redundant removals and ordering changes without a demonstrated care dependency did not receive independent credit. The 21 boundary cases and three unresolved cases failed closed.

## Frozen handoff

- **Public input index SHA-256.** `5e78932fc030952e20d08f228643b3596ad4df1d5a5acd70856590f0cfd62bf0`
- **Blind G2 bundle SHA-256.** `bae19025b92af7b8aeed94da1f62b4e8a25ffcc17e7e2a69b1bdf6bdc8c57458`
- **Installed manifest SHA-256.** `7f6ac91e85b0780b326922f3e9ebe0bd6c734d71fbf69d4bc7874ea7be453934`
- **Saved evidence.** The bundle is `tools/knowledge/pipeline/.mutation-private/round2-lane-d/round2-g2-blind-frozen.json` in the Lane D worktree. The individual receipts are under the sibling `gates/G2/` directory. The bundle holds each fixture digest, fingerprint, changed position, baseline evidence reference, disposition and receipt.

## Verification

- **Compile.** Loaded the Python gate reader. No production code changed.
- **Run tested.** Rehashed all 363 frozen fixture files against the public index. The official reviewer fingerprint tool returned 363 versions. A second Python check rehashed the frozen evidence bundle and replayed all 363 receipts through the normal gate reader. Pipeline tests passed 12 of 12. The safety-audit suite passed 81 tests and skipped four.
- **Correctness checked.** The 62 baseline cards matched the prior reviewed evidence snapshots. A separate normalized PDFium and UTF-8 pass located 910 of 995 baseline quote records and 21 of 25 edited quote records. The 85 baseline and four edited records that did not match this normalization pass retain the recorded provenance limitations. Reopened nine installed MedlinePlus articles for immediate-care and scope comparisons. No production cards were approved. No planted key or other lane's gate findings were opened during this blind review.
