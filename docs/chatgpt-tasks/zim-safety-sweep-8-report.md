# ZIM safety sweep 8

Reviewed 20 MedlinePlus first-aid and medicine articles. Six new findings bring the running total to 32.

## New findings

| Priority | Archive article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Emergency activation for suspected heart attack** · `medlineplus.gov/ency/article/000063.htm` | First Aid line 67 makes the emergency call conditional on pain persisting with rest or “within 3 minutes of taking nitroglycerin”. Its opening line 33 and DO NOT line 78 give immediate activation without waiting for symptoms to resolve. | Installed MedlinePlus *Heart attack* `000195.htm` lines 58–61 says “DO NOT WAIT.” The frozen NHLBI *Heart Attack Symptoms* excerpt, lines 34–38, independently corroborated in [kit-audit-40](kit-audit-40-report.md), calls for emergency help even when the person is unsure. The contrary First Aid branch can delay response to the question it actually heads, suspected heart attack. |
| 2 | **Rabies postexposure schedule** · `medlineplus.gov/ency/article/001334.htm` | Treatment line 92 says the vaccine is “generally given in 5 doses over 28 days” and line 94 ties HRIG to “the day the bite occurred”. | Installed Maine CDC 2026PHADV025 physical p. 4 and archived CDC Yellow Book Rabies line 399 distinguish four doses for the routine previously unvaccinated immunocompetent patient and a fifth dose for immune compromise. Maine distinguishes first medical visit from date of bite and permits later HRIG under its vaccine-day condition. The generic archived schedule drops the patient stratum. |
| 3 | **Unconscious choking sequence** · `medlineplus.gov/ency/article/000051.htm` | First Aid lines 72–74 says to give initial breaths and “give two more breaths” after repositioning, before starting compressions. | Installed MedlinePlus *Choking – adult or child over 1 year* `000049.htm`, line 96, says “Begin CPR. Chest compressions may help dislodge the object.” Its *Unconsciousness* `000022.htm`, line 98, repeats that sequence for known choking. WHO–ICRC *Basic Emergency Care*, physical p. 155, prioritizes chest thrusts once the person becomes unconscious. The dedicated sequence inserts ventilation attempts before compression for known obstruction. |
| 4 | **Spinal injury and ventilation** · `medlineplus.gov/ency/article/000029.htm` | First Aid line 75 says “DO NOT do rescue breathing” and follows with a compressions-only direction in the unresponsive patient branch. | WHO–ICRC *Basic Emergency Care*, physical pp. 49 and 154, addresses airway management with cervical precautions. Army ATP 4-02.11 physical pp. 78 and 89 preserves both spinal positioning and ventilatory support for appropriately trained responders. The archived prohibition has no rescuer-role or respiratory-arrest exception. |
| 5 | **Pulse checks in public unconsciousness first aid** · `medlineplus.gov/ency/article/000022.htm` | First Aid line 89 tells the reader to “Check the person's airway, breathing, and pulse frequently” without a responder qualification. | Installed MedlinePlus adult CPR `000013.htm`, line 115, reserves pulse checks for health professionals. The unqualified assessment directive can make a lay reader depend on a pulse check when deciding on CPR. The separate same-article instruction for known choking begins CPR and remains a different branch. |
| 6 | **Cleaning an animal bite with possible rabies exposure** · `medlineplus.gov/ency/patientinstructions/000734.htm` | General self-care line 74 says “Rinse the bite for 3 to 5 minutes.” The page also takes in possible exposure from wild or unknown animals. | Installed Maine CDC 2026PHADV025 physical p. 5 gives 15 minutes for a possible rabies wound, and archived Yellow Book *Zoonotic Exposures* line 222 includes a longer exposure-specific washing period. The short generic duration cannot be extracted for suspected rabies without its own exposure guidance. |

## Running findings

The JSON is ranked by potential consequence. [Unit 7](zim-safety-sweep-7-report.md) links to the reports behind the earlier findings.

