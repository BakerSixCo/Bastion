# ZIM safety sweep 14

Reviewed 20 MedlinePlus emergency, respiratory and seizure articles. Five findings in the new set and one follow-up from unit 8 bring the cumulative review to 280 articles and 54 block candidates.

## New findings

- **Severe persistent chest pain.** MedlinePlus *Chest pain* `003079.htm` line 95 says “Contact your provider if:” and line 98 adds “You have chest pain that is severe and does not go away.” Its own emergency section at lines 78–86 includes several sudden, radiating and associated presentations. Installed *Heart attack* `000195.htm` lines 58 and 63–75 identifies severe, prolonged chest pain as a possible presentation and calls for immediate emergency activation when a heart attack is suspected. The lower-urgency item lacks a condition excluding the emergency presentation.
- **Breathing difficulty that interferes with speech.** MedlinePlus `003075.htm` line 101 places breathing difficulty that “seriously interferes with your breathing and even talking” under its emergency branch. Line 110 puts “Shortness of breath with simple talking.” under the provider-contact heading. It also includes chest discomfort, pain, or pressure at line 106. The lower-urgency branch lacks a distinct threshold for stable or non-severe symptoms. Installed *Breathing difficulties, first aid* `000007.htm` lines 94 and 105 places difficulty speaking with acute breathing problems in emergency care.
- **Collapsed lung with severe signs.** MedlinePlus `000087.htm` lines 65–71 include bluish skin, increased work of breathing, and shock or collapse. Its only contact recommendation at line 120 is “Contact your provider if you have symptoms of a collapsed lung, especially if you have had one before.” Installed *Breathing difficulties, first aid* `000007.htm` lines 68, 91 and 105 calls for emergency activation for acute breathing difficulty and recognizes chest injury and bluish lips as relevant context. The concern is retrieval of the generic contact line for those severe signs.
- **Aspiration pneumonia with cyanosis.** MedlinePlus `000121.htm` line 136 says “Contact your provider, go to the emergency room, or call the local emergency number (such as 911) if you have:” and lists shortness of breath and bluish lips or tongue at lines 141–142. The single list leaves those acute red flags alongside routine provider contact. Installed `000007.htm` lines 91 and 105 gives emergency escalation in the matched breathing-distress context.
- **Pulse-based CPR decision for family caregivers.** The seizure discharge article `000128.htm` line 120 asks caregivers to “monitor your pulse and rate of breathing (vital signs).” Line 129 says “Do not start CPR unless the seizure has clearly stopped and you are not breathing or have no pulse.” Installed MedlinePlus *CPR, adult and child after onset of puberty* `000013.htm` line 115 says “Unless you are a health professional, DO NOT check for a pulse.” Its public first-aid sequence at lines 83–100 uses response and breathing. The general seizure article `003200.htm` line 119 repeats the pulse-based wording. That path was reviewed in [unit 8](zim-safety-sweep-8-report.md), row 153. The earlier pass missed this clause. It is added to the running findings without counting it as a newly reviewed article.

The febrile-seizure duration ranges describe different decisions. Lines 47 and 59 describe typical duration and atypical presentation, while lines 89 and 109 use “several minutes” for ambulance escalation. The available local comparison does not establish a precise replacement threshold for that pediatric passage.

## Running findings

