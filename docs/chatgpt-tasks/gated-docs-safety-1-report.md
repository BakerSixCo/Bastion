# Owner-gated kit safety audit

**Tested on Windows with Python.** All eight owner-gated files were present outside the local manifest and supplied text. The corpus run read all 145 kit documents. The most urgent finding is the printed medication unit on PDF p. 414 of the SOF Medical Handbook.

The comparator ran the prior quantity and first-aid selectors on each gated source and searched for dated peers under the same encoded conditions. The newest matching peer may be earlier than the gated text. The dosing audit used the same population, route, indication, timing and formulation gates as the previous report. It found no fully matched automated gated-dose group. Manual review checked selected clinical passages and layout issues the recognizers leave unresolved.

The recommendations are source dispositions for Claude and the owner. The review considered general clinical and field safety material. Communications tactics, other operational material and specialist biological procedures remained outside the finding scope.

## Highest-priority safety findings

| Priority | Gated statement | Finding | Matched setting or verification | Exact extracts |
|---:|---|---|---|---|
| 1 | SOF infusion unit | Printed unit defect | The literal unit in the dopamine entry lacks a usable drug-dose numerator. The visual page crop and the two caches and direct PDF extraction agree. The catalogue strength and other clinical indications in the kit cannot establish the intended unit. | Q1 |
| 2 | SOF plain lidocaine infiltration ceiling | Matched upper-limit difference | The plain 1% and 50 cc statements imply 500 mg. The WHO 2017 comparison gives 4 mg/kg and 240 mg in its 60 kg illustration. The WHO episiotomy page links back to the local-anaesthesia table. The initial infiltration amounts overlap. This finding concerns the ceiling, with the adult example weight held explicit. | Q2–Q5 |
| 3 | SOF snakebite suction and circulation restriction | Conflicting field guidance | The 2001 text allows device suction in a remote setting and a constricting band in its neurotoxic subset. JTS Snakebite 2026 rejects venom extractors and constricting bands in the matched snakebite scope. Its separate pressure-immobilization section on p. 82 describes a distinct intervention. | Q6–Q9 |
| 4 | SOF antivenom reaction escalation | Different IV method and escalation threshold | The 2001 text entertains slow IV administration with severe signs. The 2026 JTS antivenom reaction protocol requires an initial IM step and puts supervised IV/IO infusion after inadequate response. The finding concerns the escalation route and trigger. | Q10–Q11 |
| 5 | Army Survival activated charcoal | Large absolute-dose divergence under intersecting scope | The gated 2018 field-ingestion passage is broad. Army Chemical Casualties 2016 gives a very different range in a specific toxicant-exposure section. The passages overlap in the prehospital ingestion scenario. Different roles and toxicants limit claims about general dose parity, and the numerically larger source is earlier. | Q12–Q13 |
| 6 | Cold Weather Operations freezing-point label | Internal unit defect | The source pairs 32 °F with 5.68 °C. Exact conversion gives 0 °C for 32 °F. Direct original PDF text extraction agrees with PdfBox. This is independently checkable without inferring treatment conditions. | Q14 |
| 7 | Cold Weather Operations sleeping-bag ranges | Two internal unit defects | The patrol bag's 30 to 50 °F endpoints convert to about −1.11 to 10 °C. The intermediate bag's −10 to 30 °F endpoints convert to about −23.33 to −1.11 °C. The paired printed Celsius ranges differ. The Army TB MED 508 system-wide rating describes a different scope from individual components. | Q28–Q29 |
| 8 | Cold Weather Operations deep frostbite | Conditional field-rewarming divergence | The gated 2025 text delegates thawing to a physician. TB MED 508 2026 gives a field treatment branch for delay to definitive care, with injury and refreezing constraints. The delayed-care subset is the conflict. A quick evacuation or possible refreezing has a separate condition. | Q15–Q17 |
| 9 | Army Survival longer-boil altitude cutoff | Matched numeric disagreement | The same longer duration starts at different explicit cutoffs. The CDC 2024 file is newer than the gated Survival 2018 file. EPA 2026 gives inconsistent paired length labels in the prior audit and was unresolved for this comparison. | Q18–Q19 |

## Qualified comparisons

