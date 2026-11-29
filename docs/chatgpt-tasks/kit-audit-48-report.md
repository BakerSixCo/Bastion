# Safety audit of Lane E replacement-sources batch 50

The staged FDA excerpt verifies a product-specific storage exception to the opened-pen wording in [ZIM sweep 11](zim-safety-sweep-11-report.md). The evidence is suitable for review with its product and temperature conditions attached.

| Review point | Evidence and disposition |
| --- | --- |
| **Toujeo storage.** | FDA/CDER *FDA-Approved Insulin Products*, physical p. 14, places “In-use pens (opened): Store at room temperature below 86 degrees F for up to 56 days. Do not refrigerate after first use.” under “Toujeo (insulin glargine 300 units/mL)”. Staged line 15 matches both sentences after normalization. The product heading and the preceding unopened entry identify the SoloStar and Max SoloStar pens. |
| **Different glargine pen.** | Physical p. 12 puts the opened Lantus SoloStar pen under its own storage entry and gives 28 days at the same room-temperature ceiling. Archived MedlinePlus `a600027.html` lists Toujeo at decoded line 174 and gives a blanket opened-pen limit of 28 days at line 143. That wording could prompt premature disposal of the specified Toujeo pen. The archived NHS long-acting storage article at decoded line 15 independently conditions room-temperature storage on brand. |
| **Emergency scope and attribution.** | The installed FDA emergency extract at line 25 covers manufacturer-supplied vials or cartridges under its specified emergency conditions. The staged source is a separate U.S. pen storage entry. Its Markdown subheading is editorial. September 22, 2026 matches the PDF creation metadata, and the excerpt makes no claim about a printed edition date. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** The 921-byte excerpt matched the Lane E stage manifest, review copy and branch report. The 387,604-byte original matched its pinned digest. PDFium located the exact excerpt and checked the separate Lantus entry. The scoped scanner used 234 eligible installed full-text sources and returned one medication lead and zero strict disagreements. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified both PDF page positions, the archived MedlinePlus and NHS lines, and the installed FDA emergency scope. The staged excerpt contains the two original storage sentences. Device retrieval and app ingestion were outside scope.
