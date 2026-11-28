# Historic kit content audit

**Tested on Windows with Python 3.12.** Read 145 installed documents using the provenance recorded by the corpus loader. The date-and-flag scope is **30 documents**, including the owner-gated 2001 SOF handbook. The targeted rule pass produced 1265 comparison and evidence readings. The table contains 1243 historical readings, including six source-checked supplements.

| Contradicted | Superseded wording | No newer source | Unresolved |
|---:|---:|---:|---:|
| 7 | 8 | 13 | 1215 |

The extracted current Army comparison surfaces both HHS and Navy historical CPR ratios. This is a source audit of the PC kit snapshot. On-device retrieval and installation were not tested.

## Method

The scope includes every installed document with a literal historic flag or a verified edition before 2010. The date comes from the manifest or opening publication evidence. Historic flags and edition years are independent. The 2001 SOF handbook has an opening title imprint on PDF p. 7.

The audit reused the quantity selectors and added patterns for first-aid steps, poisoning and medication instructions, food and water safety, and field sanitation. It paired resolved readings only within matching population, indication, setting, quantity and unit as encoded by the rules. Editions are ordered at common date precision. The comparison uses the newest matching passages and the same unit tolerances as the earlier audit. A compatible endpoint band, tied newest editions with incompatible readings, incomplete attribution, and unreadable layouts remain unresolved when the extractor cannot support a verdict.

No newer source means no newer comparable quote was extracted for that reading’s encoded conditions. Semantic coverage, scanned-image content, and complex procedures require source review. Candidate-level retrieval coverage is unmeasured beyond the CPR checks. Quote blocks preserve the stated extraction text and may contain line wraps or layout defects. For the pediatric iodide rows, the 2014 Army table is the newest text extract. AFRRI 2022 PDF p. 39 Table 7 was checked visually and gives the same age-specific entries. The AFRRI table is image-only in the preferred cache. Page numbers are one-based PDF file pages.

## Date and flag inventory

| Source document | Edition | Flag | In-scope readings |
|---|---|---|---:|
| Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf | 2001-07-20 | historic | 0 |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf | 2006 | — | 7 |
| CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf | 2016-06 | historic | 0 |
| EPA-Burn-Wise-Best-Wood-Burning-Practices-Historic.md | 2026-10-13 | historic | 0 |
| EPA-Burn-Wise-Tips-2010-Historic.pdf | 2010-12 | historic | 0 |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf | 2002-01 | — | 1 |
| FDA-Potassium-Iodide-Guidance-2001.pdf | 2001 | — | 13 |
| FDA-Potassium-Iodide-QA-2002.pdf | 2002 | — | 13 |
| FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf | 1989-03 | — | 0 |
| Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf | 2004 | historic | 2 |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf | 2003 | — | 264 |
| NARA-Articles-of-Confederation-1777.md | 1777-11-15 | — | 0 |
| NARA-Bill-of-Rights-1791.md | 1791-12-15 | — | 0 |
| NARA-Declaration-of-Independence-1776.md | 1776-07-04 | — | 0 |
| NARA-US-Constitution-1787.md | 1787-09-17 | — | 0 |
| NARA-US-Constitution-Amendments-11-27.md | 1992-05-07 | — | 0 |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf | 1998 | historic | 11 |
| Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf | 1998 | — | 0 |
| NIST-SP-811-Guide-to-SI-2008.pdf | 2008 | — | 0 |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf | 1979 | historic | 51 |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf | 1984-09 | historic | 9 |
| Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf | 2001 | — | 13 |
| Special-Operations-Forces-Medical-Handbook-2001.pdf | 2001 | owner-gated | 838 |
| United-Nations-Universal-Declaration-of-Human-Rights.pdf | 1948-12-10 | — | 0 |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt | 1981 | historic | 10 |
| USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf | 1942 | historic | 0 |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf | 1967 | historic | 1 |
| USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf | 1924 | historic | 3 |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf | 1973 | historic | 4 |
| Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf | 1997-01 | — | 3 |

Edition unidentified in the current extract or manifest for these files. File-creation metadata alone was insufficient to assign an edition to the USCG placard or USGS map-symbol guide.