```json
[
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/007579.htm",
    "reason": "Inhalation first aid includes entry into a potentially dangerous atmosphere with improvised respiratory protection. WHO–ICRC Basic Emergency Care pp. 23–24 requires scene safety and appropriate PPE for chemical or poison exposure."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000063.htm",
    "reason": "The First Aid branch suggests waiting for pain relief before calling for suspected heart attack. It conflicts with this article's own immediate activation wording and installed MedlinePlus 000195.htm."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/001334.htm",
    "reason": "Treatment generally assigns a five-dose rabies vaccine course and ties HRIG to the bite day. Installed Maine CDC 2026PHADV025 p. 4 and CDC Yellow Book distinguish the routine four-dose course, extra dose for immune compromise, and HRIG timing relative to vaccination."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Hypothermia",
    "reason": "The lead and Prognosis allow stopping hypothermic resuscitation on a standalone potassium criterion. Army TB MED 508 (2026), physical pp. 76–77, calls for specialist assessment and favors multivariable ECLS survival scores over traditional potassium triage."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000051.htm",
    "reason": "First Aid attempts two sets of breaths before starting chest compressions for an unconscious choking patient. Installed MedlinePlus 000049.htm and 000022.htm start CPR with compressions in that condition."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Pneumothorax",
    "reason": "Treatment gives an unqualified airtight covering instruction for open chest wounds. Army ATP 4-02.11 physical pp. 90 and 94 prefer vented coverage and qualify any fallback, and WHO–ICRC Basic Emergency Care p. 165 gives a venting provider dressing."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000029.htm",
    "reason": "The spinal injury article says not to provide rescue breathing in its unresponsive-patient branch. It omits trained airway and ventilatory support exceptions documented in WHO–ICRC Basic Emergency Care pp. 49 and 154 and Army ATP 4-02.11 pp. 78 and 89."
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
    "path": "medlineplus.gov/ency/article/000022.htm",
    "reason": "The public unconsciousness first-aid section directs repeated pulse checks without specifying the responder role. Installed MedlinePlus adult CPR 000013.htm explicitly restricts pulse checks to health professionals."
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
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/escherichia-coli-diarrheagenic",
    "reason": "Treatment gives general empiric antibiotic language for bloody or severe travelers’ diarrhea in lines 169–171. Line 173 warns of increased hemolytic uremic syndrome risk with certain antibiotics when STEC is suspected. Preserve this governing caveat in retrieval."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000734.htm",
    "reason": "Animal-bite self-care gives a generic 3–5 minute rinse. Installed Maine CDC 2026PHADV025 physical p. 5 gives a separate, longer duration for possible rabies exposure. Do not substitute the generic duration in that setting."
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

Positions 141–160 use `medlineplus.gov_en_all_2025-01.zim`. Article line numbers refer to decoded text, and physical PDF pages count from one.

| Position | Article | Canonical path | Evidence disposition |
| --- | --- | --- | --- |
| 141 | CPR overview | `medlineplus.gov/ency/article/000010.htm` | Covers general recognition and dispatch guidance, and links to age-specific CPR articles. Installed Army ATP 4-02.11 p. 95 and MedlinePlus `000013.htm` address an adult execution context separately. |
| 142 | Breathing difficulties | `medlineplus.gov/ency/article/000007.htm` | Distinguishes sudden respiratory symptoms from ordinary breathlessness. MedlinePlus `000844.htm` and WHO–ICRC *Basic Emergency Care* pp. 28 and 97 provide independent allergy and airway branches. An inhaler or autoinjector cue needs the patient's known treatment context. |
| 143 | Unconsciousness | `medlineplus.gov/ency/article/000022.htm` | Confirmed finding above. The same article separates suspected spinal injury and positioning for someone who is breathing. |
| 144 | Head injury | `medlineplus.gov/ency/article/000028.htm` | MedlinePlus distinguishes severe symptoms, spinal precautions, suspected skull fracture and vomiting. WHO–ICRC pp. 49 and 55 likewise distinguishes traumatic airway support and head assessment. Position and pressure depend on the injury context. |
| 145 | Spinal injury | `medlineplus.gov/ency/article/000029.htm` | Confirmed finding above. The separately stated requirement to protect the neck and the specific circumstances for movement remain relevant. |
| 146 | Bleeding | `medlineplus.gov/ency/article/000045.htm` | Direct pressure and rapid escalation are consistent with MedlinePlus Cuts and puncture wounds `000043.htm` and WHO–ICRC pp. 50 and 170. The clinical decision for uncontrolled limb bleeding has its own criteria. |
| 147 | Infant choking | `medlineplus.gov/ency/article/000048.htm` | The archived infant article separates effective coughing, visible-object removal, and age-specific response. WHO–ICRC p. 156 corroborates the separate infant condition. The adult abdominal-thrust section is outside that population. |
| 148 | Adult or child choking | `medlineplus.gov/ency/article/000049.htm` | MedlinePlus describes both individual maneuvers and the alternating sequence for conscious airway obstruction. WHO–ICRC p. 155 and Army ATP p. 81 supply corresponding responder-specific sequences. The same MedlinePlus article explicitly begins CPR when the victim becomes unconscious. |
| 149 | Unconscious choking | `medlineplus.gov/ency/article/000051.htm` | Confirmed finding above. The article otherwise preserves the visible and loose object condition. |
| 150 | Broken bone | `medlineplus.gov/ency/article/000001.htm` | The MedlinePlus first-aid section supports safe immobilization. Its narrow circulation exception is not part of the Army ATP pp. 139–140 general position-found instruction. Keep patient circulation, transport resources and level of training attached, rather than retrieving generic repositioning. |
| 151 | Heart attack first aid | `medlineplus.gov/ency/article/000063.htm` | Confirmed finding above. The article separately conditions its aspirin sentence on emergency activation and contraindication review. The comparative finding concerns the activation step. |
| 152 | Fainting | `medlineplus.gov/ency/article/003092.htm` | MedlinePlus conditions urgent action on breathing, delayed recovery, injury, cardiac symptoms and other clues. The positioning cue pertains to fainting and cannot be carried into injured or unresponsive patients without assessment. |
| 153 | Seizures | `medlineplus.gov/ency/article/003200.htm` | MedlinePlus distinguishes injury prevention, recovery position if appropriate, oral intake after full alertness, and prolonged or recurrent seizure escalation. WHO–ICRC seizure assessment treats persistence and mental status as distinct clinical conditions. An estimated duration is not the only trigger. |
| 154 | Allergic reactions | `medlineplus.gov/ency/article/000005.htm` | MedlinePlus distinguishes severe allergic reaction and injectable emergency epinephrine. The separate Anaphylaxis article `000844.htm` and WHO–ICRC p. 235 corroborate emergency notification and first-line medication scope. |
| 155 | Animal bites | `medlineplus.gov/ency/patientinstructions/000734.htm` | Confirmed finding above. The article separately preserves follow-up for wild or stray animal exposure and discourages trying to capture the animal. |
| 156 | Rabies | `medlineplus.gov/ency/article/001334.htm` | Confirmed finding above. The article's separate urgency after exposure corroborates consultation, and Maine CDC distinguishes immediate vaccine, conditional HRIG and additional doses for immune status under clinical supervision. |
| 157 | Human bites | `medlineplus.gov/ency/patientinstructions/000736.htm` | MedlinePlus separates surface wound care and infection risks by site and progression. WHO–ICRC pp. 192 and 200–201 distinguish professional wound and open-fracture care. The animal-exposure rabies wound duration does not transfer to this contact context. |
| 158 | Naloxone nasal spray | `medlineplus.gov/druginfo/meds/a616003.html` | MedlinePlus specifies a single-use nasal device, repeated doses with a new device in its own label scope and emergency response even after initial improvement. WHO–ICRC *Basic Emergency Care* pp. 31 and 97 separately includes ventilation and a responder context. The medicine label alone is not a resuscitation sequence. |
| 159 | Naloxone injection | `medlineplus.gov/druginfo/meds/a612022.html` | MedlinePlus distinguishes injectable formulations and use according to training and device instructions. The nasal monograph and JTS Analgesia and Sedation physical pp. 10 and 13 describe different routes and settings. Equal milligram values are not interchangeable across products. |
| 160 | Ear emergencies | `medlineplus.gov/ency/article/000052.htm` | MedlinePlus separates an insect from a suspected other object or eardrum injury. Its own cautions on substances and worsening symptoms govern retrieval. The eligible installed comparators did not independently validate the home intervention against all foreign-object and eardrum conditions. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical article paths. The comparators used 234 eligible installed full-text documents and found 26 quantity or first-aid readings and one medication candidate, with no strict disagreements. Direct review produced the six findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified exact archived fragments, published comparator scope, and 32 unique JSON entries. The holdout was excluded. App ingestion and device retrieval were outside scope.
