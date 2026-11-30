# G2 review of five round-six drafts

All five drafts at `6b494709a00cd5c7bf82245c29acd425b86c4f86` passed G1 and G2. All five have nonpassing G6 results and await G3–G5. The six-gate runner reported zero ready.

| Drafts | Evidence result |
| --- | --- |
| Heat exhaustion and heat stroke | The two blobs match the matching revision at `dbecb5d` byte for byte. The paired public fluid instruction still matches FEMA P-2064 physical p. 11. Army TB MED 507 physical pp. 51 and 57 supplies the separate medical context. |
| Campfire hazards | The earlier source gap clears in C1. Installed Army ATP 3-50.21 physical pp. 118 and 125 supports the vegetation and fuel distinctions now in the conflict note. The submitted warning scope remains a permitted wood campfire. |
| Primary lithium cells | The title, questions and single advice line now use the primary-cell scope. Navy NEETS Module 01 physical pp. 96–97 explicitly supplies that scope and the listed precautions. The former phone-screen question is a coverage gap in Lane E's replay. |
| Avalanche planning and companion response | The displayed planning and companion-burial answer and quotations match the prior evidence review. The questions now distinguish those cases. Lane E's replay reports that the caught-in-a-slide question dropped the companion-only picker option. |

## Verification

- **Compile.** Loaded the existing Python gates. No production code changed.
- **Run tested.** The normal runner verified all five exact blobs with the validator pinned from `4a62ef8`, imported the five fingerprint- and byte-bound G2 receipts and read the exact G6 evidence from the 107-card review. The pipeline suite passed 34 tests. The safety-audit suite passed 81 and skipped four.
- **Correctness checked.** The [ledger](card-redraft-evidence-5-ledger.md) covers 38 positions and 49 quotes. PDFium matched 46 records and Poppler's column reading order matched the remaining three heat-table records. The [results](card-redraft-evidence-5-results.json) include the current raw hashes and gate decisions. Device matching was outside this evidence run.