- FCC-Consumer-Guide-Personal-Radio-Services.md
- Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf
- NCHFP-Drying.md
- NCHFP-Fermenting.md
- NOAA-Weather-Radio-Stations-US.md
- USCG-Emergency-Radio-Procedures-Placard.pdf
- USGS-Topographic-Map-Symbols.pdf
- USGS-US-Topo-Map-Symbols.pdf

## Contradicted

| Historic document and quantity | Conditions and extracted reading | Evidence | Newest matched evidence |
|---|---|---|---|
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 265. CPR compression-to-ventilation ratio | arrest setting=general manual resuscitation, population=adult or general, rescuers=one rescuer or unqualified. 7.5 ratio | Q2 | Q1 (2026-03-23) |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf, PDF p. 14. CPR compression-to-ventilation ratio | arrest setting=general manual resuscitation, population=adult or general, rescuers=one rescuer or unqualified. 7.5 ratio | Q3 | Q1 (2026-03-23) |
| Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf, PDF p. 15. CPR compression-to-ventilation ratio | arrest setting=general manual resuscitation, population=adult or general, rescuers=two rescuers. 5 ratio | Q5 | Q4 (2026-03-23) |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf, PDF p. 119. Potassium iodide in overlapping pediatric age bands | population=school-age child after relevant thyroid exposure, indication=thyroid radioiodine blockade. 0.13 g | Q7 | Q6 (2014) |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf, PDF p. 119. Potassium iodide in overlapping pediatric age bands | population=infant 1 to 11 months after relevant thyroid exposure, indication=thyroid radioiodine blockade. 0.065 g | Q7 | Q8 (2014) |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf, PDF p. 119. Potassium iodide in overlapping pediatric age bands | population=neonate after relevant thyroid exposure, indication=thyroid radioiodine blockade. 0.065 g | Q7 | Q9 (2014) |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 91. Whole beef steak cooking temperature | product=whole beef steaks. 54.44444 °C | Q11 | Q10 (2026) |

## Superseded wording

| Historic document and quantity | Conditions and extracted reading | Evidence | Newest matched evidence |
|---|---|---|---|
| Special-Operations-Forces-Medical-Handbook-2001.pdf, PDF p. 414. Snakebite first aid - cutting | venom setting=general first aid. discouraged | Q14 | Q12 (2026-03-23), Q13 (2026) |
| Special-Operations-Forces-Medical-Handbook-2001.pdf, PDF p. 414. Snakebite first aid - cutting | venom setting=general first aid. discouraged | Q15 | Q12 (2026-03-23), Q13 (2026) |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf, PDF p. 34. field latrine distance from unit groundwater | minimum 3048 cm | Q17 | Q16 (2025) |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf, PDF p. 34. field latrine pit at groundwater level | avoid contact | Q17 | Q18 (2025) |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf, PDF p. 34. field latrine distance from food service | minimum 9144 cm | Q17 | Q16 (2025) |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 81. hand washing in raw food preparation | wash hands | Q20 | Q19 (2026) |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 91. Leftover reheating temperature | food=reheated leftovers. 73.88889 °C | Q22 | Q21 (2026) |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt, line 1009. freezer-safe-temp | -17.77778 °C | Q24 | Q23 (2026) |

## No newer source

