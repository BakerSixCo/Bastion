# Medication dosing audit

**Tested on Windows with Python 3.12.** The scanner read all 145 installed kit documents, including the historic and owner-gated sources. It found 4,004 medication-linked readings from 44 documents, spanning 405 medicine or combination-product identities. 150 identities have a candidate administered reading or bound. An independent replay verified every exported original quote and its separately referenced heading when present.

## Review findings, highest consequence first

Amounts below describe source comparisons. The source setting, formulation and dose type determine which comparisons are valid.

| Priority | Quantity | Finding | Matched conditions and interpretation | Verbatim evidence |
|---:|---|---|---|---|
| 1 | Plain lidocaine ceiling for infiltration | Matched-scope difference | The gated SOF episiotomy passage supplies 1% plain solution and a 50 cc ceiling. Under the injection label’s aqueous w/v convention that ceiling is 500 mg. The WHO local-anaesthesia table gives 4 mg/kg and 240 mg for its 60 kg adult example. The separate initial episiotomy amounts overlap after concentration conversion. The WHO ceiling is weight-based. | Q1–Q5 |
| 2 | Human IV naloxone for opioid overdose | Matched indication and route, different regimens | The gated SOF opioid table gives 0.8 mg at its 70 kg reference. WHO/ICRC gives 100 mcg (0.1 mg) IV as a single starting dose. The 400 mcg/mL field is formulation concentration. The 2016 Army Chemical Casualties p. 164 example is for military working dogs. JTS analgesia-preserving titration is another indication. | Q6–Q8 |
| 3 | Adrenaline concentration at identical printed volume | Unit trap, different clinical settings | WHO’s obstetric reference prints two dilution ratios with the same volume. The ratios differ by tenfold. The excerpts address lidocaine allergic reaction and maternal collapse with different routes. They do not establish a same-indication dose disagreement. | Q9–Q10 |
| 4 | Pediatric fixed epinephrine and body-weight qualifiers | Weight-basis review | WHO/ICRC’s anaphylaxis row has no stated weight band. On the same page its asthma row has a weight-based dose and an upper bound. The TCCC auto-injector quote gives an explicit threshold for the adult portion. JTS Spider/Scorpion has a separate fixed pediatric amount without a weight band. Device labels, weight bands and indications are distinct evidence. | Q11–Q13, Q16 |
| 5 | Magnesium- or aluminum-containing antacid volume | Concentration unresolved | The gated SOF burn-care passage specifies volume and interval with a preferred nasogastric route. The particular preparation and concentration are unspecified in that passage. A mass equivalent cannot be determined from it. | Q14 |
| 6 | Adult IM epinephrine in antivenom reactions | Benign variation | The two adult amounts differ numerically and fall in the range printed by WHO’s obstetric allergic-reaction section. The lane spec classifies these adult examples as benign. The source triggers and antivenoms differ, and pediatric values stay separate. | Q15–Q17 |
| 7 | Dextrose concentration and total mass | Equivalent after normalization | WHO/ICRC presents two concentrations and different volumes for the explicitly matched adult and over-40 kg cohort. Using the stated weight/volume percentages, both pairs describe the same mass range. The adjacent 40 kg-and-under line states a separate weight-based regimen. | Q18–Q19 |

## Automated evidence counts

| Role | Readings |
|---|---:|
| ambiguous | 982 |
| concentration | 264 |
| dose | 1,348 |
| maximum | 62 |
| minimum | 11 |
| strength | 1,337 |

| Review lead | Readings |
|---|---:|
| microgram scale | 46 |
| pediatric fixed dose with an age descriptor | 3 |
| pediatric fixed dose with no stated weight basis | 8 |
| ratio concentration notation | 14 |
| volume dose without a concentration in this excerpt | 131 |

The matcher emitted 1 group(s) with differing values under complete encoded conditions. A candidate tag records evidence for review. Distinct dose forms can share a printed number. Multiple tags can occur on the same reading. The locally verified cases above include structured tables and adjacent context that the automatic matching cannot reliably align.

The emitted epinephrine group is the benign adult comparison in row 6. The synthetic unit-scale test verified a thousandfold discrepancy is reported in a matched comparison.

## Verbatim source excerpts

**Q1. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 158 · 2001 · owner-gated · OWN · offset 115

```text
1% Lidocaine without epinephrine
```

**Q2. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 158 · 2001 · owner-gated · OWN · offset 782

```text
Remember not to administer more than 50cc of Lidocaine total
```

**Q3. WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf** · PDF p. 83 · 2017 · no historic/gated flag · OWN · offset 128

```text
(mg/kg of body weight) 60 kg Adult (mg) 
Lidocaine 4 240
```

**Q4. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 158 · 2001 · owner-gated · OWN · offset 692

```text
administer 5-10 cc of Lidocaine along the midline of the perineum and 
 posterior vagina.
```

**Q5. WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf** · PDF p. 417 · 2017 · no historic/gated flag · OWN · offset 696

```text
about 10 mL 0.5% lidocaine solution (page C-57).
```

**Q6. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 419 · 2001 · owner-gated · OWN · offset 1572

```text
Rx: Naloxone, 0.8 mg/70 kg slowly administered by IV.
```

