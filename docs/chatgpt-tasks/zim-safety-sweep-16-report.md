# ZIM safety sweep 16

Reviewed 20 inhaler, corticosteroid and adrenal insufficiency articles. Five new findings bring the cumulative review to 320 articles and 66 block candidates.

## New findings

- **Emergency assessment after adrenal rescue.** Installed MedlinePlus *Addison disease* `000378.htm` line 154 says “If you have symptoms of adrenal crisis, give yourself an emergency injection of your prescribed medicine. If it is not available, go to the nearest emergency room or call 911 or the local emergency number.” Installed *Acute adrenal crisis* `000357.htm` line 102 says “You will need to go to the hospital for treatment and monitoring.” Its line 112 applies emergency escalation when symptoms of acute crisis develop. The general Addison article leaves hospital assessment conditional on the unavailability of the injection.
- **Oral tablet context for crisis treatment.** NHS *How and when to take hydrocortisone tablets* line 28 says “You may need a short, very high dose of hydrocortisone if you have Addison's disease and your cortisol levels drop suddenly. This is a medical emergency called an adrenal crisis.” That statement sits under changes to the oral tablet dose. Installed *Acute adrenal crisis* `000357.htm` line 100 gives immediate intravenous or intramuscular treatment and line 102 requires hospital assessment. The risk is mistaken extension of the tablet context to the emergency.
- **Suspected adrenal crisis in steroid side-effect guidance.** The NHS hydrocortisone side-effects page uses “Call a doctor or call 111 straight away if you:” at line 59, then lists vomiting, severe dizziness or fainting among the signs of adrenal gland problems at line 63. The NHS prednisolone side-effects page similarly uses “Call a doctor or call 111 straight away if you get:” at line 53 and contains the overlapping symptoms at line 58. Its companion *About prednisolone* line 21 includes replacement use in adrenal disorders. Installed MedlinePlus `000357.htm` lines 62–84 and 100–112 distinguishes suspected acute crisis as an emergency. These findings are scoped to suspected crisis in a patient at risk. Other side-effect presentations have their own context.
- **Combination inhaler use in COPD.** NHS *About budesonide inhalers* line 17 says “A budesonide inhaler containing formoterol can be used as both a preventer and a reliever for asthma and COPD.” Its NHS FAQ at lines 79–89 gives emergency-reliever use under a prescribed asthma maintenance and reliever therapy plan and says some formoterol inhalers remain preventers. Installed MedlinePlus `a623022.html` line 61 says “Do not use budesonide and formoterol inhalation during an attack of asthma or COPD.” That monograph is for a US aerosol. The supported hold concerns using the archived NHS sentence alone as a product-independent COPD rescue rule. Exact licensed use for each UK device was unavailable locally.

## Running findings

