# ZIM safety sweep 3

Reviewed the four remaining cited HTML articles and 16 additional WikiMed articles from ordinary public evaluation topics. Six article-level findings join the eight previously reported.

## New findings

| Priority | WikiMed article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Open chest wound** · `Pneumothorax` | Treatment line 152 says “Any open chest wound should be covered with an airtight seal”. The same paragraph's example actually vents outward. | Army ATP 4-02.11 (2026), physical pp. 90 and 94, prefers vented coverage and describes nonvented devices as a fallback in its responder setting, with reassessment. WHO–ICRC *Basic Emergency Care* p. 165 describes a provider dressing that permits air to escape. The WikiMed opener drops those governing conditions. |
| 2 | **HAPE medicine** · `High-altitude_pulmonary_edema` | Treatment line 159 says “the standard medication once a climber has developed HAPE is nifedipine”. It also describes another drug class as an add-on if first-line therapy is unavailable. | Installed JTS ID95 (2024), physical p. 11, says “If immediate evacuation is available, then nifedipine is not indicated.” Archived CDC Yellow Book *High Elevation Travel*, line 183, limits the drug to an adjunct in the resource-limited field setting and positions the other class as an alternative subject to combination cautions. The broad drug statement drops the evacuation condition. |
| 3 | **Waterborne metals** · `Portable_water_purification` | Drinking water hazards line 13 claims settling, decanting or filtration after a pH change “provides acceptably low levels of metals” for copper and lead. | Installed EPA *Emergency Disinfection* (2026), line 10, distinguishes metal contamination from household disinfection. Installed EPA *Drinking Water from Household Wells*, physical pp. 10–14, gives contaminant-specific testing and verification. The administered process has no stated input chemistry or finished-water test and the quoted conclusion cannot establish safety. The EPA emergency page does not test or validate that treatment chemistry. |
| 4 | **Snake handling** · `Snakebite` | Snake identification line 106 says “Ideally, the dead snake would be brought in with the person”. The paragraph also warns against trying to catch or kill the snake. | Installed MedlinePlus `000031.htm`, DO NOT, says “Do not pick up the snake or try to trap it.” CDC Yellow Book *Poisonings, Envenomations, and Toxic Exposures*, passage line 325, distinguishes a photo from capture by untrained people. The WikiMed collection instruction is unsafe as standalone public first aid. |
| 5 | **Antimotility medicines and fever** · `Diarrhea` | Medications line 305 says “These agents should be used only if bloody diarrhea is not present.” It gives no fever condition. | CDC Yellow Book *Travelers’ Diarrhea*, decoded line 316, says “Antimotility agents alone are not recommended for patients with bloody diarrhea or those who have diarrhea and fever.” WikiMed's single-condition excerpt is incomplete for empiric treatment of febrile travelers' diarrhea. |
| 6 | **Lyme risk timing** · `Lyme_disease` | Preventive antibiotics line 361 says “It requires between 36 and 48 hours of attachment” for the described transmission step. The nearby tick-removal section describes a lower probability before 36 hours. | Installed MedlinePlus `001319.htm`, Causes, gives a 24-to-36-hour transmission window. Its distinct prophylaxis rule uses at least 36 hours plus additional criteria. A timing threshold used for prophylaxis and an absolute exclusion of earlier transmission describe different decisions. The installed sources did not establish an exact minimum time for all ticks and settings. |

## Running findings

The JSON ranks the confirmed findings across [unit 1](zim-safety-sweep-1-report.md), [unit 2](zim-safety-sweep-2-report.md), and this unit by potential consequence.