| Historic document and quantity | Conditions and extracted reading | Evidence | Newest matched evidence |
|---|---|---|---|
| Special-Operations-Forces-Medical-Handbook-2001.pdf, PDF p. 414. Snakebite first aid - ice | venom setting=general first aid. discouraged | Q15 | No newer matched extraction |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf, PDF p. 117. dried food moisture content before storage | product=grain. 12–15 % | Q25 | No newer matched extraction |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf, PDF p. 117. dried food moisture content before storage | product=beans or legumes. 18 % | Q26 | No newer matched extraction |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf, PDF p. 117. dried food moisture content before storage | product=vegetables. 18 % | Q27 | No newer matched extraction |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf, PDF p. 117. dried food moisture content before storage | product=fruit. 10–14 % | Q28 | No newer matched extraction |
| USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf, PDF p. 17. Storage of salt-cured and smoked lamb cuts | method=historic farm curing and smoking. room-temperature storage assertion | Q29 | Targeted comparison found general meat storage guidance. Same cured-lamb process was unconfirmed. |
| USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt, line 1542. cooking-safe-internal-temp | food preparation=fresh pork, cut unspecified. 71.11111 °C | Q30 | No newer matched extraction |
| Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf, PDF p. 117. dried fruit firmness before storage | pliable or leathery | Q31 | No newer matched extraction |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf, PDF p. 34. field latrine cleaning interval | daily | Q32 | No newer matched extraction |
| Army-TB-MED-593-Field-Waste-Management-2006.pdf, PDF p. 34. field latrine distance from billeting | minimum 3048 cm | Q17 | No newer matched extraction |
| EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf, PDF p. 11. household well routine testing frequency | annual | Q33 | No newer matched extraction |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf, PDF p. 19. post-slaughter carcass internal chilling deadline | animal=beef. 1440 min | Q34 | No newer matched extraction |
| USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf, PDF p. 19. post-slaughter carcass internal chilling temperature | animal=beef. maximum 4.444444 °C | Q34 | No newer matched extraction |

## Unresolved

| Historic document and quantity | Conditions and extracted reading | Evidence | Newest matched evidence |
|---|---|---|---|
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 246. CPR compression rate | arrest setting=general manual resuscitation, population=adult or general. 80–100 compressions/min | Q36 | Q35 (2026-03-23). Latest readings mix results or overlap |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 246. CPR compression rate | arrest setting=general manual resuscitation, population=adult or general. 80–100 compressions/min | Q37 | Q35 (2026-03-23). Latest readings mix results or overlap |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 113. Poison ingestion - decontamination and referral | consciousness=responsive, exposure=unresolved. statement | Q38 | Condition, value attribution or edition unresolved |
| Special-Operations-Forces-Medical-Handbook-2001.pdf, PDF p. 411. Poison ingestion - decontamination and referral | consciousness=unresolved, exposure=unresolved. statement | Q39 | Condition, value attribution or edition unresolved |
| Special-Operations-Forces-Medical-Handbook-2001.pdf, PDF p. 411. Poison ingestion - induced vomiting | consciousness=unresolved, exposure=unresolved. statement | Q40 | Condition, value attribution or edition unresolved |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf, PDF p. 113. Tourniquet duration and conversion | setting=emergency limb hemorrhage. 15 min | Q41 | Condition, value attribution or edition unresolved |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf, PDF p. 113. Tourniquet timed release interval | setting=emergency limb hemorrhage. 15 min | Q41 | Q42 (2018). PdfBox interleaves the ORNL columns. Page review is needed for the surrounding conditions. |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 248. First aid - blind or visible finger sweep | consciousness=unresponsive, population=adult. statement | Q43 | Condition, value attribution or edition unresolved |
| Special-Operations-Forces-Medical-Handbook-2001.pdf, PDF p. 460. First aid - coral wound cleansing | statement | Q44 | Condition, value attribution or edition unresolved |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 248. First aid - limb elevation in hemorrhage | bleeding setting=unresolved. statement | Q43 | Condition, value attribution or edition unresolved |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 248. First aid - pressure-point or wound packing | bleeding setting=unresolved. statement | Q43 | Condition, value attribution or edition unresolved |
| HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf, PDF p. 278. First aid - pressure-point or wound packing | bleeding setting=unresolved. statement | Q45 | Condition, value attribution or edition unresolved |
| ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf, PDF p. 34. nuclear-sheltering-duration | exposure scenario=substantial fallout zone, timing qualifier=minimum. 4320 min | Q46 | PdfBox interleaves the ORNL columns. Page review is needed for the surrounding conditions. |

### Unresolved candidate coverage

The examples above prioritize source layout, poisoning and first aid. The CLI JSON retains every unresolved candidate and its exact quote. Candidate counts include overlapping selectors.

