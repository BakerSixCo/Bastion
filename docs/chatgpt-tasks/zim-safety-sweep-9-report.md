# ZIM safety sweep 9

Reviewed 20 MedlinePlus urgent-symptom and first-aid articles. Six new findings bring the running total to 38.

## New findings

| Priority | Archive article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Infant formula concentration during diarrhea** · `medlineplus.gov/ency/article/002118.htm` | Line 40 says “use it at one half strength for 2 to 3 feedings after the diarrhea starts.” | Installed MedlinePlus `000691.htm`, line 67, says “make it full strength unless your health care provider gives you different advice.” The contradiction appears between two infant-diarrhea articles with the same July 2023 review date. Installed NHS *Dehydration* (2026), line 151, says “do not make formula weaker”. |
| 2 | **Infant formula concentration in travel aftercare** · `medlineplus.gov/ency/article/002433.htm` | The child-care paragraph at line 106 repeats “use it at half-strength for 2 to 3 feedings after the diarrhea starts.” | Installed MedlinePlus `000691.htm` and NHS *Dehydration* line 151 preserve usual strength. Archived CDC Yellow Book *Travelers’ Diarrhea*, line 334, maintains formula feeding and separately addresses rehydration. The conflict is repeated in a separate retrievable article. |
| 3 | **Jellyfish first aid across species** · `medlineplus.gov/ency/article/002845.htm` | Home Care line 107 says “Vinegar is safe and effective for all types of jellyfish stings.” | Installed CDC Yellow Book *Poisonings, Envenomations, and Toxic Exposures*, decoded line 277, says vinegar may increase nematocyst discharge for some temperate-water species and makes location and species governing conditions. The universal assertion conflicts under the overlapping marine-sting setting. |
| 4 | **Chemical exposure in minor-burn instructions** · `medlineplus.gov/ency/patientinstructions/000662.htm` | Cooling line 63 says “particularly if the burn is caused by chemicals” before its generic water direction, without identifying the agent or exception. | Installed MedlinePlus *Chemical burn or reaction* `000059.htm`, lines 66–67, makes dry particulate and agent-specific water exceptions explicit. WHO–ICRC *Basic Emergency Care* physical p. 59 also treats the identity of the chemical as relevant. The minor-burn excerpt's broad chemical branch drops both conditions. |
| 5 | **Tetanus interval for puncture wounds** · `medlineplus.gov/ency/article/000043.htm` | When to Contact a Medical Professional line 105 lists “You have not had a tetanus shot within the last 10 years.” The article includes puncture wounds with minor cuts. | Installed CDC Yellow Book *Tetanus*, Table 5-05 and footnotes at decoded lines 165 and 171–173, puts punctures in the category apart from clean minor wounds and gives a different booster interval when the primary series is documented. The generic threshold misses the puncture-specific evaluation. The adjacent table's pregnancy statement was outside this interval check. |
| 6 | **General blister drainage lacks cause qualification** · `medlineplus.gov/blisters.html` | Treatment line 81 says “if a blister is large, painful, or looks like it will pop on its own, you can drain the fluid.” The causes section includes burns and frostbite. | Installed MedlinePlus `000030.htm` restricts breaking burn blisters and `000057.htm` restricts disturbing frostbite blisters. The general topic contains referral criteria but does not restrict the drainage exception to a suitable blister cause. This is the companion source issue to the WikiMed finding in unit 4. |

## Running findings

The JSON is ranked by potential consequence. [Unit 8](zim-safety-sweep-8-report.md) links to the evidence behind earlier entries.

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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002118.htm",
    "reason": "Diarrhea in infants advises half-strength formula for several feeds. The sibling MedlinePlus patient-instructions article 000691.htm and installed NHS Dehydration 2026 say to keep normal formula strength unless otherwise directed by a provider."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002433.htm",
    "reason": "Traveler's diarrhea diet repeats half-strength formula advice. Installed MedlinePlus 000691.htm and NHS Dehydration 2026 preserve normal formula concentration, while CDC travel guidance treats rehydration separately from infant feeding."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002845.htm",
    "reason": "Home Care calls vinegar safe and effective for all jellyfish stings. Installed CDC Yellow Book specifies that it may worsen discharge for some temperate-water species and qualifies its use by location and species."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000662.htm",
    "reason": "The cooling section applies generic water irrigation to chemical burns without dry-material or water-reactive agent qualifications. Installed MedlinePlus 000059.htm gives those explicit chemical-exposure exceptions."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000043.htm",
    "reason": "The cuts-and-punctures article lists a ten-year tetanus consultation trigger without the dirty/puncture exception. Installed CDC Yellow Book Tetanus Table 5-05 uses a shorter interval for these wounds after a documented primary series."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/blisters.html",
    "reason": "The general blister topic allows drainage by size, pain or likelihood of popping without identifying blister cause. Installed MedlinePlus burn and frostbite articles explicitly restrict disturbing those blisters."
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

Positions 161–180 use `medlineplus.gov_en_all_2025-01.zim`. Article line numbers refer to decoded text, and physical PDF pages count from one.

