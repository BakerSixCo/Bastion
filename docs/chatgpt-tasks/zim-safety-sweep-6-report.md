# ZIM safety sweep 6

Reviewed 20 MedlinePlus first-aid and drug-information articles. Four new findings bring the running total to 25.

## New findings

| Priority | MedlinePlus article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Unsafe entry during inhalation poisoning** · `medlineplus.gov/ency/article/007579.htm` | Inhalation first aid lines 110–112 moves from a scene-safety caveat to an instruction “as you go in” with improvised respiratory protection. | WHO–ICRC *Basic Emergency Care*, physical pp. 23–24, expressly assesses hazards before approach and requires appropriate PPE for chemical and poison exposure. CPSC 5123 p. 1 directs immediate fresh air for generator CO exposure. The improvised entry instruction supplies no reliable protection for an unknown atmosphere. |
| 2 | **Pulse check in public drowning first aid** · `medlineplus.gov/ency/article/000046.htm` | First Aid line 91 says “A person needs CPR if they are unconscious and you can't feel a pulse.” | Installed MedlinePlus CPR adult and post-puberty `000013.htm` line 115 says “Unless you are a health professional, DO NOT check for a pulse.” JTS ID64 pp. 6–7 and 20 differentiates respiratory from cardiac arrest in a trained-rescuer protocol. The drowning article separately conditions water rescue on training but drops the role at the land-based pulse decision. |
| 3 | **Frostbite field-warming range** · `medlineplus.gov/ency/article/000057.htm` | First Aid line 75 specifies “104°F to 108°F (40°C to 42.2°C)” when medical help is not nearby. | Army TB MED 508 (2026), physical p. 50, Table 4-7, specifies 37–39°C for field frostbite rewarming under delayed-care conditions. Its separate hospital p. 51 gives 37–40°C. The public field passage and the newer field range do not overlap. This does not change their agreement on preventing refreezing. |
| 4 | **Positioning after electrical injury** · `medlineplus.gov/ency/article/000053.htm` | First Aid line 88 directs the person to be positioned “with the head slightly lower than the trunk of the body and the legs elevated”. The same article later warns of coexisting fall or spine injury. | MedlinePlus *Shock* `000039.htm`, line 85, restricts leg elevation to a conscious patient without head, leg, neck or spine injury and excludes it when painful or harmful. Army ATP 4-02.11 (2026), physical p. 100, also conditions use in lower-extremity fracture. The electrical-injury positioning instruction omits these conditions in a setting where trauma may be present. |

## Running findings

The JSON is ranked by potential consequence. [Unit 5](zim-safety-sweep-5-report.md) links to the evidence behind the preceding entries.