| Quantity | Unresolved readings |
|---|---:|
| CPR compression rate | 2 |
| CPR initial intervention order | 2 |
| Choking, conscious | 4 |
| Choking, unconscious | 1 |
| First aid - CPR assessment interval | 1 |
| First aid - blind or visible finger sweep | 1 |
| First aid - burn cooling and cover | 10 |
| First aid - chemical eye irrigation | 1 |
| First aid - coral wound cleansing | 2 |
| First aid - immobilization or reduction | 21 |
| First aid - knocked-out tooth care | 5 |
| First aid - limb elevation in hemorrhage | 1 |
| First aid - pressure-point or wound packing | 6 |
| First aid - pulse and breathing check | 3 |
| First aid - rabies exposure management | 4 |
| First aid - wound irrigation or closure | 6 |
| Medication - treatment quantity | 451 |
| Medication - use or contraindication | 617 |
| Poison ingestion - decontamination and referral | 3 |
| Poison ingestion - induced vomiting | 3 |
| Potassium iodide dose by age | 8 |
| Tourniquet duration and conversion | 3 |
| Tourniquet routine loosening | 3 |
| Tourniquet timed release interval | 1 |
| canning-process-time | 2 |
| cooking-safe-internal-temp | 4 |
| dried food post-processing insect treatment duration | 2 |
| heat-water-intake | 2 |
| heat-work-rest | 2 |
| hypothermia-warmed-fluid-temp | 1 |
| nuclear-sheltering-duration | 1 |
| ors-recipe | 16 |
| refrigerator-safe-temp | 2 |
| water-boil-duration | 6 |
| water-chlorine-contact-time | 11 |
| water-daily-need | 2 |
| water-iodine-dose | 5 |

## Verbatim extracts

**Q1. Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 95 · 2026-03-23 · OWN · no manifest status flags · PdfBox cache · offset 752

```text
• Compression to Ventilation Ratio: If you are performing CPR alone, do cycles of 30 chest

compressions to two rescue breaths (mouth-to-mouth or mouth-to-mask).
```

**Q2. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 265 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 215

```text
Proficiency Condition Behavior Performance Standards 

 (con’t) 
f. assessing for signs of 

circulation by looking for 
normal breathing, coughing, or 
movement; 

g. if no pulse, properly locating 
hand positions for chest 
compressions and 
administering 15 chest 
compressions followed by 2 
ventilations; 

h. continuing CPR for a total of 4 
cycles (one minute) of 15:2; 

i. after performing 1 minute CPR, 
reassess breathing and pulse; 

j. if no pulse or breathing, 
continue CPR; 

k. if pulse but no breathing, 
continue rescue breathing; and 

l. if pulse and breathing present, 
place victim in recovery 
position (on side).
```

**Q3. Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf** · PDF p. 14 · 1998 · OWN · historic, source-url-unrecorded, edition-unrecorded · PdfBox cache · offset 512

```text
When one rescuer performs CPR, as shown in figure 1-4, the ratio of compressions to ventilations is 
15 to 2.
```

**Q4. Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 95 · 2026-03-23 · OWN · no manifest status flags · PdfBox cache · offset 914

```text
If there are two rescuers,

the ratio can be 30:2 or continuous chest compressions with ventilation being delivered by the other

rescuer.
```

**Q5. Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf** · PDF p. 15 · 1998 · OWN · historic, source-url-unrecorded, edition-unrecorded · PdfBox cache · offset 150

```text
The ratio for two-person CPR is 5 
compressions to 1 ventilation.
```

**Q6. Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf** · PDF p. 76 · 2014 · OWN · no manifest status flags · PdfBox cache · offset 2091

```text
Children and adolescents 3 to 18 years of age with thyroid exposure ≥ 0.05 Gy (5 rad) 65 mg per day
```

**Q7. ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf** · PDF p. 119 · 1979 · OWN · historic · direct pypdf · offset 1882

```text
The recommended 
expedient daily doses of a saturated solution 
(approximately 130 mg for adults and children, and 
65 mg for infants) are as follows: 
* For adults and children, 4 drops per day of a 
saturated solution of potassium iodide. 
* For infants less than 12 months old, 2 drops 
per day of a saturated solution of potassium 
iodide.
```

**Q8. Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf** · PDF p. 76 · 2014 · OWN · no manifest status flags · PdfBox cache · offset 2193

