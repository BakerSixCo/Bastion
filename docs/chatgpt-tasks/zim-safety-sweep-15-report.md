# ZIM safety sweep 15

Reviewed 20 MedlinePlus pediatric articles. Seven new findings bring the cumulative review to 300 articles and 61 block candidates.

## New findings

- **Asthma discharge.** MedlinePlus `000001.htm` line 107 says “Contact your child's provider if your child is having any of the following:” and lines 109–117 include hard breathing, retractions, blue or gray color, and limpness. Same-archive *Asthma in children* `000990.htm` lines 168–177 and *Signs of an asthma attack* `000062.htm` lines 49–56 distinguish emergency escalation for severe breathing difficulty or cyanosis.
- **Bronchiolitis discharge.** MedlinePlus `000007.htm` in the patient-instructions namespace says “Contact your provider right away if your child has any of the following:” at line 85. It includes hard breathing, retractions, blue or gray color and limpness at lines 87–97. Same-archive *Bronchiolitis* `000975.htm` line 68 and *Respiratory syncytial virus* `001564.htm` lines 68–77 classify the matching cyanosis or infant respiratory distress as emergencies.
- **Pneumonia discharge.** MedlinePlus `000011.htm` in the patient-instructions namespace says “Contact your child's provider or call 911 or the local emergency number if your child has any of the following:” at line 102. The undifferentiated list includes cyanosis, retractions, difficult breathing and limpness at lines 104–113. *RSV* `001564.htm` lines 68–77 and *Breathing difficulties, first aid* in encyclopedia `000007.htm` lines 91 and 105 give emergency criteria for the severe signs.
- **Bronchiolitis encyclopedia article.** Line 68 says “Bluish skin due to lack of oxygen (cyanosis) - emergency treatment is needed”. Line 112 instead starts “Contact your provider right away or go to the emergency room if your child:” and includes bluish color and difficult breathing at lines 115 and 118. *RSV* `001564.htm` line 77 also categorizes infant respiratory distress as an emergency. The separate contact line can obscure the earlier emergency condition when retrieved alone.
- **Community-acquired pediatric pneumonia.** MedlinePlus `007690.htm` line 151 says “Contact your provider if your child has the following symptoms:” and line 154 includes “Difficulty breathing (wheezing, grunting, rapid breathing)”. Line 158 adds worsening breathing symptoms. The concern is the lack of distinct escalation for severe or labored breathing, which encyclopedia `000007.htm` line 105 and `001564.htm` lines 68–77 explicitly address.
- **Newborn fever boundary.** MedlinePlus infant fever instructions `000319.htm` use “higher than 100.4°F (38°C) (taken rectally)” at line 35 and “100.4°F (38°C) or higher” at line 91. The same-archive *Fever* article `003090.htm` line 126 includes the exact rectal threshold. The opening line leaves out equality for newborns.
- **Acute ear infection and infant ibuprofen.** MedlinePlus `000638.htm` line 109 says “Take over-the-counter medicines such as ibuprofen or acetaminophen for pain or fever.” Line 111 refers children younger than six months with fever or symptoms to a provider, without tying that age to the drug clause. Installed *Ibuprofen dosing for children* `000772.htm` line 103 says “Do not give ibuprofen to children under 6 months of age, unless directed by your provider.” The finding concerns retrieval of the generic ibuprofen instruction for an infant.

The older half-strength formula wording remains documented in [unit 9](zim-safety-sweep-9-report.md). The independently reviewed infant diarrhea instructions at `000691.htm` line 67 specify full strength unless a clinician directs otherwise. The separate pediatric diarrhea food list at `000693.htm` line 37 explicitly limits itself to children over one year old.

## Running findings

