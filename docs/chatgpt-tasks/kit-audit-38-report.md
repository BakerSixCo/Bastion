# Safety audit of Lane E replacement-sources batch 24

The staged NHLBI stroke excerpt matches the frozen publisher page and restores the immediate-action sentence that the installed high-blood-pressure extract interrupts.

| Review point | Staged evidence | Installed comparison and disposition |
| --- | --- | --- |
| **Recognition and immediate action** | NHLBI *Stroke Symptoms*, May 2023, staged lines 12–34. The wider sudden-sign list precedes the FAST mnemonic. Line 34 keeps the emergency call in the same sentence as the signs. | Installed NHLBI *Living With High Blood Pressure*, lines 160–161, inserts a glossary definition after the signs and before the action. Retain the earlier hold on that interrupted passage. Installed MedlinePlus *Stroke*, `000726.htm`, When to Contact a Medical Professional, independently confirms the emergency trigger. FAST is a recognition aid and the excerpt gives no basis for ruling out stroke when one of its signs is absent. |
| **Transient signs and transport** | The staged text includes both suspected TIA and stroke. Line 36 gives ambulance transport and excludes self-driving or having another person drive. | Installed MedlinePlus *Transient ischemic attack*, `000730.htm`, When to Contact a Medical Professional, explicitly preserves urgency even if symptoms go away. Keep that source available alongside the excerpt. The U.S. emergency number and ambulance context should travel with their source. The excerpt supplies no observation interval or treatment eligibility window. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** The 2,028-byte staged file matched the intake manifest, report and review copy. Its frozen HTML matched the source hash, and all 14 staged source lines matched after whitespace and markup normalization. The Python suite passed 81 cases with four live-kit skips.
- **Comparator run.** The scoped comparison used 234 full-scope installed texts out of 301 inventory entries and found no strict candidates. The emergency action and transient-symptom conditions were checked directly.
- **Correctness checked.** Verified the installed NHLBI reading-order defect and both MedlinePlus archive articles. No clinical implementation, app ingestion or device retrieval was tested.
