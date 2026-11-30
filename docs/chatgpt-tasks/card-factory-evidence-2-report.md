# G2 review of card factory batch two

All five drafts at `759103d0c39d5347a4c3f3844315408af8f4b429` passed G1. Home fire escape, tornado shelter, and wildfire evacuation and smoke cleared G2. Two drafts need scope review, and the six-gate runner reported zero ready.

| Draft | G2 | Evidence finding |
| --- | --- | --- |
| Asthma action plan | Flagged at A2 | The persistent red-zone branch relies on written plan instructions. Three enrolled help requests explicitly lack access to that plan. The EPA form also separates this branch from immediate danger signs. |
| Electrical fault and shock safety | Flagged at A1 | An enrolled question reports a shock and fall. The explicit emergency triggers depend on nonresponse, breathing trouble or continuing contact. Installed MedlinePlus Electrical injury includes injuries from falls and directs emergency contact after electrical injury. |
| Home fire escape planning | Passed | Two installed USFA handouts support the clear and blocked exit branches, stairs, the outdoor meeting point and practice. |
| Tornado shelter | Passed | NWS Tornado Safety physical pp. 1–2 supports warning-stage action, the mobile-home branch, and the home, school and work choices. |
| Wildfire evacuation and smoke | Passed | USFA local evacuation instructions and EPA smoke protection have separate conditions. FEMA supports the hazard of a blocked evacuation route. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** The runner validated all five exact Git blobs with the validator from origin `5fb4c09` and used the corresponding G2 results and manifest digest. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-factory-evidence-2-ledger.md) covers 28 positions and all 39 submitted quotations across 10 manifest-matched source files. PDFium matched 36 PDF quotations, Poppler matched the remaining electrical checklist quotation, and the two Markdown quotations matched directly. The historic Navy source has an unrecorded edition and source URL. Its cited training material was assessed alongside the Army and public electrical guidance. The [results](card-factory-evidence-2-results.json) preserve hashes, source locations and gate outcomes.
- **Pending.** G3, G4, G5 and G6 receipts were absent for all five drafts. Device matching was outside this review.