The JSON is ranked by potential consequence. [Unit 14](zim-safety-sweep-14-report.md) links to the evidence for the previous 54 findings.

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
    "path": "medlineplus.gov/ency/patientinstructions/000027.htm",
    "reason": "DVT discharge lines 81 and 86–88 direct people with difficult breathing, chest pain, or coughing blood to contact their provider. Same-archive DVT 000156.htm lines 151–155 and Pulmonary embolus 000132.htm line 140 specify emergency assessment for the matched symptoms."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/003079.htm",
    "reason": "Chest pain line 98 directs severe persistent chest pain to routine provider contact, despite the adjacent emergency branch. Installed Heart attack 000195.htm lines 58–75 gives immediate emergency activation for suspected heart attack and includes severe prolonged chest pain."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000001.htm",
    "reason": "Asthma child discharge line 107 routes hard breathing, retractions, blue or gray color, and a limp or floppy body to provider contact. Same-archive Asthma in children 000990.htm lines 168–177 and Signs of an asthma attack 000062.htm lines 49–56 give emergency escalation for severe breathing difficulty or cyanosis."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000007.htm",
    "reason": "Bronchiolitis discharge line 85 uses provider contact for severe respiratory signs including retractions, blue or gray color, and limp or floppy body at lines 87–97. Same-archive Bronchiolitis 000975.htm line 68 and RSV 001564.htm lines 68–77 classify the severe infant respiratory signs as emergencies."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000011.htm",
    "reason": "Pediatric pneumonia discharge lines 102–113 leave provider contact and emergency activation as undifferentiated alternatives for hard breathing, retractions, blue or gray color, or a limp or floppy body. Same-archive RSV 001564.htm lines 68–77 and Breathing difficulties 000007.htm lines 91 and 105 explicitly escalate the matching severe signs."
  },
  {
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/warfarin/",
    "reason": "The archived warfarin article lists suspected intracranial bleeding and anaphylaxis at lines 77 and 82, then routes symptoms and other serious side effects to NHS 111 at lines 86–92. Installed NHS rivaroxaban and edoxaban articles distinguish those same emergencies with immediate 999 activation."
  },
  {
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/apixaban/",
    "reason": "The archived apixaban article lists suspected intracranial bleeding and anaphylaxis at lines 97 and 102, then routes symptoms and other serious side effects to NHS 111 at lines 105–111. Installed NHS rivaroxaban and edoxaban articles distinguish those same emergencies with immediate 999 activation."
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
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/yellowbook/2024/family/pregnant-travelers",
    "reason": "Pregnant Travelers Rabies line 176 includes immune globulin after any moderate or high-risk exposure without distinguishing prior vaccination. CDC Rabies line 394 and installed Maine CDC 2026PHADV025 pp. 3–4 specify that it is excluded in previously vaccinated patients."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000051.htm",
    "reason": "First Aid attempts two sets of breaths before starting chest compressions for an unconscious choking patient. Installed MedlinePlus 000049.htm and 000022.htm start CPR with compressions in that condition."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000975.htm",
    "reason": "The bronchiolitis symptoms section line 68 says cyanosis requires emergency treatment. The contact section at lines 112–119 offers provider contact as an alternative for bluish skin or lips and difficulty breathing. Same-archive RSV 001564.htm line 77 treats breathing problems in infants as emergencies."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/007690.htm",
    "reason": "The pediatric pneumonia contact section at lines 151–158 routes grunting or worsening breathing to provider contact without distinguishing severe distress. Same-archive Breathing difficulties first aid 000007.htm line 105 and RSV 001564.htm lines 68–77 give emergency scope for acute or labored breathing in the matching severe or infant setting."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/003075.htm",
    "reason": "Breathing difficulty lines 104–110 route chest discomfort and breathlessness with simple talking to provider contact. Line 101 itself includes breathing difficulty that seriously interferes with talking under the emergency branch. Installed first-aid article 000007.htm line 105 supports immediate activation for acute respiratory distress."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000087.htm",
    "reason": "The acute-complaint section at line 120 tells readers with collapsed-lung symptoms to contact their provider without distinguishing the respiratory distress, cyanosis, or collapse listed at lines 65–71. Installed 000007.htm lines 91 and 105 gives emergency escalation for breathing difficulty with these warning signs."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000121.htm",
    "reason": "Aspiration pneumonia lines 136–143 put provider contact into the same undifferentiated list as emergency care for bluish lips or tongue and shortness of breath. Installed breathing-difficulty first aid 000007.htm lines 91 and 105 distinguishes these acute warning signs with immediate activation."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000319.htm",
    "reason": "The opening newborn fever statement at line 35 uses strictly higher than 100.4 F (38 C), while its own line 91 and same-archive Fever 003090.htm line 126 explicitly include equality at that rectal temperature."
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
    "path": "medlineplus.gov/ency/article/003133.htm",
    "reason": "The home escalation section at lines 85–91 routes vomiting blood or coffee-ground material to a provider without an immediate qualifier. Its later treatment section recognizes emergency GI bleeding. Installed Vomiting blood 003118.htm lines 64–68 requires immediate examination."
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
    "path": "wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/tetanus",
    "reason": "Tetanus Table 5-05 footnote 2 categorically excludes Tdap in pregnancy, contradicting its own Vaccines text, the companion CDC Pregnant Travelers chapter and the installed MedlinePlus Tdap vaccine information."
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
    "path": "medlineplus.gov/ency/patientinstructions/000128.htm",
    "reason": "The discharge instructions ask family caregivers to monitor a pulse at line 120 and include no pulse as a CPR decision branch at line 129. Installed MedlinePlus CPR 000013.htm line 115 explicitly excludes a lay pulse check; the public first-aid sequence uses responsiveness and breathing."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/003200.htm",
    "reason": "Follow-up to unit 8 row 153. General seizure first aid line 119 includes no pulse as a lay CPR decision branch. Installed MedlinePlus CPR 000013.htm line 115 explicitly excludes a lay pulse check. This duplicates the seizure discharge wording at 000128.htm line 129."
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
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/rivaroxaban/",
    "reason": "The general missed-dose section at lines 42–48 prohibits two doses for all rivaroxaban uses. Installed MedlinePlus a611049.html lines 115–118 distinguishes twice-daily DVT/PE treatment from the separate twice-daily CAD/PAD regimen. The treatment exception is regimen-specific."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Dislocated_shoulder",
    "reason": "The Reduction section presents self-reduction directions without a clinician-training condition. Installed MedlinePlus 000014.htm explicitly advises against repositioning a suspected dislocation in first aid."
  },
  {
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/insulin/biphasic-insulin/how-and-when-to-take-biphasic-insulin/",
    "reason": "Dosage line 13 says every biphasic regimen should always be taken about 30 minutes before carbohydrate. The installed NHS companion FAQ line 47 explicitly allows a shorter gap for faster aspart and lispro mixes. MedlinePlus a605013.html and a697021.html corroborate preparation-specific timing in their US product context."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000638.htm",
    "reason": "The acute ear infection home-treatment list offers OTC ibuprofen at line 109 without the infant age or provider-direction boundary. At line 111 it includes younger-than-six-month patients in the next assessment branch. Same-archive 000772.htm line 103 gives the infant ibuprofen limitation."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/druginfo/meds/a600027.html",
    "reason": "The insulin glargine storage section assigns one 28-day in-use pen limit across the products it describes. Installed NHS Storing and travelling with long-acting insulin explicitly makes opened-pen room-temperature life brand-dependent. Preserve the actual product-label limit."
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
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/rabies-immunization",
    "reason": "The Rabies Immunization perspective presents third-dose or titer follow-up after preexposure vaccination without the sustained-risk condition retained in the companion archived CDC Rabies chapter, Table 5-18 and line 340."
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

## Articles reviewed

All rows use the installed `medlineplus.gov_en_all_2025-01.zim` archive.

| # | Article | ZIM path | Review |
| ---: | --- | --- | --- |
| 281 | Ear infection, acute | `medlineplus.gov/ency/article/000638.htm` | New ibuprofen age-scope finding. The home watchful-wait branch also separates younger infants and children with more severe symptoms. |
| 282 | Croup | `medlineplus.gov/ency/article/000959.htm` | The emergency branch explicitly lists blue color, drooling, swallowing trouble, stridor and chest retractions. The steam example is tentative. The installed WikiMed comparator likewise describes uncertain mist effectiveness, without defining the benefit of a steamy room. |
| 283 | Bronchiolitis | `medlineplus.gov/ency/article/000975.htm` | New escalation finding. The urgent contact branch offers different routes for cyanosis despite the separate explicit emergency label. |
| 284 | Asthma in children | `medlineplus.gov/ency/article/000990.htm` | The article distinguishes action-plan review from immediate help for respiratory distress. Supports the same-archive pediatric asthma discharge finding. |
| 285 | Respiratory syncytial virus (RSV) | `medlineplus.gov/ency/article/001564.htm` | The clinical presentation section makes infant breathing difficulty an emergency. Its home medication advice asks the caregiver to consult a provider. Only clinical recognition, supportive care and escalation were reviewed. |
| 286 | Infant formulas | `medlineplus.gov/ency/article/002447.htm` | The page distinguishes formula type, age and feeding patterns. The separate preparation article supplies handling and concentration instructions. |
| 287 | Fever | `medlineplus.gov/ency/article/003090.htm` | The child branch includes the rectal fever threshold at equality. The later emergency section separately lists severe symptoms. Its ibuprofen cutoff words differ at the six-month boundary from the pediatric monograph. |
| 288 | Diarrhea | `medlineplus.gov/ency/article/003126.htm` | The page distinguishes dehydration and the very young infant call branch. It avoids unsupervised OTC antidiarrheals. Its infant and adult follow-up windows are retained with their age conditions. |
| 289 | Pneumonia in children, community acquired | `medlineplus.gov/ency/article/007690.htm` | New escalation finding. The general contact branch lacks a severe respiratory distress exception. The treatment section describes setting and monitoring separately. |
| 290 | Asthma, child discharge | `medlineplus.gov/ency/patientinstructions/000001.htm` | New escalation finding. The provider-contact heading groups urgent breathing signs and cyanosis. The same-archive asthma and asthma-attack articles distinguish emergency criteria. |
| 291 | Bronchiolitis, discharge | `medlineplus.gov/ency/patientinstructions/000007.htm` | New escalation finding. The provider-contact heading includes severe respiratory signs without separate emergency activation. |
| 292 | Pneumonia in children, discharge | `medlineplus.gov/ency/patientinstructions/000011.htm` | New escalation finding. The same heading offers provider contact or emergency activation for symptoms of different severity. |
| 293 | Asthma in children, questions for a doctor | `medlineplus.gov/ency/patientinstructions/000209.htm` | Question list for action-plan and medication discussion. It provides no universal rescue timing or dose. |
| 294 | Diarrhea, questions for a doctor about a child | `medlineplus.gov/ency/patientinstructions/000219.htm` | Question list for individualized fluid, diet, drug and escalation advice. It provides no fixed pediatric fluid regimen. |
| 295 | Febrile seizures, questions for a doctor | `medlineplus.gov/ency/patientinstructions/000223.htm` | The article supplies questions for the child's plan. Its usual-duration description is distinct from the emergency criteria in the related encyclopedia article. |
| 296 | When your baby or infant has a fever | `medlineplus.gov/ency/patientinstructions/000319.htm` | New fever-boundary finding. The later escalation and medication sections give age, measurement and drug conditions. |
| 297 | Diarrhea in infants, patient instruction | `medlineplus.gov/ency/patientinstructions/000691.htm` | The full-strength formula instruction and its clinician exception corroborate the comparator used in unit 9. Electrolyte substitution remains provider-directed. |
| 298 | When your child has diarrhea | `medlineplus.gov/ency/patientinstructions/000693.htm` | The article explicitly limits its scope to children over one year old. The food and drink examples, including honey, keep that age condition. |
| 299 | Acetaminophen dosing for children | `medlineplus.gov/ency/patientinstructions/000783.htm` | Weight, product strength, route, interval and daily maxima are separate. Its oral and suppository headings have distinct context and a provider check for younger children. |
| 300 | Infant formula preparation and feeding | `medlineplus.gov/ency/patientinstructions/000806.htm` | The article preserves labeled concentration and separates prepared refrigerated formula from feed leftovers. The full-strength diarrhea article corroborates its preparation scope. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical paths. The offline scanner used 234 eligible installed full-text sources. It produced one quantity or first-aid reading and 31 medication leads, with zero strict matched disagreements. Direct review supplied the seven findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Reopened the exact cited archive lines, checked 20 distinct new article paths, and validated the 61 unique JSON entries. The holdout was excluded. Device retrieval and app ingestion were outside scope.