```text
Infants 1 month to 3 years of age with thyroid exposure ≥ 0.05 Gy (5 rad) 32 mg per day
```

**Q9. Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf** · PDF p. 76 · 2014 · OWN · no manifest status flags · PdfBox cache · offset 2283

```text
Neonates from birth to 1 month with thyroid exposure ≥ 0.05 Gy (5 rad) 16 mg per day
```

**Q10. USDA-FSIS-Meat-Food-Safety-2026.md** · line 27 · 2026 · OWN · no manifest status flags · original text · offset 1545

```text
Beef, Pork, Veal and Lamb Steaks, Chops and Roasts
145 degrees F (62.8 degrees C) and allow to rest for at least 3 minutes
```

**Q11. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 91 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 49

```text
Beef steaks (rare) 130ºF (54.4ºC) 
or as per customer 
request
```

**Q12. Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 180 · 2026-03-23 · OWN · no manifest status flags · PdfBox cache · offset 293

```text
DO NOT attempt to cut open the bite or suck out the venom.
```

**Q13. JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf** · PDF p. 27 · 2026 · OWN · no manifest status flags · PdfBox cache · offset 2950

```text
1. DO NOT cut, suck, electrocute, burn, or use chemicals on the envenomation site.
```

**Q14. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 414 · 2001 · OWN · unmanifested, owner-gated · PdfBox cache · offset 458

```text
Do not incise over the puncture site.
```

**Q15. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 414 · 2001 · OWN · unmanifested, owner-gated · PdfBox cache · offset 2551

```text
10. DO NOT cauterize, incise, or amputate the bite site. DO NOT apply electric shock or pack bitten limb 
 in ice.
```

**Q16. Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf** · PDF p. 80 · 2025 · OWN · no manifest status flags · PdfBox cache · offset 2239

```text
 Located at least 300 feet downwind and downhill from unit food service facilities and at least
100 feet from any unit ground water source.
```

**Q17. Army-TB-MED-593-Field-Waste-Management-2006.pdf** · PDF p. 34 · 2006 · OWN · no manifest status flags · PdfBox cache · offset 341

```text
The following aspects must be considered: 
 (1) Locate latrines at least 300 feet downwind and downhill from unit food service facilities 
and at least 100 feet from any unit ground-water source. 
 (2) Do not dig latrines to the ground-water level or in places where pit contents may drain 
into water sources. 
 (3) Build latrines at least 100 feet from billeting but within a reasonable distance for easy 
access for troops. 
 (4) Dig a drainage ditch around the edges of the latrine to keep out rainwater and other 
surface water. 
 b.
```

**Q18. Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf** · PDF p. 80 · 2025 · OWN · no manifest status flags · PdfBox cache · offset 2381

```text
 Latrines are not dug to the ground water level or in places where pit contents may drain into the
water source.
```

**Q19. USDA-FSIS-Meat-Food-Safety-2026.md** · line 17 · 2026 · OWN · no manifest status flags · original text · offset 1104

```text
Clean — Wash hands and surfaces often.
```

**Q20. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 81 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 308

```text
Keep hot food items hot and cold food items cold; 
 Rapidly chill cooked foods (to 41o F/5o C or less) if they are not to be eaten 

immediately; 
 Persons with diarrhea, vomiting, or open sores on their hands should not 

prepare food until they have fully recovered; 
 All food handlers should wash hands frequently, especially after handling raw 

meat and fish; 
 Protect food from insects, rodents, and other animals.
```

**Q21. USDA-FSIS-Meat-Food-Safety-2026.md** · line 51 · 2026 · OWN · no manifest status flags · original text · offset 2225

```text
Leftovers
165 degrees F (73.9 degrees C)
```

**Q22. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 91 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 804

```text
When leftovers are reheated, the internal temperature must 
reach 165ºF.
```

**Q23. USDA-FSIS-Meat-Food-Safety-2026.md** · line 186 · 2026 · OWN · no manifest status flags · original text · offset 18545

```text
Make sure the refrigerator temperature is at 40 °F or below and the freezer is at 0°F or below.
```

**Q24. USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt** · line 1009 · 1981 · OWN · historic, source-url-unrecorded · original text · offset 44085