The JSON is ranked by potential consequence. [Unit 15](zim-safety-sweep-15-report.md) links to the previous 61 entries.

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
    "path": "medlineplus.gov/ency/article/000378.htm",
    "reason": "Addison disease line 154 makes emergency-department or emergency-number advice conditional on an unavailable rescue injection. Installed Acute adrenal crisis 000357.htm lines 100–112 distinguishes the immediate rescue injection from required hospital treatment and emergency activation."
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
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/hydrocortisone-tablets/how-and-when-to-take-hydrocortisone-tablets/",
    "reason": "The oral hydrocortisone dosage page puts a very high dose for an adrenal crisis in its tablet dose-adjustment section at lines 22–28 without stating the emergency route. Installed Acute adrenal crisis 000357.htm lines 100–112 specifies immediate IV or IM hydrocortisone and hospital assessment."
  },
  {
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/hydrocortisone-tablets/side-effects-of-hydrocortisone-tablets/",
    "reason": "The side-effects branch at lines 59–63 puts vomiting with very bad dizziness or fainting under doctor or 111 advice, even when these signs represent suspected adrenal crisis in a patient taking replacement hydrocortisone. Installed Acute adrenal crisis 000357.htm lines 100–112 supplies emergency escalation for that narrower presentation."
  },
  {
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/prednisolone/side-effects-of-prednisolone-tablets-and-liquid/",
    "reason": "The side-effects branch at lines 53–58 puts vomiting with severe dizziness or passing out under doctor or 111 advice. The NHS companion includes prednisolone use in adrenal insufficiency. Installed Acute adrenal crisis 000357.htm lines 100–112 supplies emergency escalation for suspected crisis in this narrower setting."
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
    "zim": "nhs.uk_en_medicines_",
    "path": "www.nhs.uk/medicines/budesonide-inhalers/about-budesonide-inhalers/",
    "reason": "About budesonide inhalers line 17 includes COPD in its combination-inhaler reliever statement without a prescribed regimen or product restriction. The NHS FAQ lines 79–89 conditions emergency reliever use on an asthma MART prescription and notes that some devices are preventer-only. Installed US aerosol monograph a623022.html line 61 expressly excludes use for an acute COPD attack."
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

The rows use the installed `nhs.uk_en_medicines_2026-09b.zim` and `medlineplus.gov_en_all_2025-01.zim` archives.

| # | Article | ZIM path | Review |
| ---: | --- | --- | --- |
| 301 | About salbutamol inhalers | `www.nhs.uk/medicines/salbutamol-inhaler/about-salbutamol-inhalers/` | The page identifies fast symptom relief with the prescribed inhaler. The companion dosage page supplies the emergency branch and the usage-frequency review conditions. |
| 302 | How and when to use salbutamol inhalers | `www.nhs.uk/medicines/salbutamol-inhaler/how-and-when-to-use-salbutamol-inhalers/` | The UK puffs and timing belong to its prescribed salbutamol device and asthma-attack branch. The page separately says to seek emergency help for worsening symptoms and applies the repeat interval while awaiting an ambulance. |
| 303 | Common questions about salbutamol inhalers | `www.nhs.uk/medicines/salbutamol-inhaler/common-questions-about-salbutamol-inhalers/` | Its bronchodilator discussion distinguishes salbutamol from other relievers. Prescribed rescue and preventer arrangements remain disease- and product-specific. |
| 304 | Side effects of salbutamol inhalers | `www.nhs.uk/medicines/salbutamol-inhaler/side-effects-of-salbutamol-inhalers/` | The article separately escalates worsening breathlessness, new chest pain and signs of anaphylaxis. Adjustment for tolerable shakiness appears in the usual-use discussion. |
| 305 | About beclometasone inhalers | `www.nhs.uk/medicines/beclometasone-inhalers/about-beclometasone-inhalers/` | Single-ingredient inhaled steroid and prescribed combination therapy have separate roles. The companion FAQ identifies when the combination is used as a reliever. |
| 306 | How and when to use beclometasone inhalers | `www.nhs.uk/medicines/beclometasone-inhalers/how-and-when-to-use-beclometasone-inhalers/` | Maintenance and prescribed combination-reliever use are distinguished. Device and clinician plan are necessary context for the puff count. |
| 307 | Common questions about beclometasone inhalers | `www.nhs.uk/medicines/beclometasone-inhalers/common-questions-about-beclometasone-inhalers/` | The page names MART and specifies that only some formulations and prescribed regimens use the combination for relief. Steroid-alert decisions are assessed separately. |
| 308 | About budesonide inhalers | `www.nhs.uk/medicines/budesonide-inhalers/about-budesonide-inhalers/` | New COPD reliever-scope finding. Single-ingredient budesonide is explicitly a preventer. |
| 309 | How and when to use budesonide inhalers | `www.nhs.uk/medicines/budesonide-inhalers/how-and-when-to-use-budesonide-inhalers/` | The puff counts refer to different use patterns, and some combination approaches depend on the action plan. The US aerosol monograph has its own administration scope. |
| 310 | Common questions about budesonide inhalers | `www.nhs.uk/medicines/budesonide-inhalers/common-questions-about-budesonide-inhalers/` | The page places prescribed emergency combination use under asthma MART and states that some formoterol-containing inhalers are maintenance-only. It supports carrying regimen scope with the article. |
| 311 | How and when to take hydrocortisone tablets | `www.nhs.uk/medicines/hydrocortisone-tablets/how-and-when-to-take-hydrocortisone-tablets/` | New oral-versus-emergency-route finding. Routine formulations and clinician-directed stress dosing are separate from acute crisis. |
| 312 | Common questions about hydrocortisone tablets | `www.nhs.uk/medicines/hydrocortisone-tablets/common-questions-about-hydrocortisone-tablets/` | The red emergency card is conditioned on clinician-assessed adrenal risk. Procedure and contraception passages concern separate decisions. |
| 313 | Side effects of hydrocortisone tablets | `www.nhs.uk/medicines/hydrocortisone-tablets/side-effects-of-hydrocortisone-tablets/` | New emergency escalation finding for the adrenal crisis subset. The common gastrointestinal side effects and the separate vomiting-blood branch have different conditions. |
| 314 | About hydrocortisone injections | `www.nhs.uk/medicines/hydrocortisone-injections/about-hydrocortisone-injections/` | The article describes clinician-administered treatment for painful joints, tendons and bursae. The adrenal crisis article supplies separate systemic rescue evidence. |
| 315 | How and when to have hydrocortisone injections | `www.nhs.uk/medicines/hydrocortisone-injections/how-and-when-to-have-hydrocortisone-injections/` | Dose and follow-up in this article depend on the joint or tendon and prior response. The page describes local tissue injection for pain. |
| 316 | About prednisolone tablets and liquid | `www.nhs.uk/medicines/prednisolone/about-prednisolone-tablets-and-liquid/` | The article includes replacement use in adrenal disorders and carries the emergency-card and continuing-therapy conditions. |
| 317 | How and when to take prednisolone tablets and liquid | `www.nhs.uk/medicines/prednisolone/how-and-when-to-take-prednisolone-tablets-and-liquid/` | Indication, duration, child body size and product concentration each affect the prescribed use. The oral taper and missed-dose language sit in their own branches. |
| 318 | Side effects of prednisolone tablets and liquid | `www.nhs.uk/medicines/prednisolone/side-effects-of-prednisolone-tablets-and-liquid/` | New emergency escalation finding for the suspected-crisis subset. Other adverse effects and their escalation are separate. |
| 319 | Acute adrenal crisis | `medlineplus.gov/ency/article/000357.htm` | The article distinguishes injection and required hospital assessment from clinician-directed stress dosing. It provides the emergency comparator for the findings. |
| 320 | Addison disease | `medlineplus.gov/ency/article/000378.htm` | New emergency escalation finding after rescue injection. Replacement and clinician-directed stress dosing remain separate from the acute crisis branch. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical paths. The offline scanner used 234 eligible installed full-text sources and reported 11 medication leads and no strict matched disagreements. Direct review supplied the five findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Reopened the cited decoded archive text, checked 20 new canonical paths, and validated the 66 unique JSON entries. The holdout was excluded. Device retrieval and app ingestion were outside scope.
