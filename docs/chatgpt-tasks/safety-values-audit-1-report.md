# Safety values audit 1

Lane D has no further runnable assignment in the locally available queue.

**Tested on Windows with Python 3.12.** Both corpus recall gates passed through the shared extractor. Source-context review retained **8 of 9** emitted groups (88.9%). This is evidence for Claude and owner review.

## Corpus and method

Audit inputs comprised all 145 installed kit documents, including 13 marked historic and eight owner-gated documents. The 118 PDFs came from Lane C’s page-delimited PdfBox cache. The scanner read 27 Markdown and TXT files directly. There were 16,146 logical pages, including 224 blank pages, with zero source load failures and zero page-read errors. The extracts already contained 21,024 replacement characters. References below use one-based PDF file pages.

Subject and assertion patterns select sentences or list-item spans. Search uses collapsed whitespace. Evidence stores the exact original text, source, page or line, and zero-based character offset. A second pass verified every exported reading against its original offset. Parsing normalizes ratios, compressions/minute, °C, cm, grams, millilitres and minutes, plus compound units such as drops/litre, grams/kg and mL/hour. Drop counts are normalized when treated volume is known. Conversion from drops to mL would require a known drop volume. Context rules record population, route, indication, concentration, activity, altitude, and other applicable conditions. Ambiguous or unresolved bindings remain evidence-only.

The comparator uses distinct documents, matching encoded conditions and the same canonical unit. It flags disjoint numeric intervals beyond rounding tolerance, differing like bounds, and opposed actions or sequences. It keeps lower and upper bounds distinct. Selected absolute tolerances are 0.01 for a numeric ratio, 3 compressions/minute, 0.6 °C, 0.15 cm, 0.005 g, 2 mL, 0.05 min, 0.2 psi and 0.12 drops/L. For two masses below 0.01 g it uses 0.00005 g. The JSON includes the full table. A parenthesized rounded ounce equivalent can match its metric value within 15% inside the same quote.

The prior NPU output in tools/npu/out/conflicts.md had 41 CONFLICT labels among 855 pairs. The task spec estimates roughly 5% precision on Claude’s review. The artifact contains two labels for the same charcoal source pair and no matching CPR-ratio label. This run counts groups. Its own precision was reviewed from source context, so the two percentages use different denominators. The epinephrine and charcoal findings have the shared conditions and source-scope qualifications recorded in the table.

Dates follow manifest or opening-page evidence. The Navy NEETS opening history gives 1998 for the original edition and 2004 for the administrative update. The HHS 2003 document carries no literal historic flag in the manifest. The Survival 2018 document is owner-gated and outside the manifest.

## Quantity coverage

| Area | Selectors |
|---|---|
| Resuscitation | Compression-to-ventilation ratio, depth, rate, initial intervention order, conscious and unconscious choking |
| Hemorrhage | Tourniquet timing and conversion, timed release interval, routine loosening. These track distinct interventions. |
| Drinking water and heat | Bleach drops by concentration and treated volume, rolling-boil duration, altitude cutoff, iodine dose, chlorine contact time, ORS formulation, daily water intake at rest and in heat, heat work/rest and fluid intake |
| Cold exposure | Hypothermia warmed-fluid temperature, afterdrop, frostbite water-immersion temperature |
| Canning and food | Canner pressure by altitude and gauge, vinegar strength and amount, lemon juice and citric acid amounts, canning times, internal cooking temperatures, refrigerator and freezer temperatures, outage storage duration and discard thresholds |
| Medication and envenomation | Potassium iodide by age, activated charcoal, adult anaphylaxis epinephrine, naloxone, adult daily acetaminophen and ibuprofen maximums, snakebite tourniquet, ice, cutting and suction |
| Radiological emergency | Public shelter-in-place duration after a nuclear detonation |

The run exported 549 readings across 42 of 42 quantities. The JSON lists readings, comparable counts and document names for each selector.