| Gated reading | Peer and disposition of the comparison |
|---|---|
| Army Survival pressure release after elapsed time | The isolated-care passage offers release by a victim or buddy, Q20. TCCC 2026 reserves removal to medical personnel, Q21, and JTS PCC 2021 PDF p. 18 describes monitored conversion. Pressure release, complete removal and trained conversion are distinct actions. The two-hour lay trigger warrants review. |
| Army Survival bath temperature | The 2018 and 2026 ranges overlap, Q22 and Q23. The older upper band extends above the newer field-management range. |
| Army Survival sea-level boil | The explicit sea-level reading differs from Army TB MED 577 2010, Q24 and Q25. Pathogen claims and intended field setup differ. The newer civilian CDC source also has a general one-minute reading. |
| SOF naloxone | The older human IV overdose reading differs from the WHO/ICRC starting regimen, Q26 and Q27. JTS PCC 2021 PDF p. 34 includes the SOF amount in a different described reversal range, so this is protocol variation with unresolved titration and severity. |

## Document dispositions

| File and edition | Quantity and first-aid candidates | Medication-linked candidates | Recommendation | Evidence basis |
|---|---:|---:|---|---|
| Special-Operations-Forces-Medical-Handbook-2001.pdf (2001 (title imprint)) | 838 | 1035 | Exclude from general AI answers | The printed unit and several matched hazards recur on PDF p. 414, and the upper-limit comparison adds p. 158. A two-page trim would address the strongest located examples and leave substantial unresolved material. |
| Army-ATP-3-50.21-Survival-2018.pdf (2018) | 59 | 9 | Trim cited passages | Review p. 52 and the cutoff on p. 68 as priorities. Also review pp. 23 and 51 for pressure-release and rewarming scope. The ingestion passages at pp. 43 and 113 remain unpaired. Preserve other sections for owner review. |
| Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf (2025) | 0 | 0 | Trim cited passages | PDF pp. 30, 61–62 contain temperature-unit defects and the delayed-care divergence. Local clinical scope review established these findings despite zero recognized machine candidates. |
| Army-TC-3-21.76-Ranger-Handbook-2025.pdf (2025) | 11 | 0 | Keep in reviewed scope | Its military iodine passage at pp. 323–324 and Army Unit Field Sanitation C2 2025 p. 59 describe the same issued-product setting. No matched basic first-aid discrepancy was confirmed. |
| Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf (2025-07-31 (PDF p. 3)) | 0 | 0 | Keep in reviewed scope | PDF p. 152 grounding and electrical-shock material was spot-checked. The Navy shipboard passage concerns a different equipment setting. No like-for-like conflict surfaced. |
| Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf (October 2026 update for 2026–27 (PDF p. 2)) | 0 | 0 | Keep as dated | The p. 14 visibility passage specifies pheasant season and particular stocked properties. Idaho Moose/Sheep/Goat p. 15 and Big Game p. 125 corroborate the p. 21 lead-fragment handling caution. |
| NOAA-Weather-Radio-Stations-US.md (2026-11-22 source snapshot (Markdown line 3)) | 0 | 0 | Keep as dated | Verified 1,035 distinct station records and 6,516 county-to-station frequency pairs with zero internal mismatches. The SAME companion file agrees on channel frequencies. Station operation is a dated record. |
| USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf (2025-11, 10th edition (PDF p. 1)) | 220 | 237 | Exclude from general AI answers pending scoped review | Generic first-aid terms and basic clinical context produced no matched comparison. Broad dose and first-aid candidates remain unresolved and provide insufficient evidence for general answer eligibility. |

## Verification and limits

- Python compilation and execution passed. The four new tests checked source selection, latest comparable edition, unresolved contexts and tied editions.
- Three automatic quantity/first-aid candidates were retained for source review. The quoted machine candidates were independently replayed against their page offsets. Manual findings cover clinical units, clipped paragraphs and comparable care protocols that the automatic role matching did not resolve.
- Counts include unresolved candidates. The broad specialist biological guide counts do not support a clinical verdict. Documents with zero machine hits received source-specific checks where the task applied.
- Device build, retrieval and display were outside this PC run. The source kit, manifest and authored cards/flows were read-only.

Run the reportable comparator with Python from this worktree.

```powershell
python -B -m unittest discover -s tools/safety-audit -p test_gated_compare.py -v
python -B tools/safety-audit/gated_compare.py 'C:\Users\owner\StudioProjects\Bastion\tools\kit'
```

## Verbatim excerpts

**Q1. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 414 · 2001 · owner-gated · PdfBox cache · offset 1958

```text
dopamine (2.5 kg/minute)
```

**Q2. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 158 · 2001 · owner-gated · PdfBox cache · offset 115

```text
1% Lidocaine without epinephrine
```

**Q3. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 158 · 2001 · owner-gated · PdfBox cache · offset 782

```text
Remember not to administer more than 50cc of Lidocaine total
```