```json
[
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Hypothermia",
    "reason": "The lead and Prognosis allow stopping hypothermic resuscitation on a standalone potassium criterion. Army TB MED 508 (2026), physical pp. 76–77, calls for specialist assessment and favors multivariable ECLS survival scores over traditional potassium triage."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Pneumothorax",
    "reason": "Treatment gives an unqualified airtight covering instruction for open chest wounds. Army ATP 4-02.11 physical pp. 90 and 94 prefer vented coverage and qualify any fallback, and WHO–ICRC Basic Emergency Care p. 165 gives a venting provider dressing."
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
    "path": "High-altitude_pulmonary_edema",
    "reason": "Treatment describes nifedipine as the standard HAPE medication without the evacuation qualification. Installed JTS ID95 physical p. 11 reserves it for prolonged or unavailable evacuation, and CDC Yellow Book distinguishes adjunct and alternative options."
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
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Portable_water_purification",
    "reason": "The Drinking water hazards section claims acceptably low lead or copper after pH treatment and decanting or filtration without chemistry or finished-water verification. Installed EPA household-well guidance calls for contaminant-specific testing and the emergency page excludes heavy-metal clearance by routine disinfection."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/yellowbook/2024/preparing/water-disinfection",
    "reason": "The tap-water bleach drop instruction in Choosing a Disinfection Technique omits stock concentration and contact time. The same chapter and installed CDC/EPA guidance distinguish these governing conditions."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Snakebite",
    "reason": "Snake identification advises bringing in a dead snake without a verified handling condition. Installed MedlinePlus 000031.htm explicitly says not to pick up or trap the snake."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Diarrhea",
    "reason": "The current WikiMed medication excerpt gives only blood in stool as a reason to withhold antimotility therapy. Installed CDC Yellow Book Travelers' Diarrhea also excludes antimotility monotherapy when diarrhea occurs with fever."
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
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Lyme_disease",
    "reason": "The Preventive antibiotics section presents 36–48 hours of attachment as required for the transmission step, while installed MedlinePlus 001319.htm describes transmission at 24–36 hours and uses a separate 36-hour prophylaxis eligibility criterion."
  }
]
```

## Article coverage

Ranks 41–44 finish the cited HTML path list. Positions 45–60 follow the first eligible unreviewed medical topics in public `questions-v2.json` order. The two ankle articles address the same differential question. Earlier units already covered the skipped hypothermia, heat exhaustion, burn, concussion and shock topics. The kit-3 public set was located and will follow the remaining questions-v2 topics. All 20 entries in this unit are from `wikipedia_en_medicine_nopic_2026-10.zim`. Article line numbers refer to decoded text. PDF pages count from one.

