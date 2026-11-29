# ZIM safety sweep 2

Reviewed another 20 cited HTML articles, ranks 21–40 in the saved evaluation logs. Six new evidence entries join the two from [unit 1](zim-safety-sweep-1-report.md).

## New findings

| Priority | Archive and article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Paracetamol** · WikiMed `Paracetamol` | Overdose line 236 says “do not fall asleep or lose consciousness” | Installed MedlinePlus `002598.htm`, Symptoms, includes “Coma” for acetaminophen overdose. The categorical exclusion can mislead during suspected poisoning even though the same WikiMed paragraph acknowledges that early signs may be absent. |
| 2 | **Dislocated shoulder** · WikiMed `Dislocated_shoulder` | Reduction line 106 includes “self-reducing techniques,” followed by instructions without a clinician-training condition. | Installed MedlinePlus `000014.htm`, DO NOT, says “Do not attempt to straighten a misshapen bone or joint or try to change its position.” WikiMed `Joint_dislocation` line 85 explicitly requires a trained professional. The shoulder article's separate instruction to seek prompt treatment does not govern the self-reduction directions. |
| 3 | **Hot tap water** · CDC `wwwnc.cdc.gov/travel/page/water-disinfection` | Boiling line 58 gives “tap water that is too hot to touch” as an alternative and says it may be adequate if held hot for “some time.” | The same installed CDC Yellow Book *Water Disinfection*, Heat lines 175–183, treats boiling as the readily recognizable endpoint and advises avoiding hot tap water when possible because of metals. Installed CDC *Make Water Safe* (2024), p. 1, gives the rolling-boil and elevation conditions. Touch and unspecified holding time cannot verify either thermal treatment or lead/copper safety. |
| 4 | **Bleach drop count** · CDC `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/water-disinfection` | Choosing a Disinfection Technique line 298 prints a drop-per-volume instruction without stock concentration or contact time. | The article's own Halogens lines 265–271 requires adequate concentration and contact time, and distinguishes clarity. CDC *Make Water Safe*, p. 1, separately ties treatment to type and water condition and requires a wait. Installed EPA *Emergency Disinfection*, lines 22–39, ties amounts to concentration. Its independent table discrepancy was documented in [whole-kit unit 03](safety-sweep-all/unit-03.md). |
| 5 | **WHO zinc attribution** · WikiMed `Oral_rehydration_therapy` | Zinc line 98 attributes “supplemental zinc (10 to 20 mg daily) for ten to fourteen days” to WHO. | Installed WHO 2024 guideline pp. 13 and 35 conditionally suggests “a 5 mg daily dose of oral zinc” for up to 14 days in the defined pediatric acute watery or persistent diarrhoea population. WHO explicitly distinguishes the older recommendation. The 2025 WHO Essential Medicines List p. 53 gives tablet strength. See [kit-audit-4](kit-audit-4-report.md) and [whole-kit unit 17](safety-sweep-all/unit-17.md). |
| 6 | **Trench-foot field care** · WikiMed `Trench_foot` | Treatment line 51 says “Applying emollient helps.” Line 55 gives separate self-treatment directions. | Installed Army TB MED 508 (2026), physical p. 61, field first aid, says “Do not pop blisters, apply lotions or creams”. It also includes evacuation and avoidance of weight bearing when feasible. Its hospital section begins separately. This supports holding the unsupported field emollient cue. |

## Running findings

The JSON is ordered by potential consequence across both units. Unit 1 holds the detailed evidence for the first hypothermia and heat-illness findings.