**Q4. WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf** · PDF p. 83 · 2017 · PdfBox cache · offset 128

```text
(mg/kg of body weight) 60 kg Adult (mg) 
Lidocaine 4 240
```

**Q5. WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf** · PDF p. 417 · 2017 · PdfBox cache · offset 696

```text
about 10 mL 0.5% lidocaine solution (page C-57).
```

**Q6. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 414 · 2001 · owner-gated · PdfBox cache · offset 344

```text
Suctioning the bite site (NOT with mouth) within minutes after bite is reasonable if remote from hospital 
 care.
```

**Q7. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 414 · 2001 · owner-gated · PdfBox cache · offset 767

```text
Neurotoxic bites only: apply
```

**Q8. JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf** · PDF p. 27 · 2026 · PdfBox cache · offset 3138

```text
DO NOT use venom extractors
```

**Q9. JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf** · PDF p. 27 · 2026 · PdfBox cache · offset 3038

```text
DO NOT apply constricting bandages, tourniquets, or other circulation-reducing intervention!
```

**Q10. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 414 · 2001 · owner-gated · PdfBox cache · offset 3950

```text
slowly by IV.
```

**Q11. JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf** · PDF p. 26 · 2026 · PdfBox cache · offset 2772

```text
intravenous or intraosseous infusion administered as per standard 
protocols if the patient fails to
```

**Q12. Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 52 · 2018 · owner-gated · PdfBox cache · offset 2599

```text
taking about 1 gram 
(0.04 ounce) of activated charcoal.
```

**Q13. Army-ATP-4-02.85-Chemical-Casualties-2016.pdf** · PDF p. 108 · 2016 · PdfBox cache · offset 1105

```text
recommended dosage is 30 to 100 grams
```

**Q14. Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf** · PDF p. 61 · 2025 · owner-gated · PdfBox cache · offset 2334

```text
below 32°F (5.68°C)
```

**Q15. Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf** · PDF p. 62 · 2025 · owner-gated · PdfBox cache · offset 3268

```text
Do not try to thaw deep frostbite; let the physician do it.
```

**Q16. Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf** · PDF p. 50 · 2026 · PdfBox cache · offset 840

```text
Field treatment of frostbite, greater than 2 hours from definitive care
```

**Q17. Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf** · PDF p. 50 · 2026 · PdfBox cache · offset 1027

```text
Rapidly rewarm in water heated and maintained between 98.6-102.2 °F (37-39 °C)
```

**Q18. Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 68 · 2018 · owner-gated · PdfBox cache · offset 1390

```text
If above 8,000 feet, the boiling time should be extended to 3 minutes.
```

**Q19. CDC-Make-Water-Safe-During-an-Emergency-2024.pdf** · PDF p. 1 · 2024 · PdfBox cache · offset 663

```text
At elevations above 6,500 feet,

boil for 3 minutes.
```

**Q20. Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 23 · 2018 · owner-gated · PdfBox cache · offset 721

```text
If isolated, the victim 
or buddy should release the pressure from the tourniquet after two hours, and then retighten if blood loss 
continues.
```

**Q21. Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 62 · 2026-03-23 · PdfBox cache · offset 3272

```text
TQs should never be removed except by medical personnel at a higher role of care.
```

**Q22. Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 51 · 2018 · owner-gated · PdfBox cache · offset 1072

```text
between 99 and 109° Fahrenheit
```

**Q23. Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf** · PDF p. 51 · 2026 · PdfBox cache · offset 543

```text
98-104 °F (37-40 °C)
```

**Q24. Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 68 · 2018 · owner-gated · PdfBox cache · offset 1293

```text
Bringing water to a rolling boil for one minute at sea
level will kill all waterborne pathogens.
```

**Q25. Army-TB-MED-577-Field-Water-Supplies-2010.pdf** · PDF p. 39 · 2010 · PdfBox cache · offset 774

```text
To be effective in killing most disease-producing organisms, 

the water must be held at a rolling boil for 5 min at sea level.
```

**Q26. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 419 · 2001 · owner-gated · PdfBox cache · offset 1572

```text
Rx: Naloxone, 0.8 mg/70 kg slowly administered by IV.
```

**Q27. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 205 · 2018 · PdfBox cache · offset 1451

```text
IV: 100 mcg single dose
```

**Q28. Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf** · PDF p. 30 · 2025 · owner-gated · PdfBox cache · offset 1435

```text
30° to 50°F (–1°C to –15°C)
```

**Q29. Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf** · PDF p. 30 · 2025 · owner-gated · PdfBox cache · offset 1535

```text
–10° to +30°F (–10°C to –1°C)
```
