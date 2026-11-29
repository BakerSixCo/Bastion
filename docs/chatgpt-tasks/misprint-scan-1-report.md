# Printed medication unit and arithmetic audit

The original PDFs confirm a thousandfold ceftriaxone discrepancy for penetrating brain injury, an implausible kilogram-denominated dopamine rate, and three dose or calculation inconsistencies in the gated adult anesthesia chapter. Records below give evidence for source review.

## Confirmed printed findings, highest consequence first

| Priority | Document and physical PDF page | Verbatim evidence | Comparison |
|---:|---|---|---|
| 1 | `JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf`, p. 20, Appendix B, printed p. 20. | `Penetrating brain injury Ceftriaxone 2mg IV q24h.` The same printed amount appears in the separate penetrating spinal cord line. | Installed `JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf`, p. 8, gives `Ceftriaxone 2 gm IV/IO every 24 hours` in the penetrating TBI prophylaxis section. The shared IV route, interval and brain-injury indication give a 1,000-fold discrepancy. The original 2026 PDF contains both mg strings. The spinal row repeats the printed scale and lacks an independently matched spinal peer. |
| 2 | `Special-Operations-Forces-Medical-Handbook-2001.pdf`, p. 414, printed 5-145. | `dopamine (2.5 kg/minute)` | The source explicitly uses kilograms as the mass numerator of a medication infusion rate. This equals 2,500,000 mg per minute as printed. The intended value and unit are unverified. The generic detector found this exact passage without a source override. |
| 3 | Gated SOF 2001, pp. 424–426, Tables 5-10 and 5-12. | P. 425 loading column `Midazolam 50 - 150 mcg/kg`. P. 426 example `Induction: midazolam (1 mg/kg)`. | The chapter links the adult IV induction example to its loading-dose table. The example equals 1,000 mcg/kg, 6.67 times the top of the loading range. Separate maintenance and incremental entries stay distinct. |
| 4 | Gated SOF 2001, p. 427, printed 5-158. | `960 mg/hr divided by 5 mg/ml (concentration) = 192 mg/hr` | The numerical quotient is 192. The printed operands cancel mass and leave volume per time. The original page assigns mass per time to the result. |
| 5 | Gated SOF 2001, p. 427, next equality. | `192 mg/hr divided by .5 (first 30 minutes) = 96 ml` | Literal division gives 384 with the stated left-side unit. The line also switches from a mass rate to a volume. The calculation screen recovered this equality separately from the preceding one. |

## Other verified source review leads

- **Penicillamine route and scale.** `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf`, p. 97, printed A-5, Table A-1 shows `1 gm IV qd or 0.9 mg` followed by `PO q 4-6 hrs` on the D-Penicillamine row. The raw routes and intervals differ. WHO EML (2025), pp. 9 and 66, lists `penicillamine Solid oral dosage form: 250 mg.` Installed MedlinePlus `medlineplus.gov/druginfo/meds/a618021.html`, revised April 15, 2018, describes capsules and tablets taken by mouth. The local comparison supports a route review. The oral product strength is distinct from an administered regimen, and a matched same-indication local IV value was unresolved.
- **Tranexamic acid fixed amount and ceiling.** WHO *Managing Complications in Pregnancy and Childbirth* (2017), p. 177, printed S-33, gives `IV (slowly): 1 g` and `Not more than 10 mg per kg body weight, three to four times daily` in the same row. The latter is weight-based. If it governs each administration, the fixed amount meets that ceiling at 100 kg. The two columns leave that applicability unresolved. The automated comparison had dropped the weight denominator.
- **Ketamine drop equivalence.** WHO obstetrics 2017, p. 346, gives `200 mg in 1 L dextrose at` and `2 mg per minute (i.e. 20 drops per minute).` Its printed mass concentration and rate imply a volume flow that would require 2 drops/mL for the stated equivalence. The set factor is unstated in the passage, so the intended correspondence is unresolved.
- **Small flow-rate arithmetic difference.** HHS *The Ship’s Medicine Chest* (2003), p. 55, printed 1-29. The displayed fraction has numerator `1000 ml x 10 drops/ml`, denominator `150 min`, and result `65 drops/min`. That expression evaluates to approximately 66.7 drops/min. The preceding prose describes the duration as approximate and gives no rounding rule for the displayed calculation.

## Whole-kit comparison review

The scan visited all 145 installed documents, including gated and historic files. It extracted 4,129 medication-linked readings for 405 names, including 117 additional amounts tied to a printed medication, route and schedule on one physical line. The 364 route, drug, normalized unit and role groups yielded 115 review pairs in 13 drug-route families. Zero pairs had every regimen condition encoded. Original-source review established the matched penetrating-brain finding above despite the incomplete encoded condition fields. The kilogram screen found one lead, the arithmetic screen found two, and the explicit same-line mass-equivalence screen found zero.

| Group | Source review |
|---|---|
| Ceftriaxone | Both current p. 20 occurrences are printed. The separately matched TBI peer supplies the comparison for the brain injury row. SOF p. 118's neighboring 9 gm line belongs to nafcillin. |
| Folic acid | WHO Pregnancy pp. 191, 270 and 295 assign 60 or 120 mg to iron. The separate folate values and the p. 213 antiepileptic-treatment context stay with their own rows. |
| Ketamine and succinylcholine | SOF p. 425 assigns the apparent small ketamine amounts to sufentanil and the apparent small succinylcholine infusion amount to vecuronium. |
| Enalapril, epinephrine, fentanyl and ibuprofen | Adjacent lisinopril, clonidine, diphenhydramine or hydromorphone amounts had been assigned to another drug. SOF pp. 180, 414 and 420 and JTS Analgesia and Sedation p. 10 identify the independent amounts and timing. |
| Meropenem | The repeated small value on USAMRIID PDF p. 78 belongs to minocycline. The scanner attributed it to the neighboring medication. |
| Fomepizole | WHO EML p. 10 explicitly presents two injection concentrations in different formulations and container sizes. |
| Naloxone | Army TB MED 508 p. 77 discusses suspected intoxication. JTS Prolonged Casualty Care p. 32 discusses dilution and titration while managing analgesia. |
| Penicillamine and tranexamic acid | The original tables contain the expressions. Route and weight/maximum qualifiers change the interpretation, as detailed above. |

## Reproduction and validation

```powershell
$kit = 'C:/Users/owner/StudioProjects/Bastion/tools/kit'
$python = 'C:/Users/owner/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
& $python -B tools/safety-audit/misprint_scan.py $kit
$env:BASTION_AUDIT_KIT = $kit
& $python -IB -m unittest discover -s tools/safety-audit
```

- **Compile and run tested.** The integrated Python comparator completed on all installed sources. The scan uses printed mass families, normalized dimensions, stated conditions and exact source spans.
- **Correctness tested.** All 85 Python tests passed, including both recall gates, prior safety selectors and the new value, unit, conversion and attribution checks. Independent replay verified all 230 pair excerpts and the three calculation or kilogram hits at their recorded offsets. The high-priority findings were checked against the original PDFs.
- **Untested.** Live device behavior and image-only sources beyond the visually reviewed examples. Glued columns, rare terminology and unspecified medication conditions limit automated recall and attribution.

Changed files are the medication comparison, arithmetic and kilogram screening modules, their Python tests and this report.