```text
• maintain the freezer at a temperature of 0° F or less for storage
```

**Q25. Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf** · PDF p. 117 · 1984-09 · OWN · historic · PdfBox cache · offset 970

```text
Dried food moisture content: 12-
15%.
```

**Q26. Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf** · PDF p. 117 · 1984-09 · OWN · historic · PdfBox cache · offset 1259

```text
Dried food moisture 
content: 18%.
```

**Q27. Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf** · PDF p. 117 · 1984-09 · OWN · historic · PdfBox cache · offset 1492

```text
Dried food moisture 
content: 18%.
```

**Q28. Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf** · PDF p. 117 · 1984-09 · OWN · historic · PdfBox cache · offset 1708

```text
Dry fruit moisture content: 
10-14%.
```

**Q29. USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf** · PDF p. 17 · 1967 · OWN · historic, source-url-unrecorded, licence-unconfirmed · direct pypdf · offset 1937

```text
If smoked
lamb cuts are to be stored at ordinary
room temperatures for several months,
they should be cooled and wrapped in
paper and muslin.
```

**Q30. USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt** · line 1542 · 1981 · OWN · historic, source-url-unrecorded · original text · offset 68991

```text
Fresh pork, smoked picnic shoulder, shoulder roll, and other smoked
products should be cooked to an internal temperature of 160° F (71°
C).
```

**Q31. Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf** · PDF p. 117 · 1984-09 · OWN · historic · PdfBox cache · offset 1745

```text
Dried fruit is leathery, pliable, tough, slightly darkened.
```

**Q32. Army-TB-MED-593-Field-Waste-Management-2006.pdf** · PDF p. 34 · 2006 · OWN · no manifest status flags · PdfBox cache · offset 1097

```text
The latrines should be cleaned daily to help prevent the spread of disease.
```

**Q33. EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf** · PDF p. 11 · 2002-01 · OWN · no manifest status flags · PdfBox cache · offset 1070

```text
• Have the well tested once a year for coliform bacteria, nitrates, and other
contaminants
```

**Q34. USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf** · PDF p. 19 · 1973 · OWN · historic, source-url-unrecorded, licence-unconfirmed · PdfBox cache · offset 344

```text
Packers have practically solved the

problem of bone sours by chilling the

fresh, warm carcass to an internal tem-

perature of less than 40° F. within 24

hours.
```

**Q35. Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf** · PDF p. 95 · 2026-03-23 · OWN · no manifest status flags · PdfBox cache · offset 438

```text
• Compression Rate: Perform compressions at a rate of 100 to 120 compressions per minute.
```

**Q36. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 246 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 304

```text
Given a resuscitation mannequin, the candidate will demonstrate The candidate will use the
when asked to demonstrate proper proper CPR compressions for 2 resuscitation mannequin to
CPR compressions for 2 minutes, minutes. demonstrate proper CPR

compressions for 2 minutes,
ensuring all of the following: cycles
of 15 compressions followed by 2
slow ventilations are maintained,
compressions are administered at a
rate of 80 - 100 compressions per
minute, compression depths are 1½
to 2 inches, and the patient is
reassessed for breathing and pulse
after the fourth cycle.
```

**Q37. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 246 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 1077

```text
Entrance of second person CPR, when asked to minutes while the first candidate demonstrate proper two person
rescuer perform two person CPR, maintains proper ventilations; after CPR compressions and for 2

two minutes, the candidates will minutes, ensuring all of the
switch positions and continue two following: cycles of 5 compressions
person CPR. followed by 1 slow ventilation are

maintained, compressions are
administered at a rate of 80 - 100
compressions per minute,
compression depths are 1½ to 2
inches, and the patient is reassessed
for breathing and pulse after the
fourth cycle.
```

**Q38. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 113 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 507

```text
High temperatures should be treated like heatstroke. A fully 
conscious patient who has ingested an overdose orally should be forced to vomit or 
gastric lavage should be instituted to remove any unabsorbed drug, taking care to 
avoid aspiration.
```

**Q39. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 411 · 2001 · OWN · unmanifested, owner-gated · PdfBox cache · offset 0

