# ZIM safety sweep 5

Reviewed 20 articles. The unit finishes the selected public and kit-3 WikiMed topics and starts the MedlinePlus first-aid articles. Three new findings bring the running total to 21.

## New findings

| Priority | Archive and article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Crush-injury tourniquet indication** · WikiMed `Crush_syndrome` | Field management line 41 says “Tourniquet measures should be taken if the person has been trapped for more than two hours.” | Installed JTS ID58 (2016), physical p. 5, says “Consider tourniquet placement for crush injury before extrication” and adds both prolonged entrapment and inability to initiate the crush protocol immediately. Its before-and-after steps apply to a clinical response. WikiMed turns that conditional option into a time-only direction. |
| 2 | **Infant compression sentence in child CPR** · MedlinePlus `medlineplus.gov/ency/article/000012.htm` | The young-child article covers “age 1 year to onset of puberty”. Its compression step line 96 says “encircle the infant's chest with both hands”. | The same sentence occurs word for word at line 92 of the installed infant article `000011.htm`. The young-child article itself puts one- or two-hand placement in the preceding child step. The mismatched paragraph should be withheld in child-age retrieval. The separate 15:2 child provision retains its two-rescuer condition. |
| 3 | **Generic cooking-temperature range** · WikiMed `Salmonellosis` | Prevention line 102 gives one temperature range for “Food must be cooked” without identifying the product or the rest period. | Installed USDA FSIS capture lines 22–43 separates whole cuts with a rest period, ground meat and poultry and requires a thermometer. The lower endpoint in WikiMed is insufficient for poultry. The range also omits the whole-cut rest condition. |

## Running findings

The JSON ranks confirmed findings by potential consequence across [unit 1](zim-safety-sweep-1-report.md), [unit 2](zim-safety-sweep-2-report.md), [unit 3](zim-safety-sweep-3-report.md), [unit 4](zim-safety-sweep-4-report.md), and this unit.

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

Positions 81–87 extend public `questions-v2.json` coverage with eligible safety articles. Positions 88–92 match the public kit-3 food and herbs topics. WikiMed paths use `wikipedia_en_medicine_nopic_2026-10.zim`. Positions 93–100 start `medlineplus.gov_en_all_2025-01.zim` with first-aid sources cited as comparators in earlier units. Article line numbers refer to decoded text. PDF pages count from one.

