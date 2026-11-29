# Safety sweep unit 20

Entries 286–300 from origin manifest `d17c294`. All 15 installed originals match their pinned SHA-256. Tool methods, map-symbol references and trapping legal snapshots remain metadata only. Clinical comparisons preserve condition, care tier, age and dosage form.

## Ranked comparisons

| Source and location | Original evidence and matched comparison |
| --- | --- |
| **WHO Model List of Essential Medicines (2025), p. 53** | The original prints `glucose: 75 mEq or mmol/L` and `citrate: 10 mEq or mmol/L`. Glucose has no ionic charge equivalent and citrate is multivalent in the stated salt. The visible osmolarity figure aligns with summing the printed molar values. PdfBox separately detaches the adjacent scored zinc strength from its label and indication. The 2024 WHO child guideline uses separate conditional treatment language. |
| **WHO Essential Medicines, pp. 5–6, 10 and 60** | Original p. 10 keeps the product name, salt, strength and container together. PdfBox inserts the name between the paired formulation lines. Original p. 60 keeps an mg tablet and a microgram tablet in one labeled co-package. PdfBox places the strength pair ahead of the label and next to single-product text. Pp. 5–6 retain catalogue qualifiers, and the verified ketamine row remains a formulation entry. |
| **WHO Managing Complications in Pregnancy and Childbirth (2017), pp. 177 and 346** | P. 346's ketamine example says the mass rate is equivalent to a drop rate. The printed quantities imply a 2 drops/mL set without identifying that factor in the passage. P. 177 explicitly names a 20 drops/mL set for its different postpartum-hemorrhage table. Reusing that separate factor would give a tenfold difference. The source does not establish the intended replacement. Its pp. 358–359 also explicitly require checking a drop factor in a separate procedure. |
| **WHO Managing Complications in Pregnancy and Childbirth, pp. 83–85, 177 and 333–334** | The original p. 83 table distinguishes plain and adrenaline-added formulations and binds the named weight example. Legacy text separates the plain label from its values. Pp. 84–85's different concentration ratios belong to different indications and routes. P. 177's continuation preserves a per-weight qualification rather than an absolute unit conflict. P. 334's per-site volume depends on the stock printed on p. 333, giving a page-boundary risk. |
| **WHO/ICRC Basic Emergency Care (2018), pp. 202–203, 206 and 235–237** | P. 202's pediatric anaphylaxis line gives a fixed amount without a weight band. The neighboring weight-based ceiling belongs to severe asthma. Installed Michigan MI-MEDIC (2024), p. 25, and JTS Snakebite (2026), p. 26, attach separate pediatric and indication conditions to their own clinical anaphylaxis entries. P. 206 gives a drop-based oxytocin rate without naming the administration-set factor. Its pediatric paracetamol frequency, repeated visibly on p. 236, differs from ordinary home-formulation scope in installed NHS guidance (2025). The IV ceilings on pp. 203 and 235 remain route-specific. P. 237 contains an off-crop duplicate from p. 236. |
| **WHO/ICRC Basic Emergency Care, pp. 170 and 226** | P. 170's tourniquet passage concerns ongoing provider care with additional timing and transfer conditions. On p. 226, the native coordinates of `check glucose, give` and its restriction are past the 595-point visible page boundary. Both appear visibly on physical p. 227. PdfBox brings that off-crop trauma text beside the visible pediatric airway findings. The hold targets the contaminated text layer. |

| **VA Caregiver Safe Transfer (2024), p. 1** | The tip sheet includes a professional consultation condition for precautions and adapted equipment. Installed MedlinePlus `000428.htm` describes an assisted bed-to-wheelchair transfer with a different mobility prerequisite. The two references retain their respective transfer and patient contexts. |
| **USFS Wood Handbook Fastenings (2021)** | The targeted human-health selector found no clinical first-aid or dose passage. The source concerns structural fastenings. The USFS field-injury protection excerpt was previously recorded in unit 19. |

## Per-file coverage

| # | Manifest file | Text units screened | Quantity/first-aid | Medication |
| ---: | --- | ---: | ---: | ---: |
| 286 | USFS-One-Moving-Part-2020-Part08_Sharpening.pdf | Metadata | 0 | 0 |
| 287 | USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf | Metadata | 0 | 0 |
| 288 | USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf | Metadata | 0 | 0 |
| 289 | USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf | Metadata | 0 | 0 |
| 290 | USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf | Metadata | 0 | 0 |
| 291 | USFS-One-Moving-Part-2020-Part15_Appendixes.pdf | Metadata | 0 | 0 |
| 292 | USFS-Wood-Handbook-Chapter-8-Fastenings-2021.pdf | 30 | 0 | 0 |
| 293 | USGS-Topographic-Map-Symbols.pdf | Metadata | 0 | 0 |
| 294 | USGS-US-Topo-Map-Symbols.pdf | Metadata | 0 | 0 |
| 295 | VA-Caregiver-Safe-Transfer-Tip-Sheet-2024.pdf | 1 | 0 | 0 |
| 296 | Washington-RCW-77.65.460-Trapper-Licensing.pdf | Metadata | 0 | 0 |
| 297 | Washington-WAC-220-417-020-Trapper-Reporting.pdf | Metadata | 0 | 0 |
| 298 | WHO-ICRC-Basic-Emergency-Care-2018.pdf | 237 | 82 | 115 |
| 299 | WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf | 483 | 16 | 491 |
| 300 | WHO-Model-List-Essential-Medicines-24th-2025.pdf | 74 | 3 | 1113 |

## Verification

- **Compile** is inapplicable to this evidence unit.
- **Run tested offline.** The in-scope comparator found 101 quantity or first-aid readings and 1719 medication-linked readings. The WHO catalogue's automated matches include strengths and formulations. Focused original-page checks supplied the findings.
- **Correctness checked.** Recomputed all 15 original digests. Compared exact physical page locators and selected text with the installed comparators. The Python audit unit suite ran 85 tests with 81 passing and four live-kit integration tests skipped under the current scope. Device retrieval and operational or legal application were outside scope.
