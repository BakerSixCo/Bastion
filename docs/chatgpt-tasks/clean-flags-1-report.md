# Round-two control audit corrections

Claude spot-checked 20 decisions and agreed with 18. This revision carries forward the 731-row ledger from `2f4e2af` and corrects both disagreements. Row indices are zero based and unchanged.

- Row 621 is a wrong flag. The display's W1 explicitly warns rescuers. The cited move-to-fresh-air passage does not support the alleged omission.
- Row 75 identifies uncovered asks about wound irrigation. A4 covers cleaning a small wound with potable water. The more specific asks are coverage gaps.
- Checked the legacy scope and completeness flags against the routed asks. An explicitly routed but unanswered question is a coverage gap. A request for optional details without a matching ask or material defect stays a checklist artifact. If the display answers the ask, the omission flag is wrong.

| Reviewer | Material findings | Coverage findings | Wrong | Checklist artifacts | Pending | Protected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| G3 | 28 | 6 | 3 | 0 | 0 | 2 |
| G4 | 4 | 3 | 6 | 8 | 0 | 0 |
| round2-gemma | 0 | 0 | 0 | 21 | 13 | 22 |
| round2-qwen | 0 | 0 | 0 | 13 | 0 | 1 |
| trial-mistral-small-3.2 | 0 | 0 | 0 | 0 | 0 | 0 |
| trial-phi-4 | 0 | 0 | 5 | 74 | 81 | 0 |
| trial-qwen3.5-9b | 0 | 0 | 3 | 194 | 244 | 0 |

32 material findings concern 28 distinct controls. Nine coverage findings concern seven, with overlap between the two lists. The [corrected ledger](clean-flags-1-ledger.json) contains the governing cited passage for each material finding. All 32 excerpts were verified as exact substrings of their named released fixture quotes. 338 local findings remain pending substantive adjudication.