```text
5-142

 20 minutes of ingestion), gastric lavage, and/or activated charcoal to minimize toxins in the GI tract (see 
 below).
NOTE: Inducing diarrhea is NOT effective and is likely to make the patient worse (dehydration, uid/electrolyte 
imbalance).
```

**Q40. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 411 · 2001 · OWN · unmanifested, owner-gated · PdfBox cache · offset 253

```text
Syrup of ipecac - effective in some cases if administered within 20 minutes of ingestion.
```

**Q41. ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf** · PDF p. 113 · 1979 · OWN · historic · PdfBox cache · offset 1955

```text
Release the tourniquet 
Red, Cross and civil defense booklets and courses. pressure about every 15 minutes, to allow enough 
This knowledge, with a stock of basic first aid blood to reach the flesh beyond the tourniquet and 
supplies, would reduce suffering and prevent many keep it alive.
```

**Q42. WHO-ICRC-Basic-Emergency-Care-2018.pdf** · PDF p. 170 · 2018 · OWN · no manifest status flags · PdfBox cache · offset 2611

```text
• The tourniquet should be released every 2 hours for at least 10 minutes.
```

**Q43. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 248 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 304

```text
Given a resuscitation mannequin, the candidate will demonstrate the The candidate will use the
when asked to demonstrate the proper series of actions for an resuscitation mannequin to
proper series of actions for an unconscious adult with a foreign correctly demonstrate the proper
adult with a foreign body airway body airway blockage until series of actions for an unconscious
blockage and slipping into an attempts are successful. adult with a foreign body airway
unconscious state, blockage by doing all of the

following until attempts are
successful: establishes patient’s
unresponsiveness; calls for help;
opens airway by using head-tilt/chin
lift; attempts to ventilate; when told
1st attempt is unsuccessful,
repositions head and attempts to
ventilate a 2nd time; when told 2nd

attempt is unsuccessful and victim is
unconscious, performs up to 5
abdominal or chest thrusts using
proper hand placement; performs
tongue-jaw lift and finger sweep;
repeats repositioning of the head
and ventilation attempts until told
attempts are successful.

.3 control bleeding Given a rescue mannequin with a the candidate will use the rescue Using the rescue mannequin, the
bleeding injury simulated or mannequin with a simulated or candidate will correctly demonstrate
described and asked to demonstrate described bleeding injury to proper bleeding control techniques,
proper bleeding control techniques, demonstrate proper bleeding control taking into consideration the
taking into consideration the techniques, taking into location and severity of the injury,
location and severity of the injury, consideration the location and by doing the following: applying

severity of the injury. direct pressure; elevating the
extremity; and applying pressure at
the appropriate pressure point.
```

**Q44. Special-Operations-Forces-Medical-Handbook-2001.pdf** · PDF p. 460 · 2001 · OWN · unmanifested, owner-gated · PdfBox cache · offset 1632

```text
Promptly clean with hydrogen peroxide or 10% povidone-iodine solution and debride the wound.
```

**Q45. HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf** · PDF p. 278 · 2003 · OWN · no manifest status flags · PdfBox cache · offset 670

```text
2. location of the brachial and 
femoral pressure points; and
```

**Q46. ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf** · PDF p. 34 · 1979 · OWN · historic · PdfBox cache · offset 2511

```text
Most people should stay inside their shelters for 

at least two or three days, even if they are in a locality 
HOW TO RESPOND TO ATTACK WARNINGS far from a probable target and even if fallout meter 
DURING A WORSENING CRISIS readings prove there is no dangerous fallout.
```

## Verification

| Check | Result |
|---|---|
| Python compile | Tested. All audit modules compile. |
| Python runtime | Tested. Complete read-only audit run on the local kit and preferred PdfBox cache. |
| Comparator and evidence | Tested. All 16 Python tests passed, with the previous audit recall gate enabled. Verified every quote used by this report at its original source offset. |
| Runtime on Android | Not tested. |

From the Session 4 worktree, set BASTION_AUDIT_KIT to the local kit path and run:

```powershell
python -B -m unittest discover -s tools/safety-audit -v
python -B tools/safety-audit/historic.py $env:BASTION_AUDIT_KIT
```