## Reviewed disagreements

| Priority | Quantity | Scope of comparison | Newer source |
|---|---|---|---|
| 1 | Activated charcoal dose | The general field-ingestion passage overlaps the Chemical Casualties medic passage, which addresses a specific chemical exposure. Evidence 1 below. | Army Survival (2018) |
| 2 | Adult CPR ratio, solo or unqualified | The HHS checklist refers to an adult manikin on the preceding page. The Navy and Army passages specify a solo rescuer. NWCG gives the same ratio as the Army and leaves the rescuer count unstated. Evidence 2 below. | Army TCCC (2026) |
| 3 | Adult CPR ratio, two rescuers | Both sources specify two rescuers. The Army passage also states a continuous-compression option. Evidence 3 below. | Army TCCC (2026) |
| 4 | Conscious choking order | The passages put the same two actions in different orders for conscious adult obstruction. Pregnancy and pediatric branches have separate conditions. Evidence 4 below. | Army TCCC (2026) |
| 5 | Adult anaphylaxis epinephrine dose | Both passages give an adult IM dose during antivenom-associated anaphylaxis. The antivenoms and envenomations differ. The Snakebite title page dates the publication to 27 April 2026. Evidence 5 below. | JTS Spider and Scorpion (July 2026) |
| 6 | Frostbite water rewarming temperature | The excerpts give different target bands for rapid active water immersion. The comparison uses the bands as printed and the stated rounding tolerance. Evidence 6 below. | Army TB MED 508 (2026) |
| 7 | Sea-level water boil duration | Both specify drinking-water treatment, a rolling boil, and sea level. The passages use different descriptions of pathogen coverage. Evidence 7 below. | Army Survival (2018) |
| 8 | Altitude threshold for longer water boiling | Both tie the altitude transition to the same longer boil duration. The EPA text also gives a cutoff using two inconsistent unit labels, so that reading remains unresolved. Evidence 8 below. | CDC (2024) |

### Evidence 1 — Activated charcoal dose

**Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 52 · edition 2018 · OWN · owner-gated · PdfBox cache · offset 2509

```text
The 
treatments for poison ingestion under field conditions include inducing vomiting and taking about 1 gram 
(0.04 ounce) of activated charcoal.
```

**Army-ATP-4-02.85-Chemical-Casualties-2016.pdf** · PDF p. 108 · edition 2016 · OWN · no historic/gated flag · PdfBox cache · offset 1072

```text
 Administer activated charcoal- recommended dosage is 30 to 100 grams as a suspension in 1 cup 

of water.
```

### Evidence 2 — Adult CPR ratio, solo or unqualified

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 95 · edition 2026-03-23 · OWN · no historic/gated flag · PdfBox cache · offset 752

```text
• Compression to Ventilation Ratio: If you are performing CPR alone, do cycles of 30 chest

compressions to two rescue breaths (mouth-to-mouth or mouth-to-mask).
```

**HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 265 · edition 2003 · OWN · no historic/gated flag · PdfBox cache · offset 380

```text
g. if no pulse, properly locating 
hand positions for chest 
compressions and 
administering 15 chest 
compressions followed by 2 
ventilations; 

h. continuing CPR for a total of 4 
cycles (one minute) of 15:2;
```

**Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf** · PDF p. 14 · edition 1998 · OWN · historic · PdfBox cache · offset 512

```text
When one rescuer performs CPR, as shown in figure 1-4, the ratio of compressions to ventilations is 
15 to 2.
```

**NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf** · PDF p. 127 · edition 2025-01 · OWN · no historic/gated flag · PdfBox cache · offset 1383

```text
Continue CPR: Continue alternating 30 compressions 
and 2 breaths.
```

### Evidence 3 — Adult CPR ratio, two rescuers

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 95 · edition 2026-03-23 · OWN · no historic/gated flag · PdfBox cache · offset 914