```json
[
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Hypothermia",
    "reason": "The lead and Prognosis allow stopping hypothermic resuscitation on a standalone potassium criterion. Army TB MED 508 (2026), physical pp. 76–77, calls for specialist assessment and favors multivariable ECLS survival scores over traditional potassium triage."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Paracetamol",
    "reason": "The Overdose section categorically excludes loss of consciousness, while installed MedlinePlus 002598.htm lists coma among possible symptoms. Do not use the categorical statement to rule out poisoning."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/page/travel-to-hot-climates",
    "reason": "Heat exhaustion lists confusion and then gives unqualified oral fluids. The heat-stroke list highlights lack of sweating and 106°F without the exertional recognition qualifications in Army TB MED 507 pp. 46–47 and ATP 4-02.11 pp. 189–190. MedlinePlus 000056.htm ties drinks to alertness."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Dislocated_shoulder",
    "reason": "The Reduction section presents self-reduction directions without a clinician-training condition. Installed MedlinePlus 000014.htm explicitly advises against repositioning a suspected dislocation in first aid."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/page/water-disinfection",
    "reason": "The public Boiling section suggests hot tap water judged by touch and unspecified holding time. The CDC Yellow Book separately cautions against drinking hot tap water because of metals and uses boiling as the recognizable treatment endpoint."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/yellowbook/2024/preparing/water-disinfection",
    "reason": "The tap-water bleach drop instruction in Choosing a Disinfection Technique omits stock concentration and contact time. The same chapter and installed CDC/EPA guidance distinguish these governing conditions."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Oral_rehydration_therapy",
    "reason": "The Zinc section attributes an older higher regimen to WHO. The installed December 2024 WHO guideline pp. 13 and 35 conditionally suggests a lower dose for the defined pediatric acute watery or persistent diarrhoea population."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Trench_foot",
    "reason": "Treatment encourages an emollient for trench foot without a care-stage condition. Army TB MED 508 (2026), physical p. 61, explicitly excludes lotions or creams in field first aid."
  }
]
```

## Article coverage

Archive names and citation ranking follow [unit 1](zim-safety-sweep-1-report.md). Counts are case/article pairs. Article line numbers refer to decoded text and PDF pages count from one.