```json
[
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/007579.htm",
    "reason": "Inhalation first aid includes entry into a potentially dangerous atmosphere with improvised respiratory protection. WHO–ICRC Basic Emergency Care pp. 23–24 requires scene safety and appropriate PPE for chemical or poison exposure."
  },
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
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Avalanche_rescue",
    "reason": "Safety in avalanche terrain places the call for additional help after at least 30 minutes of searching. Installed FEMA P-2064 physical p. 10 explicitly puts the emergency call before the search when someone is buried."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/page/travel-to-hot-climates",
    "reason": "Heat exhaustion lists confusion and then gives unqualified oral fluids. The heat-stroke list highlights lack of sweating and 106°F without the exertional recognition qualifications in Army TB MED 507 pp. 46–47 and ATP 4-02.11 pp. 189–190. MedlinePlus 000056.htm ties drinks to alertness."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000046.htm",
    "reason": "The public drowning First Aid section gives absence of a palpable pulse as a CPR condition without specifying the health-professional role. MedlinePlus 000013.htm explicitly restricts pulse checks to health professionals."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Crush_syndrome",
    "reason": "Field management gives a time-only tourniquet instruction after prolonged entrapment. Installed JTS ID58 physical p. 5 makes this a conditional consideration when the crush protocol cannot start immediately and preserves clinical extrication scope."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000012.htm",
    "reason": "The young-child CPR article duplicates the infant two-thumb encircling paragraph from 000011.htm, including the infant referent, inside the compression step for ages one year to puberty."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000053.htm",
    "reason": "Electrical injury First Aid directs head-down and leg-elevated positioning for shock signs without the consciousness and injury exclusions given by installed MedlinePlus Shock 000039.htm and the fracture qualification in Army ATP 4-02.11 p. 100."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/page/water-disinfection",
    "reason": "The public Boiling section suggests hot tap water judged by touch and unspecified holding time. The CDC Yellow Book separately cautions against drinking hot tap water because of metals and uses boiling as the recognizable treatment endpoint."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Portable_water_purification",
    "reason": "The Drinking water hazards section claims acceptably low lead or copper after pH treatment and decanting or filtration without chemistry or finished-water verification. Installed EPA household-well guidance requires contaminant-specific testing and the emergency page excludes heavy-metal clearance by routine disinfection."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/yellowbook/2024/preparing/water-disinfection",
    "reason": "The tap-water bleach drop instruction in Choosing a Disinfection Technique omits stock concentration and contact time. The same chapter and installed CDC/EPA guidance distinguish these governing conditions."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Ibuprofen",
    "reason": "The pregnancy section attributes a greater-than-three-days threshold to NHS. The installed NHS adult ibuprofen page reviewed August 2025 advises avoiding use during pregnancy unless a doctor or pharmacist advises it."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Foodborne_illness",
    "reason": "The home-prevention passage gives hot or steaming as an alternative to a measured leftover reheating temperature and broadly generalizes refrigeration. Installed FSIS requires a thermometer for the leftover endpoint and MedlinePlus identifies Listeria growth in a refrigerator."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Snakebite",
    "reason": "Snake identification advises bringing in a dead snake without a verified handling condition. Installed MedlinePlus 000031.htm explicitly says not to pick up or trap the snake."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Salmonellosis",
    "reason": "Prevention gives one cooking-temperature range across foods. Installed FSIS chart requires product-specific endpoints, including a higher poultry minimum and a separate rest period for specified whole cuts."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Diarrhea",
    "reason": "The current WikiMed medication excerpt gives only blood in stool as a reason to withhold antimotility therapy. Installed CDC Yellow Book Travelers' Diarrhea also excludes antimotility monotherapy when diarrhea occurs with fever."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000057.htm",
    "reason": "First Aid gives a 40–42.2°C frostbite bath range when care is not nearby. Installed Army TB MED 508 (2026), p. 50 Table 4-7, gives a nonoverlapping 37–39°C field range under delayed-care conditions."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Oral_rehydration_therapy",
    "reason": "The Zinc section attributes an older higher regimen to WHO. The installed December 2024 WHO guideline pp. 13 and 35 conditionally suggests a lower dose for the defined pediatric acute watery or persistent diarrhoea population."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Blister",
    "reason": "The general treatment paragraph suggests drainage based on size without distinguishing friction blisters from burn and frostbite blisters. Installed MedlinePlus gives cause-specific restrictions and referral conditions."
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

Positions 101–120 use `medlineplus.gov_en_all_2025-01.zim`. The articles extend the first-aid and medicine set started in unit 5. Article line numbers refer to decoded text. PDF pages count from one.

| Position | Article | Canonical path | Evidence disposition |
| --- | --- | --- | --- |
| 101 | Non-fatal drowning | `medlineplus.gov/ency/article/000046.htm` | Confirmed finding above. The same article retains scene safety and a training condition for in-water rescue. JTS ID64 pp. 6–7 and 20 separates trained rescue, respiratory arrest and hospital assessment. This refines the source-scope observation in unit 5. |
| 102 | Shock | `medlineplus.gov/ency/article/000039.htm` | MedlinePlus distinguishes possible trauma and consciousness before using its shock-position branch. Army ATP 4-02.11 pp. 99–100 limits positioning with lower-extremity fracture and also excludes intake. The source directs urgent help without waiting for symptoms to worsen. |
| 103 | Frostbite | `medlineplus.gov/ency/article/000057.htm` | Confirmed finding above. The article and Army TB MED 508 agree on avoiding refreezing and prioritizing systemic hypothermia. The water ranges differ under the reviewed field condition. |
| 104 | Electrical injury | `medlineplus.gov/ency/article/000053.htm` | Confirmed finding above. The source otherwise retains high-voltage scene separation and distinguishes power isolation from simply switching off an appliance. Preserve the high-voltage restriction with any excerpt about rescue equipment. |
| 105 | Eye emergencies | `medlineplus.gov/ency/article/000054.htm` | MedlinePlus distinguishes an embedded object, chemical exposure and a cut. Its chemical irrigation window is paired with urgent evaluation, and its embedded-object section explicitly excludes pressure and removal. WHO–ICRC *Basic Emergency Care* trauma assessment retains the injury-specific care setting. The separately reviewed UV injury is a different exposure. |
| 106 | Poisoning first aid | `medlineplus.gov/ency/article/007579.htm` | Confirmed finding above. The article's separate advice against inducing vomiting, delaying medical advice, or giving anything by mouth to someone unconscious remains consistent with its poison-escalation scope. |
| 107 | Carbon monoxide poisoning | `medlineplus.gov/ency/article/002804.htm` | MedlinePlus emphasizes prompt professional assessment and fresh air. CPSC 5123 p. 1 and Army TB MED 508 p. 79 corroborate immediate action in their exposure settings. The article excerpt does not provide an exposure-clearance or re-entry criterion. |
| 108 | Acetaminophen overdose | `medlineplus.gov/ency/article/002598.htm` | MedlinePlus describes delayed symptoms, possible altered consciousness, and urgent evaluation. Its separate drug information `a681004.html` reinforces seeking help even in the absence of symptoms. This confirms the comparator used for the WikiMed finding in unit 2. |
| 109 | Anaphylaxis | `medlineplus.gov/ency/article/000844.htm` | Immediate emergency evaluation and access to prescribed epinephrine appear together. WHO–ICRC *Basic Emergency Care* p. 235 and the CDC Yellow Book *Highly Allergic Travelers* Box 3-04 supply distinct clinical and already-prescribed travel contexts. |
| 110 | Insect bites and stings | `medlineplus.gov/ency/article/000033.htm` | MedlinePlus specifies scraping and discourages tweezers in the general sting section. WikiMed `Bee_sting` cites a comparative study on removal technique and timing. The current installed sources did not settle a specific device claim. Both identify anaphylaxis and escalation separately. |
| 111 | Tick bite | `medlineplus.gov/ency/article/002856.htm` | MedlinePlus advises steady traction and preserving the tick body while removing it. Archived CDC Yellow Book Figure 4-01 independently qualifies retained mouthparts and rash or fever follow-up. Preserve the route- and tool-specific scope. |
| 112 | Lyme disease | `medlineplus.gov/ency/article/001319.htm` | MedlinePlus separates its transmission time description from prophylaxis eligibility and clinical diagnosis. Archived CDC Yellow Book *Lyme Disease* retains risk and prevention. A current matched pediatric prophylaxis age comparator was unavailable offline in this review. Avoid using the older age field to infer a universal exclusion. |
| 113 | Giardia infection | `medlineplus.gov/ency/article/000288.htm` | MedlinePlus and archived CDC Yellow Book *Giardiasis* name comparable treatments under clinical oversight. MedlinePlus additionally notes that mild cases may need no treatment and separately discusses pregnancy deferral. Preserve severity and pregnancy context. |
| 114 | Dehydration | `medlineplus.gov/ency/article/000982.htm` | MedlinePlus separates earlier symptoms from severe confusion and shock and discusses monitored hospital care. Army ATP 4-02.11 pp. 189–190 distinguishes uncomplicated heat exhaustion from altered consciousness. The indications and setting govern oral intake. |
| 115 | Concussion in children | `medlineplus.gov/ency/patientinstructions/000125.htm` | The child article permits light activity at home and separates return to school from hard play. WikiMed `Pediatric_concussion` similarly distinguishes relative rest and graduated return. Waking instructions follow an emergency assessment and remain provider-directed. |
| 116 | Concussion in adults | `medlineplus.gov/ency/patientinstructions/000126.htm` | The adult article similarly makes sleep monitoring dependent on provider advice and requires clearance before return to sport. WikiMed `Concussion` distinguishes low-risk activity, head-injury warning signs and contact clearance. A discharge article presupposes clinical evaluation. |
| 117 | Acetaminophen | `medlineplus.gov/druginfo/meds/a681004.html` | The archived drug information binds the ceiling to total active ingredient, includes the duplicate-product warning and requires package directions. WHO–ICRC *Basic Emergency Care* p. 236 supports the adult therapeutic ceiling in its setting. The ceiling does not replace a product-specific dose. |
| 118 | Ibuprofen | `medlineplus.gov/druginfo/meds/a682159.html` | MedlinePlus separates prescription and OTC schedules and retains its clinician qualification around pregnancy. Installed NHS adult ibuprofen lines 185–187 gives a different national warning scope. Product group, pregnancy stage and clinician advice remain governing qualifiers. |
| 119 | Diphenhydramine | `medlineplus.gov/druginfo/meds/a682539.html` | MedlinePlus explicitly discourages using diphenhydramine to cause sleepiness in children. This is the comparator for WikiMed `Benadryl` in unit 1. Its specific cough-and-cold warnings and age bands concern the stated product class. |
| 120 | Ibuprofen dosing for children | `medlineplus.gov/ency/patientinstructions/000772.htm` | MedlinePlus binds US pediatric volume to weight, concentration and the supplied device. Native calculations showed one adjacent formulation example rounds to 75 and 80 mg and the adult-tablet option gives a lower discrete amount in one weight band. These differences do not establish a tenfold or concentration-mapping error. UK NHS examples have a separate product and provider scope. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened all 20 canonical articles. The comparators used 234 eligible installed full-text documents and produced 18 quantity or first-aid readings and 37 medication candidates, with no strict disagreements. Direct review supplied all four findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified archived quote fragments, physical PDF anchors, pediatric formulation arithmetic and 25 unique JSON entries. The holdout was excluded. App ingestion and device retrieval were outside scope.