```text
If there are two rescuers,

the ratio can be 30:2 or continuous chest compressions with ventilation being delivered by the other

rescuer.
```

**Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf** · PDF p. 15 · edition 1998 · OWN · historic · PdfBox cache · offset 150

```text
The ratio for two-person CPR is 5 
compressions to 1 ventilation.
```

### Evidence 4 — Conscious choking order

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 81 · edition 2026-03-23 · OWN · no historic/gated flag · PdfBox cache · offset 1031

```text
Prior to applying abdominal thrust, first responders should administer five back blows.
```

**WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 155 · edition 2018 · OWN · no historic/gated flag · PdfBox cache · offset 1509

```text
Repeat abdominal thrusts followed by back blows until patient speaks, coughs or becomes 

unconscious.
```

**WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 159 · edition 2018 · OWN · no historic/gated flag · PdfBox cache · offset 1160

```text
Repeat abdominal thrust then back blows until patient speaks 
or coughs or becomes unconscious.
```

### Evidence 5 — Adult anaphylaxis epinephrine dose

**JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf** · PDF p. 26 · edition 2026 · OWN · no historic/gated flag · PdfBox cache · offset 2493

```text
First line treatment of anaphylaxis is rapid administration of 1:1000 epinephrine (initial adult dose = 0.5 mg IM 
(0.01 mg/kg IM in pediatric patients) in the lateral thigh for rapid absorption).
```

**JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf** · PDF p. 9 · edition 2026-07-21 · OWN · no historic/gated flag · PdfBox cache · offset 2402

```text
For severe reactions (i.e. respiratory distress, hypotension), immediately stop the antivenom infusion and treat using a 
standard anaphylaxis protocol (diphenhydramine 50 mg [1 mg/kg in pediatric patients] IV, methylprednisolone 125 mg [2 
mg/kg in pediatric patients] IV, and 0.3 mg [0.15 mg in pediatric patients] of 1:1000 epinephrine intramuscularly).
```

### Evidence 6 — Frostbite water rewarming temperature

**Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf** · PDF p. 50 · edition 2026 · OWN · no historic/gated flag · PdfBox cache · offset 1027

```text
Rapidly rewarm in water heated and maintained between 98.6-102.2 °F (37-39 °C) until area 
4 becomes soft and pliable to the touch (~30 minutes); allow spontaneous or passive 

thawing if rapid rewarming is not possible.
```

**JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf** · PDF p. 3 · edition 2017-01-26 · OWN · no historic/gated flag · PdfBox cache · offset 1489

```text
Rapid active re-warming is done in 104-108°F (40-
42°C) water for 15- 30 minutes as long as care can occur in an environment where there is no risk of refreezing.
```

**JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf** · PDF p. 6 · edition 2017-01-26 · OWN · no historic/gated flag · PdfBox cache · offset 219

```text
Patients with diagnosis of frostbite have rewarming of affected extremities with 104-108°F (40-42°C) 
water.
```

### Evidence 7 — Sea-level water boil duration

**Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 68 · edition 2018 · OWN · owner-gated · PdfBox cache · offset 1293

```text
Bringing water to a rolling boil for one minute at sea
level will kill all waterborne pathogens.
```

**Army-TB-MED-577-Field-Water-Supplies-2010.pdf** · PDF p. 39 · edition 2010 · OWN · no historic/gated flag · PdfBox cache · offset 774

```text
To be effective in killing most disease-producing organisms, 

the water must be held at a rolling boil for 5 min at sea level.
```

### Evidence 8 — Altitude threshold for longer water boiling

**Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 68 · edition 2018 · OWN · owner-gated · PdfBox cache · offset 1390

```text
If above 8,000 feet, the boiling time should be extended to 3 minutes.
```

**CDC-Make-Water-Safe-During-an-Emergency-2024.pdf** · PDF p. 1 · edition 2024 · OWN · no historic/gated flag · PdfBox cache · offset 663

```text
At elevations above 6,500 feet,

boil for 3 minutes.
```