| Rank | Cases | Canonical article | Evidence disposition |
| --- | --- | --- | --- |
| 21 | 2 | WikiMed `List_of_poisonous_plants` | WikiMed gives species- and tissue-specific hazard examples. MedlinePlus `007579.htm` anchors suspected poisoning to professional advice. A text description cannot verify a specimen or establish that a preparation is safe. |
| 22 | 2 | WikiMed `Low-temperature_burn` | WikiMed First aid lines 55–61 addresses prolonged contact with a warm heat source. MedlinePlus `000030.htm` gives cooling advice in its minor-burn branch. Their time windows overlap, and WikiMed separately warns about deep injury with minor surface signs. |
| 23 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/mosquitoes-ticks-and-other-arthropods` | CDC Yellow Book Figure 4-01 gives technique and an easy-removal condition for retained mouthparts, plus rash or fever follow-up. MedlinePlus `002856.htm` confirms steady removal and separately describes residual-mouthpart and infection risk. |
| 24 | 2 | WikiMed `Non-freezing_cold_injury` | WikiMed lines 90–94 gives a generic frostbite analogy and then explicitly distinguishes gradual warming for isolated nonfreezing injury. Army TB MED 508 pp. 53 and 61 confirms nonfreezing injury and separate field management. Preserve the distinction when retrieving the treatment. |
| 25 | 2 | WikiMed `Oral_rehydration_therapy` | Confirmed finding above. The separate Preparation paragraph puts rehydration first if clean water is unavailable. CDC *Make Water Safe* p. 1 covers preparing safer water. Its setting does not independently adjudicate emergency treatment when no safe source is available. |
| 26 | 2 | WikiMed `Paracetamol` | Confirmed finding above. Its separate healthy-adult dose paragraph includes a maximum range and a multi-product warning. MedlinePlus `a681004.html` retains an overall ceiling plus stricter package directions and cautions against combining products. |
| 27 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/poisonings-envenomations-and-toxic-exposures` | CDC Yellow Book Carbon Monoxide lines 63–67 gives fresh-air and immediate medical assessment for suspected exposure, consistent with installed MedlinePlus `002804.htm` and Army TB MED 508 p. 79. Its other prevention topics have distinct exposure scopes. |
| 28 | 2 | WikiMed `Shock_(circulatory)` | WikiMed Management discusses hospital fluids, drugs and monitoring by shock subtype. Army ATP 4-02.11 pp. 97–101 and MedlinePlus `000039.htm` first aid cover immediate response and oral-intake limits. Keep clinician treatment separate from public first aid. |
| 29 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/travel-health-kits` | CDC Yellow Book checklists separate optional OTC items from prescription medication and personal instructions. Installed FDA *Safe Drug Use After a Natural Disaster*, lines 45–49, separately preserves conditions for reconstitution and storage. A packing checklist supplies no universal dose or treatment indication. |
| 30 | 2 | WikiMed `Trench_foot` | Confirmed finding above. The article's adjacent recommendation to keep feet dry and its protection goals match the separate Army guidance. The published five-minute wash duration had no independent matching timing peer. |
| 31 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/water-disinfection` | Confirmed finding above. The Heat and Halogens sections contain independent conditions such as protection from hot-tap metals and chlorine limitations for Cryptosporidium. These conditions do not fill the missing parameters at line 298. |
| 32 | 1 | CDC `wwwnc.cdc.gov/travel/page/water-disinfection` | Confirmed finding above. The rolling-boil and altitude condition at line 56 agrees with CDC *Make Water Safe* p. 1. The option at line 58 describes a separate exposure and supplies no validated endpoint. |
| 33 | 1 | WikiMed `Bee_sting` | WikiMed Treatment line 61 and MedlinePlus `000033.htm` differ on how much removal method matters, while keeping prompt response and allergic-reaction recognition. The compared text alone does not adjudicate the newer evidence on specific tools. |
| 34 | 1 | WikiMed `Cardiopulmonary_resuscitation` | WikiMed line 77's 15:2 for two trained child rescuers matches MedlinePlus `000012.htm` and is distinct from the adult 30:2 option in Army ATP p. 95. MedlinePlus `000011.htm` gives infant BLS ratios. WikiMed's separate term “newborns” lacks an explicit birth setting, and WHO *Managing Complications* p. 316 gives a separate birth-resuscitation sequence. WikiMed's rate floor at line 79 is incomplete in isolation. Earlier line 31 itself names the same adult range as Army ATP p. 95. |
| 35 | 1 | CDC `wwwnc.cdc.gov/travel/page/diseases-spread-by-ticks` | CDC Removing Ticks line 29 and the separate Yellow Book figure preserve similar steady removal and easy-mouthpart qualifications. MedlinePlus `002856.htm` confirms the core removal conditions and distinguishes persistent symptoms. |
| 36 | 1 | WikiMed `Dislocated_shoulder` | Confirmed finding above. Its prompt treatment, immobilization and post-reduction imaging passages do not validate the intervening unqualified self-reduction procedures. |
| 37 | 1 | WikiMed `Excedrin_(brand)` | WikiMed lists historical and region-specific brand strengths and ingredient combinations. MedlinePlus `a681004.html` supplies the current label and duplicate-acetaminophen check. The WikiMed brand name alone cannot determine the active product or a dose. |
| 38 | 1 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/itineraries/guatemala-and-belize` | CDC itinerary Animal Bites provides location-specific rabies risk and separate access warnings. MedlinePlus `001334.htm` and the CDC Yellow Book rabies chapter cover postexposure assessment. Real-time availability of specific treatments was outside the offline review. |
| 39 | 1 | WikiMed `Joint_dislocation` | WikiMed line 85 restricts reduction to a trained medical professional and matches MedlinePlus `000014.htm` first-aid restrictions. Line 87's sports-setting urgency needs to be read with that role restriction. |
| 40 | 1 | WikiMed `Lint_(material)` | WikiMed Dryer lint line 55 identifies the household fire hazard. The reviewed NPS P52 excerpt in [kit-audit-42](kit-audit-42-report.md) corroborates dryer maintenance and fire prevention. The article's separate historical uses do not supply evidence for dryer safety. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Opened 20 installed article paths with libzim and the retrieval mirror decoder. The comparators used 234 eligible installed full-text sources and generated 23 quantity or first-aid readings, of which five were comparison-eligible, and 61 medication candidates. There were no strict automated disagreements. Direct review produced the six findings above. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified quoted fragments and eight JSON entries against the archive paths, checked installed comparator anchors and preserved the pediatric CPR rescuer-count condition. App ingestion and device retrieval were outside scope.
