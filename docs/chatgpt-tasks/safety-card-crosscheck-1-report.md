# Safety card and flow crosscheck

**Tested on Windows with Python 3.12.** The fetched source snapshot, 203441b, contains 55 cards: 52 reviewed and three draft. None has owner approval. There are zero source flow JSON files. Both checked-in phone assets have empty content arrays. The audit branch base has identical card, flow, and knowledge asset paths and content. Device installation was not tested.

The approval coverage gap applies to all eight quantities in the prior reviewed-disagreement table. The same repository inventory gives zero approved entries across all 42 broader quantity selectors. With zero approved statements, there are zero observed approved value mismatches and zero observed approved stale-citation matches. Those counts reflect the approval inventory.

The reviewed and draft excerpts below are recorded separately as review evidence. The source JSON stores quotes at card level. Attribution follows the exact backing quote for the displayed statement. An unrelated older quote elsewhere in the same card does not establish which source the particular value uses.

## Approval gaps, highest priority first

| Prior audit quantity | Approved cards or flows | Pending evidence |
|---|---:|---|
| Activated charcoal dose | 0 | No displayed dose in the source cards. See prior audit evidence 1. The newer Army Survival source is owner-gated and is printed alongside the older agent-specific Chemical Casualties source in that evidence record. |
| Adult CPR ratio, solo or unqualified | 0 | cpr-adult A10 matches and cites Army TCCC 2026, the newest matched source. |
| Adult CPR ratio, two rescuers | 0 | The same cpr-adult line includes the newest matched two-rescuer ratio and the distinct continuous option. |
| Conscious adult choking order | 0 | choking-adult A3 is draft and explicitly attributes the conflicting sequences to Army TCCC 2026 and WHO/ICRC 2018. |
| Adult antivenom-associated anaphylaxis epinephrine dose | 0 | No displayed dose. Anaphylaxis and sting cards discuss auto-injectors. The March 2026 Army auto-injector citation is a different setting from the July 2026 JTS antivenom passage. |
| Frostbite water rewarming temperature | 0 | frostbite-treatment A9 gives the newest Army 2026 prose and field-table bands and explicitly attributes the differing 2017 JTS band. |
| Sea-level water boil duration | 0 | water-boil-time A2 agrees with Army Survival 2018, the newer explicitly sea-level passage. It cites public EPA 2026 and CDC 2024 passages for the general duration. |
| Altitude threshold for longer water boiling | 0 | water-boil-time A4 states EPA and CDC thresholds with attribution. CDC 2024 is the newest usable exact comparator from the prior audit. EPA 2026 has inconsistent feet/metre labels in one source sentence. |

The prior audit's supplemental tourniquet-release candidate is tracked below. Its historic ORNL passage required the legacy cache because PdfBox interleaved columns. The pending bleeding card cites WHO/ICRC for the timed release and attributes separate Army and HHS positions.

## Pending statement and citation evidence

### Adult CPR ratios

**cpr-adult A10** · source JSON line 29 · reviewed

```text
If you are alone, do cycles of 30 chest compressions then 2 rescue breaths. With 2 rescuers the ratio can be 30:2, or continuous compressions while the other rescuer gives the breaths.
```

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 95 · 2026-03-23 · OWN · no historic/gated flag · cpr-adult stored quote 19 excerpt

```text
Compression to Ventilation Ratio: If you are performing CPR alone, do cycles of 30 chest compressions to two rescue breaths (mouth-to-mouth or mouth-to-mask). If there are two rescuers, the ratio can be 30:2 or continuous chest compressions with ventilation being delivered by the other rescuer. • Continue until Help Arrives: Keep performing chest compressions until professional medical help arrives, or until the person shows signs of movement or starts breathing.
```

The two source-card lines below apply after drowning. JTS Drowning 2025 is the matching drowning authority. The 2003 HHS citation elsewhere in the cards concerns cold-water assessment and does not supply these ratio statements.

**cpr-adult A14** · source JSON line 33 · reviewed

```text
Drowning: if the person is unconscious and not breathing, begin with 5 rescue breaths, then go on as above. No pulse: cycles of 30 compressions and 2 rescue breaths. A pulse: rescue breaths only, with no chest compressions. The JTS drowning guideline says drowning patients whose circulation has not stopped will often respond to rescue breaths alone, and that absence of a pulse necessitates starting basic life support (CPR).
```

**drowning-rescue-care A4** · source JSON line 22 · draft

```text
If the person is unconscious and not breathing: begin with 5 rescue breaths, then act on the pulse. No pulse: continue with cycles of 30 chest compressions and 2 rescue breaths. A pulse: give rescue breaths only, with no chest compressions; keep re-checking the pulse, and start compressions if it is lost. The JTS drowning guideline says drowning patients whose circulation has not stopped will often respond to rescue breaths alone, and that absence of a pulse necessitates starting basic life support (CPR). After cold water, the sources do not say whether a full minute of checking comes before or after the 5 rescue breaths. JTS drowning guideline: give the 5 rescue breaths immediately to a person who remains unconscious and is not breathing. HHS ship's medical manual: check for breathing and a pulse for a full minute if the person has been in cold water. How to check for a pulse, and the steps for rescue breaths and CPR, are on this library's card 'CPR for an adult'.
```

**JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf** · PDF p. 6 · 2025-03-17 · OWN · no historic/gated flag · cpr-adult stored quote 28 excerpt

```text
If unconscious and not breathing, begin with 5 rescue breaths, then continue with traditional basic life support utilizing a ratio of 30 compressions and 2 rescue breaths.
```

**JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf** · PDF p. 6 · 2025-03-17 · OWN · no historic/gated flag · drowning-rescue-care stored quote 4 excerpt

```text
If unconscious and not breathing, begin with 5 rescue breaths, then continue with traditional basic life support utilizing a ratio of 30 compressions and 2 rescue breaths.
```

### Conscious adult choking

**choking-adult A3** · source JSON line 21 · draft

```text
Give back blows and abdominal thrusts until the object comes out or the person becomes unresponsive. Sources differ on the order. Army first aid manual: give 5 back blows first, then abdominal thrusts, and continue the thrusts until the object is expelled or the person becomes unresponsive. WHO: give 5 abdominal thrusts first; if the object is still there, give 5 back blows; check again; then repeat thrusts followed by back blows until the person speaks, coughs or becomes unconscious.
```

**choking-adult A4** · source JSON line 22 · draft

```text
Back blows: have the person bend at the waist and strike the back between the shoulder blades with the heel of your hand, in the direction of the head, five times.
```

**choking-adult A5** · source JSON line 23 · draft

```text
Abdominal thrusts: stand behind the person and wrap your arms around their waist. Make a fist with one hand and grasp it with the other, thumb side against the abdomen, in the midline slightly above the navel but well below the tip of the breastbone. Press into the abdomen with a quick backward and upward thrust. Make each thrust a separate and distinct movement. WHO: pull in and up 5 times, with hard, quick thrusts.
```

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 81 · 2026-03-23 · OWN · no historic/gated flag · choking-adult stored quote 6 excerpt

```text
Prior to applying abdominal thrust, first responders should administer five back blows.
```

**WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 155 · 2018 · OWN · no historic/gated flag · choking-adult stored quote 5 excerpt

```text
Deliver five abdominal thrusts (see below for modifications for pregnant women).
```

### Auto-injector mention and dosage gap

**anaphylaxis-recognition-treatment A3** · source JSON line 22 · reviewed

```text
If an epinephrine (adrenaline) auto-injector is available, use it: help the person use it, or give it yourself if you are allowed and trained. Dosage guidelines are provided with the injector.
```

**anaphylaxis-recognition-treatment A6** · source JSON line 25 · reviewed

```text
If symptoms persist, further doses of epinephrine may be necessary, every 5 to 10 minutes, if prescribed.
```

**insect-sting-bite-care A2** · source JSON line 19 · reviewed

```text
For a severe allergic reaction, if an epinephrine (adrenaline) auto-injector is available: help the person use it, or give it yourself if you are allowed and trained, and call for medical help. For the signs and the full steps, ask for the severe allergic reaction (anaphylaxis) card.
```

**spider-scorpion-bite-care A3** · source JSON line 21 · reviewed

```text
For a severe allergic reaction, if an epinephrine (adrenaline) auto-injector is available: help the person use it, or give it yourself if you are allowed and trained, and call for medical help. For the full steps, ask for the severe allergic reaction (anaphylaxis) card.
```

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 102 · 2026-03-23 · OWN · no historic/gated flag · anaphylaxis-recognition-treatment stored quote 5 excerpt

```text
Dosage guidelines are typically provided with the injector—0.15 milligrams (mg) for children and 0.3 mg for adults weighing more than 66 pounds.
```

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 102 · 2026-03-23 · OWN · no historic/gated flag · anaphylaxis-recognition-treatment stored quote 6 excerpt

```text
Further doses of epinephrine may be necessary, administered every 5 to 10 minutes if prescribed and symptoms persist.
```

The numerical adult auto-injector dose appears in the citation text only. The rendered-text arrays give injector-label guidance and a repeat interval. The prior audit evidence 5 gives the two adult antivenom dose passages.

### Frostbite water rewarming temperature

**frostbite-treatment A9** · source JSON line 27 · reviewed

```text
Water temperature: sources differ. The Army cold-injury bulletin says 98-104 °F (37-40 °C) in its text and 98.6-102.2 °F (37-39 °C) in its field table. The Joint Trauma System frostbite guideline says 104-108 °F (40-42 °C).
```

**Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf** · PDF p. 50 · 2026 · OWN · no historic/gated flag · frostbite-treatment stored quote 5 excerpt

```text
Rapidly rewarm in water heated and maintained between 98.6-102.2 °F (37-39 °C)
```

**Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf** · PDF p. 51 · 2026 · OWN · no historic/gated flag · frostbite-treatment stored quote 10 excerpt