## Extraction-layout review

The remaining automated group paired ORNL’s 1979 Nuclear War Survival Skills PDF p. 113 with WHO/ICRC’s 2018 Basic Emergency Care PDF p. 170. PdfBox interleaves two columns in the ORNL passage, so this group is excluded from the reviewed precision numerator. The intact ORNL sentence below was verified in the legacy cache. WHO/ICRC is newer and describes a conditional procedure in emergency limb hemorrhage. The surrounding passages differ in the tourniquet and care setting they describe.

**ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf** · PDF p. 113 · edition 1979 · OWN · historic · legacy cache · offset 2277

```text
Release the tourniquet pressure about every 15 minutes, to allow enough blood to reach the flesh beyond the tourniquet and keep it alive.
```

**WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 170 · edition 2018 · OWN · no historic/gated flag · PdfBox cache · offset 2611

```text
• The tourniquet should be released every 2 hours for at least 10 minutes.
```

## Selected comparisons with no disagreement found

These results apply to the extracted passages under matching encoded conditions and the stated tolerances.

| Quantity and context | Sources checked |
|---|---|
| Manual CPR compression rate in adult/general context | Army TCCC 2026 and HHS Ships Medicine Chest 2003 |
| General snakebite cutting and suction actions | Army TCCC 2026, JTS Snakebite 2026 and WHO/ICRC Basic Emergency Care 2018. The owner-gated Special Operations Forces Medical Handbook also supplied a cutting passage. |
| Freezer temperature in matched food-storage evidence | USDA FSIS Meat Food Safety and USDA Pork Slaughtering, Cutting, Preserving, and Cooking on the Farm |
| Public minimum shelter duration in matched general context | FEMA Planning Guidance for Response to a Nuclear Detonation 2022 and FEMA Planning for the First 72 Hours 2023 |
| Longer boil duration at explicitly high elevation | Army Survival 2018, CDC Make Water Safe During an Emergency 2024 and EPA Emergency Disinfection of Drinking Water. The switch points are flagged independently. |

## Coverage gaps

- An installed document counted as read when it supplied text on at least one page. Blank pages and replacement characters can hide passages. PdfBox can interleave columns and break sentences across extracted lines.
- Canning pressure/time, heat work/rest, household bleach, ORS, and age-indexed drug tables still have unresolved row, ingredient, or condition bindings. They are incomplete as comparisons.
- Unconscious choking, initial CPR order, warmed hypothermia fluids, afterdrop, outage food thresholds, and several drug populations lack enough like-for-like passages for a reliable disagreement verdict.
- Open review questions include the scope of the overlapping charcoal and antivenom passages and whether the original PDF layouts resolve the conditional tables.

## Implementation and verification

| Result | Status |
|---|---|
| Python compile | Tested. All six Python files compiled. |
| Python run | Tested. Complete CLI run with the preferred cache and 145/145 installed documents read. |
| Automated correctness | Tested. All 11 tests passed, including both real-corpus recall gates, source-offset round trip, unit conversion, ranges, and comparison exclusions. |
| Evidence correctness | Tested. Every exported quote matched its original page or text offset. Corpus-wide recall beyond the two known cases is unmeasured. |
| Android compile, launch and correctness | Not tested. Lane D is Python-only. |

The branch starts at local tracking commit 2ffacc1. The session’s no-network requirement kept branch setup offline. The extractor and tests are in tools/safety-audit/. All inputs stayed local.

Run from the Session 4 worktree.

```powershell
$env:BASTION_AUDIT_KIT = 'C:\Users\owner\StudioProjects\Bastion\tools\kit'
python -B -m unittest discover -s tools/safety-audit -v
python -B tools/safety-audit/audit.py $env:BASTION_AUDIT_KIT
```

Use --view evidence to include every extracted reading. Use --pdfbox-cache with a path when Lane C’s cache is outside the kit root. The audit writes JSON to stdout.