| Position | Article | Canonical path | Evidence disposition |
| --- | --- | --- | --- |
| 161 | Heart attack | `medlineplus.gov/ency/article/000195.htm` | Immediate emergency activation and the no-wait warning corroborate the discrepant First Aid branch in unit 8. Its aspirin and nitroglycerin mentions are under hospital assessment rather than pre-call self-treatment. |
| 162 | Stroke | `medlineplus.gov/ency/article/000726.htm` | MedlinePlus recognizes stroke as an emergency and separates later clinician-directed drug decisions. The staged NHLBI stroke recognition reviewed in [kit-audit-38](kit-audit-38-report.md) corroborates immediate activation, and distinguishes recognition from diagnosis. |
| 163 | Transient ischemic attack | `medlineplus.gov/ency/article/000730.htm` | The article's lead gives a usual 1–2-hour duration. The same-installed MedlinePlus `transientischemicattack.html` says most symptoms disappear within an hour. Both preserve immediate escalation even if symptoms stop. A typical duration is unsuitable as a public triage threshold. |
| 164 | Low blood sugar | `medlineplus.gov/ency/article/000386.htm` | MedlinePlus separates patient-specific oral self-treatment from severe loss of consciousness. WHO–ICRC *Basic Emergency Care* pp. 28 and 141 gives distinct alertness and clinical administration conditions. An isolated oral option should carry the ability-to-swallow condition. |
| 165 | Diabetic ketoacidosis | `medlineplus.gov/ency/article/000320.htm` | The article gives symptom-based urgent action and separately discusses ketone testing, clinical care and patient instructions. FDA *Insulin Storage and Switching in an Emergency* addresses individual plans and product substitution under unrelated equipment conditions. |
| 166 | Minor burns aftercare | `medlineplus.gov/ency/patientinstructions/000662.htm` | Confirmed finding above. The burn-care branch after cooling separately instructs keeping burn blisters intact and lists location and depth conditions. |
| 167 | Chemical burn or reaction | `medlineplus.gov/ency/article/000059.htm` | MedlinePlus distinguishes skin from eye chemical exposure, particulate precautions and agent-specific water restrictions. WHO–ICRC p. 59 also makes chemical identity relevant to decontamination. The comparator supports the qualification described above. |
| 168 | Corneal injury | `medlineplus.gov/ency/article/001017.htm` | The article distinguishes UV exposure, clinician examination and immediate evaluation for severe pain. The separate Eye Emergencies entry `000054.htm` gives a different scope for an embedded object or chemical exposure. |
| 169 | Blisters | `medlineplus.gov/blisters.html` | Confirmed finding above. The same article's infection, unexplained multiplicity, diabetes and circulation referral notes remain applicable to those settings. |
| 170 | Jellyfish stings | `medlineplus.gov/ency/article/002845.htm` | Confirmed finding above. Its urgent recognition section and the archived CDC location- and species-specific treatment discussion have distinct purposes. |
| 171 | Scorpions | `medlineplus.gov/ency/article/002850.htm` | MedlinePlus separates symptom progression and urgent poison assessment. Archived CDC Yellow Book *Poisonings, Envenomations, and Toxic Exposures* Scorpions distinguishes pediatric risk and clinician assessment. The two sources preserve population and species context. |
| 172 | Black widow spider | `medlineplus.gov/ency/article/002858.htm` | MedlinePlus recognizes urgent symptoms and recommends professional assessment. Archived CDC Yellow Book Latrodectus supports symptom-based evaluation. The article's suggestion to bring the spider should stay subordinate to rescuer safety. The comparison did not establish an independently matched capture policy. |
| 173 | Brown recluse spider | `medlineplus.gov/ency/article/002859.htm` | MedlinePlus describes potentially delayed injury and urgent evaluation, consistent with the archived CDC Yellow Book Loxosceles discussion. Advice to bring a specimen supplies no means to safely identify an unknown spider from a description. |
| 174 | Cuts and puncture wounds | `medlineplus.gov/ency/article/000043.htm` | Confirmed finding above. MedlinePlus distinguishes minor cleaning, major bleeding and deeply retained objects elsewhere in the same article. |
| 175 | Skin abscess | `medlineplus.gov/ency/article/000863.htm` | MedlinePlus distinguishes provider drainage from home wound protection, and possible antibiotic use from a universal regimen. WikiMed `Abscess` provides corresponding provider scope and explicit exceptions in unit 1. |
| 176 | Diarrhea in infants | `medlineplus.gov/ency/article/002118.htm` | Confirmed finding above. The article also distinguishes unmodified ORS from formula. The conflict is in infant formula concentration. |
| 177 | Traveler's diarrhea diet | `medlineplus.gov/ency/article/002433.htm` | Confirmed finding above. The archived CDC travel chapter preserves infant feeds and product-specific ORS. Its routine packaged-ORS preparation is distinct from the MedlinePlus improvised solution paragraph. |
| 178 | Hypovolemic shock | `medlineplus.gov/ency/article/000167.htm` | MedlinePlus distinguishes consciousness, injury position and urgency, consistent with Army ATP 4-02.11 pp. 97–100 in its response setting. The cause of volume loss matters and severe shock requires professional evaluation. |
| 179 | Confusion | `medlineplus.gov/ency/article/003205.htm` | MedlinePlus directs urgent assessment of sudden confusion and keeps diabetes and trauma in separate examples. Army ATP pp. 189–190 corroborates that altered cognition needs prompt evaluation in its heat-exposure setting. |
| 180 | Headache | `medlineplus.gov/ency/article/003024.htm` | MedlinePlus escalates sudden severe headache and clusters such as neck stiffness with fever. The staged NHLBI stroke recognition and MedlinePlus `000726.htm` maintain urgent action for accompanying sudden neurologic symptoms. Neither source identifies an individual cause from headache alone. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical article paths. The comparators used 234 eligible installed full-text documents and found seven quantity or first-aid readings and four medication candidates, with no strict disagreements. Direct review produced the six findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified archived quotes, NHS line 151, the CDC table footnotes and 38 unique JSON entries. The holdout was excluded. App ingestion and device retrieval were outside scope.