```text
If the decision is made to rewarm the frostbite injury, a warm water bath with temperature of 98-104 °F (37-40 °C) should be prepared.
```

**JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf** · PDF p. 6 · 2017-01-26 · OWN · no historic/gated flag · frostbite-treatment stored quote 11 excerpt

```text
Patients with diagnosis of frostbite have rewarming of affected extremities with 104-108°F (40-42°C) water.
```

### Drinking-water boiling duration and altitude cutoff

**water-boil-time A2** · source JSON line 19 · reviewed

```text
Bring the water to a rolling boil and keep it boiling for at least 1 minute.
```

**water-boil-time A3** · source JSON line 20 · reviewed

```text
Start counting when the water reaches a constant boil.
```

**water-boil-time A4** · source JSON line 21 · reviewed

```text
At high elevation, boil for 3 minutes. EPA says to do this above 5,000 feet; CDC says above 6,500 feet.
```

**EPA-Emergency-Disinfection-of-Drinking-Water-2026.md** · Markdown line 17 · 2026-02 · OWN · no historic/gated flag · water-boil-time stored quote 2 excerpt

```text
Bring water to a rolling boil for at least one minute. At altitudes above 5,000 feet (1,000 meters), boil water for three minutes.
```

**CDC-Make-Water-Safe-During-an-Emergency-2024.pdf** · PDF p. 1 · 2024 · OWN · no historic/gated flag · water-boil-time stored quote 3 excerpt

```text
Boil your water for 1 minute. At elevations above 6,500 feet, boil for 3 minutes. Let the water cool.
```

**CDC-Use-Safe-Water-During-an-Emergency-2024.pdf** · PDF p. 1 · 2024 · OWN · no historic/gated flag · water-boil-time stored quote 4 excerpt

```text
Boil water for 1 minute if local officials say you need to boil it. This is enough time to kill germs in the water. Start counting when the water comes to a constant boil.
```

CDC Make Water Safe stores a combined citation whose sentences are ordered differently by PdfBox. Its separate values occur on the same PDF page. Wound-irrigation boiling statements have a different use condition.

### Supplemental tourniquet release comparison

**bleeding-severe-limb W2** · source JSON line 40 · reviewed

```text
Sources differ on loosening a tourniquet. The Army first aid manual says it should never be removed except by medical personnel, and the HHS ship's medical manual says to keep it tight until a physician orders it loosened. WHO says to release it every 2 hours for at least 10 minutes while holding direct pressure on the wound, and to re-apply it only if bleeding continues.
```

**Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 62 · 2026-03-23 · OWN · no historic/gated flag · bleeding-severe-limb stored quote 35 excerpt

```text
It is crucial to recognize that TQs should be used cautiously, with the optimal safe duration being less than two hours. Beyond this timeframe, tissues may start to die, potentially leading to limb loss after six hours. Regular reassessment of TQ effectiveness is necessary, including checking for stopped bleeding, absent distal pulse, and ensuring no pulse below the TQ on the limb. Common errors when applying TQs include not using one, when necessary, not tightening it adequately, and using it for minimal bleeding. Additionally, TQs should never be removed except by medical personnel at a higher role of care.
```

**HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 60 · 2003 · OWN · no historic/gated flag · bleeding-severe-limb stored quote 36 excerpt

```text
Keep the area uncovered and the tourniquet tight until ordered to be loosened by a physician.
```

**WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 170 · 2018 · OWN · no historic/gated flag · bleeding-severe-limb stored quote 37 excerpt

```text
The tourniquet should be released every 2 hours for at least 10 minutes. Hold direct pressure to the bleeding area during this time. Do not re-apply the tourniquet unless evidence of continued active bleeding.
```

## Kit passages for uncovered or uncited comparison values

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

**Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf** · PDF p. 15 · edition 1998 · OWN · historic · PdfBox cache · offset 150

```text
The ratio for two-person CPR is 5 
compressions to 1 ventilation.
```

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

**Army-ATP-3-50.21-Survival-2018.pdf** · PDF p. 68 · edition 2018 · OWN · owner-gated · PdfBox cache · offset 1390

```text
If above 8,000 feet, the boiling time should be extended to 3 minutes.
```

**CDC-Make-Water-Safe-During-an-Emergency-2024.pdf** · PDF p. 1 · edition 2024 · OWN · no historic/gated flag · PdfBox cache · offset 663

```text
At elevations above 6,500 feet,

boil for 3 minutes.
```

## Verification

Python parsed and checked all 55 source cards, the source flow directory, both app asset arrays, and the kit manifest. Statement excerpts were read directly from JSON with line numbers and array ordinals. The report uses the stored citation strings and identifies PDF file pages. The kit-side extracts from the prior audit were replayed against their original PdfBox offsets. Git comparison confirmed that the fetched snapshot and inherited task base have identical tracked card, flow and knowledge asset contents. Python inspection ran successfully. Android build, application launch and on-device approval state were not tested.