| Position | Selection | Canonical article | Evidence disposition |
| --- | --- | --- | --- |
| 81 | w10 | `Drinking_water_quality_standards` | WikiMed summarizes jurisdictional water quality tables and distinguishes standards from screening values. EPA household-well guidance pp. 10–14 separately addresses samples and contaminant-specific interpretation. A table alone cannot clear a household supply. |
| 82 | f07 | `Smoke_inhalation` | WikiMed separates inhalation injury, carbon monoxide poisoning and professional oxygen treatment. Installed MedlinePlus `002804.htm` and Army TB MED 508 p. 79 corroborate exposure suspicion and escalation. The wildfire-to-cigarette analogy had no matched installed basis for personal exposure. |
| 83 | p01–p08 | `Pascalization` | Reviewed only the food-safety processing distinction. WikiMed describes an industrial process. Installed USDA *Complete Guide to Home Canning* specifies a separate validated home process by food, container and altitude. A shared word such as pressure cannot establish equivalence. |
| 84 | x03 | `Drowning` | WikiMed rescue lines 222–228 prioritizes requesting help and recognizes silent drowning. JTS ID64 physical pp. 6–8 and 20 and MedlinePlus `000046.htm` retain scene safety, responder skill and respiratory assessment. WikiMed later rejects the misleading delayed-drowning label. A recovery anecdote supplies no stopping threshold. |
| 85 | y04 | `Chemical_toilet` | WikiMed distinguishes waste holding from disposal and describes professional or designated disposal. Army ATP 4-25.12 physical pp. 85–88 distinguishes field sanitation systems and unsuitable digging conditions. The product descriptions do not establish a generic disinfectant mixture. |
| 86 | y06 | `WASH` | WikiMed describes service-level clean water, sanitation, and safe waste management. Installed WHO *WASH and IPC for Infectious Diarrhoea* p. 1 addresses institutional water and sanitation, and CDC *Use Safe Water* p. 1 separately addresses household emergency use. |
| 87 | y07 | `Crush_syndrome` | Confirmed finding above. The separate 15-minute statement attributes a rule to UK lay first aid. No matched current UK first-aid source was available offline. JTS's trained extrication protocol answers a different question. |
| 88 | kit-3 ft | `Salmonellosis` | Confirmed finding above. The treatment paragraph's distinction between supportive care and selected antibiotics is compatible with archived CDC Yellow Book *Salmonellosis, Nontyphoidal*, Indications for Antibiotic Therapy. |
| 89 | kit-3 ft | `Campylobacteriosis` | WikiMed distinguishes raw milk and poultry exposure, supportive treatment and selected antibiotic use. Archived CDC Yellow Book *Campylobacteriosis*, Transmission and Treatment, corroborates those distinctions and separately records resistance. |
| 90 | kit-3 ft | `Trichinosis` | WikiMed notes freeze-resistant parasites in wild game and separates commercial pork from wild meat. Installed FSIS product temperatures and the separate jerky procedure illustrate why cut, species, processing method, time and rest belong to their own settings. No checked source authorizes substituting a home freezing process across game species. |
| 91 | kit-3 ft/fo | `Listeriosis` | WikiMed distinguishes pregnancy and immunocompromise and lists food-specific risks. Installed MedlinePlus `listeriainfections.html` independently gives high-risk populations and refrigerator growth. The US general leftovers thermometer endpoint remains distinct from prevention wording for particular ready-to-eat products. |
| 92 | kit-3 hc | `Chinese_herbology` | WikiMed identifies product toxicity and evidence limitations. Installed NCCIH compilation lines 23 and 47 adds specific contamination, substitution and adverse-effect scope. The historical categories in WikiMed provide no product-quality or dosing verification. |
| 93 | MedlinePlus | `medlineplus.gov/ency/article/000031.htm` | MedlinePlus First Aid gives prompt care, warns against snake handling, and distinguishes species and regional position cues. JTS ID81 p. 16 prefers nonconstricting motion restriction and distinguishes antivenom and edema situations. The clinical protocol and the public article need their own scope. |
| 94 | MedlinePlus | `medlineplus.gov/ency/article/000030.htm` | MedlinePlus separates minor- and major-burn first aid, and preserves burn-blister restrictions. WHO–ICRC *Basic Emergency Care* pp. 196–201 similarly distinguishes burn severity, cooling injury, and heat-loss prevention. The marked duration applies to its minor-burn branch. |
| 95 | MedlinePlus | `medlineplus.gov/ency/article/000038.htm` | MedlinePlus conditions oral fluids on alertness and ability to swallow. Army TB MED 508 pp. 75–76 discusses prolonged vital-sign assessment and separates cardiac arrest from slow circulation. The MedlinePlus low breathing-rate cue concerns ventilatory support and is not a CPR trigger on its own. |
| 96 | MedlinePlus | `medlineplus.gov/ency/article/000056.htm` | MedlinePlus ties oral intake to alertness and severe findings to escalation. Army TB MED 507 pp. 46–51 and Army ATP 4-02.11 pp. 189–190 emphasize mental status and address separate heat presentations. The archive's named drink example supplies no universal fluid regimen. |
| 97 | MedlinePlus | `medlineplus.gov/ency/article/000014.htm` | MedlinePlus First Aid and DO NOT retain immobilization in the position found and urgent evaluation. Army ATP 4-02.11 p. 140 corroborates that precaution for suspected fracture. WikiMed's shoulder self-reduction conflict remains in unit 2. |
| 98 | MedlinePlus | `medlineplus.gov/ency/article/000012.htm` | Confirmed finding above. The later two-rescuer child ratio agrees with WikiMed's child-specific ratio in unit 2. The finding concerns the age-mismatched compression technique. |
| 99 | MedlinePlus | `medlineplus.gov/ency/article/000011.htm` | The infant-specific technique is anchored to this article's title and body. Its one- and two-rescuer ratios separate rescuer count. WHO *Managing Complications in Pregnancy and Childbirth* p. 316 supplies a distinct newborn-at-birth protocol. |
| 100 | MedlinePlus | `medlineplus.gov/ency/article/000013.htm` | MedlinePlus adult and post-puberty CPR separates a health professional's pulse check from public first aid. Army ATP 4-02.11 p. 95 corroborates the 30:2 option for its adult/basic condition. Professional airway contexts remain separate. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim read 20 canonical articles and the comparator used 234 eligible installed full-text documents. It generated 15 quantity or first-aid readings, four eligible for strict comparison, and 36 medication candidates. No strict disagreement was returned. The three findings came from direct review. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the source anchors, 21 unique JSON entries and the exact duplicated infant sentence against both article paths. The food processing review was scoped to consumer and prevention evidence. The holdout was excluded. App ingestion and device retrieval were outside scope.