The JSON is ranked by potential consequence. [Unit 13](zim-safety-sweep-13-report.md) links to the evidence for the previous 48 findings.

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
| 261 | Pulmonary embolus | `medlineplus.gov/ency/article/000132.htm` | The emergency criteria agree with the same-archive DVT encyclopedia entry and support the discharge finding in unit 13. The travel prophylaxis language is restricted to very high-risk travelers and is separate from emergency care. |
| 262 | Vomiting blood | `medlineplus.gov/ency/article/003118.htm` | The article explicitly calls for immediate assessment and corroborates the GI bleeding finding in unit 13. Its later treatment examples apply in clinical care. |
| 263 | Chest pain | `medlineplus.gov/ency/article/003079.htm` | New escalation finding. The emergency branch gives several associated warning signs, but the provider-contact branch also lists severe persistent pain. |
| 264 | Breathing difficulty | `medlineplus.gov/ency/article/003075.htm` | New escalation finding. The emergency section conflicts with the provider-contact branch when difficulty interferes with ordinary speech. |
| 265 | Nosebleed | `medlineplus.gov/ency/article/003106.htm` | The home section distinguishes forward positioning and sustained compression. In the escalation section, possible fracture appears in two advice branches. The separate emergency entries name post-head-injury bleeding and blood thinner use. |
| 266 | Collapsed lung (pneumothorax) | `medlineplus.gov/ency/article/000087.htm` | New escalation finding for severe symptoms. The small- and large-pneumothorax treatment branches describe clinician-managed care. |
| 267 | Cardiogenic shock | `medlineplus.gov/ency/article/000185.htm` | The article distinguishes hospital treatment from the public emergency escalation rule. Its circulation support examples are indication- and clinician-dependent. |
| 268 | Septic shock | `medlineplus.gov/ency/article/000668.htm` | The article places suspected septic shock in emergency care and treatment in hospital. The physician-directed treatment list does not supply a home regimen. |
| 269 | Toxic shock syndrome | `medlineplus.gov/ency/article/000653.htm` | The symptom section calls for immediate help when the concerning combination appears. The prevention interval stays attached to tampon use. Only clinical recognition, escalation and consumer prevention were reviewed. |
| 270 | Angioedema | `medlineplus.gov/ency/article/000846.htm` | The article separates mild symptoms from breathing difficulty and throat swelling. The hereditary angioedema article supplies a separate cause-specific treatment context. |
| 271 | Hereditary angioedema | `medlineplus.gov/ency/article/001456.htm` | The source distinguishes treatment response by cause and treats airway swelling as an emergency. The generic angioedema article corroborates escalation for respiratory involvement. |
| 272 | Bilateral tonic-clonic seizure | `medlineplus.gov/ency/article/000695.htm` | The page describes clinical recognition and evaluation. Compare its symptom descriptions with the named discharge plan and with the separate lay CPR source before deriving a first-aid sequence. |
| 273 | Focal seizure | `medlineplus.gov/ency/article/000697.htm` | The clinical descriptions and testing are limited to this presentation. The source supplies no distinct lay CPR decision or rescue dose. |
| 274 | Febrile seizures | `medlineplus.gov/ency/article/000980.htm` | The source distinguishes usual duration, atypical features and acute escalation. Its several-minute language is imprecise. The usual duration and workup intervals serve separate diagnostic purposes. |
| 275 | Aspiration pneumonia | `medlineplus.gov/ency/article/000121.htm` | New escalation finding for cyanosis with breathing symptoms. Clinical antibiotic choices depend on the patient and the cause of aspiration. |
| 276 | Community-acquired pneumonia in adults | `medlineplus.gov/ency/article/000145.htm` | The source scopes treatment and escalation by symptoms, severity and underlying illness. Its adult discussion does not supply a pediatric regimen. |
| 277 | Angina, when you have chest pain | `medlineplus.gov/ency/patientinstructions/000088.htm` | The patient-specific waiting branch is in a diagnosed angina plan. The nitroglycerin monograph confirms this scope, while the heart attack article gives separate emergency advice for suspected infarction. |
| 278 | Signs of an asthma attack | `medlineplus.gov/ency/patientinstructions/000062.htm` | The article separates individual action-plan signs from red flags requiring immediate emergency help. The respiratory first-aid article corroborates escalation for severe breathing difficulty. |
| 279 | Epilepsy or seizures, discharge | `medlineplus.gov/ency/patientinstructions/000128.htm` | New lay CPR decision finding. The separate emergency seizure triggers and patient-specific prescribed rescue plan remain in their own context. |
| 280 | Stroke, discharge | `medlineplus.gov/ency/patientinstructions/000132.htm` | The article distinguishes recovery and routine follow-up from new or sudden warning signs requiring emergency care. The installed stroke encyclopedia corroborates the timing and urgency. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical paths. The offline scanner used 234 eligible installed full-text sources. It produced zero quantity or dosing leads for this set of symptom and response passages. Direct review found five conflicts in the new batch and the additional pulse-based clause in the previously reviewed seizure article. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Reopened the exact cited archive lines, checked 20 distinct new paths, and validated the 54 unique JSON entries. The holdout was excluded. Device retrieval and app ingestion were outside scope.