**Q7. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 205 · 2018 · no historic/gated flag · OWN · offset 1451

```text
IV: 100 mcg single dose
```

**Q8. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 205 · 2018 · no historic/gated flag · OWN · offset 1313

```text
Naloxone Solution: 400 mcg/ml (hydrochloride)
```

**Q9. WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf** · PDF p. 84 · 2017 · no historic/gated flag · OWN · offset 69

```text
Give adrenaline 1:1000, 0.5 mL IM, and repeat every 10 minutes if 
necessary.
```

**Q10. WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf** · PDF p. 85 · 2017 · no historic/gated flag · OWN · offset 389

```text
Give adrenaline 1:10 000, 0.5 mL IV.
```

**Q11. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 202 · 2018 · no historic/gated flag · OWN · offset 1949

```text
Anaphylaxis: 0.15 mg IM (0.15 ml of 1:1000)
```

**Q12. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 202 · 2018 · no historic/gated flag · OWN · offset 2046

```text
Severe asthma: 0.01 mg/kg IM up to 0.3 mg,
```

**Q13. Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 102 · 2026-03-23 · no historic/gated flag · OWN · offset 1776

```text
Dosage guidelines are

typically provided with the injector—0.15 milligrams (mg) for children and 0.3 mg for adults weighing more

than 66 pounds.
```

**Q14. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 525 · 2001 · owner-gated · OWN · offset 3765

```text
give 30 cc of magnesium- or aluminum-containing antacids q 2 hrs, 
 preferably via nasogastric tube.
```

**Q15. JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf** · PDF p. 26 · 2026 · no historic/gated flag · OWN · offset 2493

```text
First line treatment of anaphylaxis is rapid administration of 1:1000 epinephrine (initial adult dose = 0.5 mg IM 
(0.01 mg/kg IM in pediatric patients) in the lateral thigh for rapid absorption).
```

**Q16. JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf** · PDF p. 9 · 2026-07-21 · no historic/gated flag · OWN · offset 2402

```text
For severe reactions (i.e. respiratory distress, hypotension), immediately stop the antivenom infusion and treat using a 
standard anaphylaxis protocol (diphenhydramine 50 mg [1 mg/kg in pediatric patients] IV, methylprednisolone 125 mg [2 
mg/kg in pediatric patients] IV, and 0.3 mg [0.15 mg in pediatric patients] of 1:1000 epinephrine intramuscularly).
```

**Q17. WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf** · PDF p. 76 · 2017 · no historic/gated flag · OWN · offset 1645

```text
Administer adrenaline 0.3–0.5 mg IM immediately, and repeat every 
10 to 15 minutes, as needed.
```

**Q18. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 204 · 2018 · no historic/gated flag · OWN · offset 395

```text
Adults and children greater than 40 kg: 
25–50 ml IV of D50, or 125–250 ml IV of D10
```

**Q19. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 204 · 2018 · no historic/gated flag · OWN · offset 481

```text
Children up to 40 kg: 
5 ml/kg IV 10% dextrose (D10)
```

## Method and limits

The text loader used all 118 lane-C PdfBox PDF extracts and read Markdown/TXT directly. The WHO 2025 essential-medicines alphabetical index and explicit aliases produced 700 written forms. The essential-medicines catalog was treated as product-formulation evidence. The scan binds medication names to amount spans in the same excerpt or an adjacent heading and preserves the source text, exact offsets, printed amount, normalized unit and bounds. The JSON records the available population, route, indication, formulation, frequency and special setting. Ambiguous numerators and cross-column evidence stay available for review.

The parser retains administered amounts, bounds, strength, concentration and ambiguous readings as distinct roles. It normalizes mg, mcg and gram values; preserves per-kg and time denominators; and keeps volume, mass and concentration dimensions distinct. It converts explicit mass/volume formulation ratios to mg/mL. Unqualified ratio notation remains represented as a ratio. The comparator requires an identified population, route, indication and frequency plus matched formulation and special setting. Distinct documents and disjoint ranges beyond the numeric rounding tolerance are required. Definition of the encoded context is narrower than a clinical determination.

The WHO index and alias set do not cover every possible name, spelling, investigational product or abbreviation. Image-only tables and split table rows can conceal the drug name or qualifier. The source-offset check establishes literal fidelity. Complete dosage recall and clinical validity of every automatic attribution are unmeasured.

## Verification

| Result | Status |
|---|---|
| Python compile | Tested. All audit modules compiled. |
| Python run | Tested. Full read-only corpus run, with cached page and provenance inventory. |
| Automated correctness | Tested. All 8 new tests passed, including exact quote offsets, concentration separation, weight-based dosing, context matching, thousandfold unit detection and local JTS/Army evidence. |
| Source checks | Tested. Independently replayed every emitted quote and adjacent label against the original source text. Rechecked the excerpts in the findings table on the cited pages. |
| Android compile, launch and correctness | Not tested. |

```powershell
python -B -m unittest discover -s tools/safety-audit -p test_dosing.py -v
python -B tools/safety-audit/dosing.py $env:BASTION_AUDIT_KIT
```

Set BASTION_AUDIT_KIT to the local kit directory. The command writes the complete dose, formulation and review-lead records to stdout as JSON.
