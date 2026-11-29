# Safety audit of Lane E replacement-sources batch 36

The staged FDA excerpt preserves the contamination qualifier for clean, intact eggs and the complete cooked-egg Serving section. The same frozen FDA HTML supplied the earlier Buying and Storing excerpt in [kit-audit-35](kit-audit-35-report.md).

| Review point | Evidence and disposition |
| --- | --- |
| **Clean, uncracked shells.** | FDA content current 2024-03-05, staged line 15, says “Fresh eggs, even those with clean, uncracked shells, may contain bacteria called Salmonella”. This qualifies the separate purchasing guidance on shell condition. The “Introduction” label at line 13 was supplied by the staging editor and should be treated as an editorial heading. The paragraph matches the publisher. |
| **Cooked eggs and egg dishes.** | Staged lines 17–26 preserve immediate serving, later reheating, ordinary and hot-weather time limits, and the nested party-serving provisions. The two-hour platter replenishment and longer-duration cold service on ice occur in that sublist. Keep those conditions attached to any excerpt. Installed NDSU FN579 p. 7 provides separate storage windows by food form. Installed USDA FSIS capture lines 183–211 concern power loss. |
| **Historic household egg storage.** | Installed Peace Corps M0011 physical pp. 127–128 print mismatched pairs of 12.8°C / 50°F and 10°C / 55°F. Standard conversion gives 55.04°F and 50°F, respectively. These arithmetic checks support the prior discrepancy finding. FDA cooked-serving evidence provides no validation of the older shell-egg storage practice. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** The 2,571-byte stage matched its manifest, report and review copy. The frozen HTML reused from batch 21 matched its SHA-256. All nine publisher lines matched after normalization. The six serving bullets matched at depths 1, 1, 1, 2, 2 and 2. The scoped comparator used 234 full-scope texts of 301 installed entries and returned no strict leads. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the serving context and bullet structure directly against FDA HTML, and inspected the installed NDSU, FSIS and Peace Corps anchors. Phone retrieval was outside scope.