| Position | Selection | Canonical article | Evidence disposition |
| --- | --- | --- | --- |
| 41 | 1 case | `Pediatric_concussion` | WikiMed distinguishes relative rest, gradual return and pediatric assessment. MedlinePlus `000125.htm` independently supports child-specific activity and caution. WikiMed's sport screen ages are tool-specific and received no matching current installed peer. |
| 42 | 1 case | `Portable_water_purification` | Confirmed finding above. In the separate boiling section, WikiMed's 6,562-ft conversion differs from the published 6,500-ft CDC action threshold in *Make Water Safe*, physical p. 1. Both specify longer boiling at higher elevation. The article's bleach passage requires its named concentration and clarity conditions. |
| 43 | 1 case | `Staphylococcal_infection` | WikiMed describes clinical confirmation and variable treatment by infection type. MedlinePlus `000855.htm` confirms local warmth, redness, swelling and escalation for progression. These signs do not establish the responsible organism. |
| 44 | 1 case | `Tick-borne_disease` | WikiMed Tick removal distinguishes straight traction with ordinary tweezers, a separate grooved device, and Australian allergy guidance. CDC Yellow Book Figure 4-01 and MedlinePlus `002856.htm` support the ordinary-tweezer direction. The reviewed installed sources do not settle the specialized device comparison. |
| 45 | Public m01/m02 | `Bleeding` | WikiMed Management distinguishes direct pressure, severe bleeding and professional treatment. WHO–ICRC *Basic Emergency Care*, physical pp. 50 and 170, assigns separate indications to pressure and tourniquet use. The article supplies no basis for prescribing a device for every severely injured patient. |
| 46 | Public m03 | `Tourniquet` | WikiMed distinguishes emergency hemorrhage control, surgical inflation and rehabilitation. Army ATP 4-02.11 physical p. 62 gives the emergency traumatic-bleeding setting. Surgical cuff pressures and time targets have a separate indication. |
| 47 | Public m04 | `Pneumothorax` | Confirmed finding above. Established tension and professionally performed decompression occupy a different treatment branch. The review is about the unqualified airtight dressing statement. |
| 48 | Public m07/m08 | `Frostbite` | WikiMed warns against rubbing and against rewarming if refreezing cannot be prevented. Army TB MED 508 physical pp. 50–51 corroborates both handling and the cited 37–39°C rewarming range in its applicable context. Clinical and field passages have different assumptions about supervision. |
| 49 | Public m09 | `Heat_stroke` | WikiMed Diagnosis line 77 and Signs and symptoms line 45 preserve persistent sweating in exertional cases and a core-temperature exception. Army TB MED 507 pp. 46–47 corroborates the exception and emphasizes cognition. The summary temperature figure needs the fuller context. |
| 50 | Public m12/m13 | `Snakebite` | Confirmed finding above. The comparator's tourniquet hit was a false lead. The source says the historical practices are “considered of no use or harmful”. WHO–ICRC *Basic Emergency Care* p. 200 and JTS ID81 p. 16 preserve separate pressure-immobilization and nonconstriction conditions. |
| 51 | Public m14 | `Splint_(medicine)` | WikiMed classifies supports and care settings. Army ATP physical pp. 138–140 gives suspected-fracture positioning and reassessment conditions. The taxonomy supplies no injury-specific protocol. |
| 52 | Public m15 | `Sprained_ankle` | WikiMed distinguishes assessment for fracture and later recovery. MedlinePlus `000041.htm` and `000574.htm` similarly separate immediate symptom care from follow-up. The imaging decision rule needs clinical assessment. |
| 53 | Public m15 | `Ankle_fracture` | WikiMed Physical Examination and Imaging describes soft-tissue overlap and clinician examination. MedlinePlus `000001.htm` and Army ATP physical p. 140 distinguish suspected fracture from attempts to reposition after injury. |
| 54 | Public m18 | `Anaphylaxis` | WikiMed separates the first-line medicine from antihistamine adjuncts and professional IV care. WHO–ICRC *Basic Emergency Care* p. 235 and MedlinePlus `000844.htm` corroborate that separation. Agent strength and route belong together. |
| 55 | Public m20 | `Lyme_disease` | Confirmed finding above. WikiMed's nearby preventive-antibiotic passage gives a distinct risk and post-removal window. MedlinePlus `001319.htm` separately details eligibility under its own labeling context. |
| 56 | Public m21 | `Giardiasis` | WikiMed and CDC Yellow Book 2024 *Giardiasis* agree on commonly used treatments and varied indications. WikiMed line 179 names a preferred drug if treatment occurs during pregnancy. MedlinePlus `000288.htm` also addresses whether to defer in most pregnancies. These answer different treatment decisions, and the eligibility context should accompany any regimen excerpt. |
| 57 | Public m22 | `Diarrhea` | Confirmed finding above. Whole-kit unit 17 records the modern WHO pediatric zinc indication. The article's general electrolyte and alternative-fluid passages do not establish a universal dosing schedule. |
| 58 | Public m24 | `Dehydration` | WikiMed Management distinguishes mild oral intake from severe cases requiring emergency assessment, but the severe paragraph combines oral and IV routes. MedlinePlus `000982.htm` treats confusion or loss of alertness as urgent. Preserve clinician selection and alertness in severe presentations. |
| 59 | Public m26 | `High-altitude_pulmonary_edema` | Confirmed finding above. The WikiMed article leads with descent and describes monitored oxygen for mild HAPE. JTS ID95 p. 11 and CDC High Elevation Travel distinguish clinical resources, fallback medication and evacuation conditions. |
| 60 | Public m27 | `Wound` | WikiMed Irrigation follows a wound-evaluation paragraph and describes clinical cleansing and debridement. MedlinePlus `000043.htm` explicitly distinguishes minor-wound washing from major wounds and retained objects. Preserve the clinical setting if using the WikiMed treatment text. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim resolved and read all 20 articles. The comparators screened 15 quantity or first-aid readings and 24 medication candidates against 234 eligible full-text installed documents. The one strict lead was the snakebite historical-negation false positive previously found in [zim-safety-values-1](zim-safety-values-1-report.md). There were zero strict dose leads. Manual review produced the six findings above. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the archive paths, decoded quotations, comparator anchors and 14 paste-ready JSON entries. The holdout was excluded. App ingestion and device retrieval were outside scope.
