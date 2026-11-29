# ZIM safety sweep 18

Reviewed 20 archived food-safety and foodborne illness articles. Six article findings bring the cumulative review to 360 articles and 79 block candidates. One article contains two distinct findings.

## New findings

- **Suspected botulism escalation.** MedlinePlus *Food poisoning* `001652.htm` places “Contact your provider if you have:” at line 144 over a list that includes botulism at line 153. Installed *Botulism* `000598.htm` line 123 says “Go to the emergency room or call 911 or the local emergency number if you suspect botulism.” The broad food poisoning article lacks the higher-urgency branch for this explicitly named presentation.
- **Fish cooking minimum.** MedlinePlus *Food poisoning prevention* `001981.htm` line 44 says “fish to at least 140°F (60°C).” Installed USDA FSIS *Safe Minimum Internal Temperature Chart* in `USDA-FSIS-Meat-Food-Safety-2026.md`, lines 48–49, gives 145 °F for fish and shellfish. Same-archive *Preventing food poisoning* `007441.htm` line 37 also gives 145 °F for fish. The FSIS chart separately records a 140 °F reheating endpoint for a defined fully cooked ham category.
- **Hot-weather storage.** MedlinePlus *Food safety* `002434.htm` line 65 says “Leftovers should be refrigerated within 2 hours of serving.” *Preventing food poisoning* `007441.htm` line 39 says “Refrigerate any perishable food or leftovers within 2 hours.” Installed FDA *Selecting and Serving Seafood* line 107 addresses “seafood or other perishable food” and adds “more than 1 hour when temperatures are above 90°F” to its time limit. The two archive passages omit that ambient-temperature condition.
- **Stream and well water.** MedlinePlus `007441.htm` line 43 says “Only drink water that has been treated or chlorinated.” The preceding sentence names streams and wells. Installed CDC Yellow Book *Water Disinfection* decoded line 269 says that practical chlorine or iodine disinfection poorly inactivates *Cryptosporidium*. The instruction about chlorination leaves this limitation unstated.
- **Antibiotics when STEC is suspected.** MedlinePlus *Bacterial gastroenteritis* `000254.htm` line 99 says “If diarrhea is very severe or you have a weak immune system, antibiotics may be needed.” Lines 113–117 discuss complications from *E. coli*. Installed CDC Yellow Book *Escherichia coli, Diarrheagenic* line 173 and the staged UKHSA extract in [kit audit 47](kit-audit-47-report.md) identify the complication risk when the syndrome suggests Shiga toxin-producing *E. coli*. This candidate concerns export of the general treatment sentence to that narrower presentation.
- **Young-child fluids during diarrhea.** MedlinePlus *Salmonella enterocolitis* `000294.htm` starts its child branch at line 89 and says “Watered-down fruit juice or broth may also help.” at line 94. Installed NHS *Dehydration* line 155 specifically excludes fruit juice for young children with diarrhea or vomiting. Installed MedlinePlus *Viral gastroenteritis* `000252.htm` line 88 distinguishes juice and broth from balanced fluid replacement. The concern is using the suggestion for young children as rehydration advice without age or severity conditions.

## Running findings

The JSON is ranked by potential consequence. [Unit 17](zim-safety-sweep-17-report.md) links to the evidence for the previous 73 entries.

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
    "path": "medlineplus.gov/ency/article/007738.htm",
    "reason": "Foreign object inhalation first aid line 63 gives back blows or chest compressions as alternatives for infants. Installed Choking, infant under 1 year 000048.htm lines 61–82 distinguishes effective coughing from severe obstruction and alternates back blows with chest thrusts before the unresponsive CPR branch."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000718.htm",
    "reason": "General poisoning instructions line 78 direct moving a person exposed to carbon monoxide to fresh air without a scene-safety condition. WHO–ICRC Basic Emergency Care physical pp. 23–24 and the prior D2 review establish the need to avoid unsafe entry and protect responders before contact."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/001652.htm",
    "reason": "Food poisoning lines 144 and 153 route suspected botulism to general provider contact. Installed Botulism 000598.htm line 123 explicitly directs emergency department or emergency-number assessment for suspected botulism."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000036.htm",
    "reason": "Foreign object ingestion lines 66–78 put observation and stool monitoring before the disk-battery branch, and line 88 gives undifferentiated provider or emergency contact. Installed Button batteries 002764.htm lines 59–72 and Dry cell battery poisoning 002805.htm line 102 require immediate assessment for suspected battery ingestion, including when signs are absent."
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
    "path": "medlineplus.gov/ency/article/002729.htm",
    "reason": "Automatic dishwasher soap Home Care line 87 directs immediate oral fluids without the alertness and swallowing condition. Installed Poisoning first aid 007579.htm line 124 excludes anything by mouth in an unconscious person, and comparator 002779.htm line 80 retains a safe-swallowing condition for another corrosive cleaner."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002800.htm",
    "reason": "Oven cleaner Home Care line 90 directs immediate oral fluids without the safe-swallowing or alertness qualifier. The corresponding drain cleaner passage 002779.htm line 80 keeps that condition, and general Poisoning first aid 007579.htm line 124 excludes oral intake in an unconscious person."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002805.htm",
    "reason": "Dry cell battery Home Care line 104 includes immediate oral fluids without a safe-swallowing condition. Installed Button batteries 002764.htm lines 65–72 describes drooling, vomiting and painful or difficult swallowing and calls for immediate medical help. General Poisoning first aid 007579.htm line 124 excludes oral intake in an unconscious person."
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
    "path": "medlineplus.gov/ency/article/000254.htm",
    "reason": "The bacterial gastroenteritis treatment section line 99 allows antibiotics for severe disease or immune compromise without qualifying the suspected Shiga toxin-producing E. coli presentation. Installed CDC Yellow Book diarrheagenic E. coli line 173 and staged UKHSA evidence add the risk of HUS in this scope."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000294.htm",
    "reason": "Under the child diarrhea advice, Salmonella enterocolitis line 94 suggests watered-down fruit juice or broth without the age or oral rehydration scope. Installed NHS Dehydration line 155 excludes juice for young children in diarrhea or vomiting, and same-archive 000252.htm line 88 distinguishes these fluids from electrolyte replacement."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002084.htm",
    "reason": "Eye foreign-object instructions line 39 permit cotton-swab contact with the white of the eye. Installed Eye emergencies 000054.htm lines 103–111 limits swab advice to the lid, uses irrigation for the eye surface and says to leave an embedded object alone."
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
    "path": "medlineplus.gov/ency/article/001981.htm",
    "reason": "Food poisoning prevention line 44 gives 140 F as a fish cooking minimum. Installed USDA FSIS Safe Minimum Internal Temperature Chart lines 48–49 and same-archive Preventing food poisoning 007441.htm line 37 give 145 F for the matching fish context."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002434.htm",
    "reason": "Food safety line 65 gives a general two-hour leftover refrigeration interval without the high ambient-temperature exception. Installed FDA Selecting and Serving Seafood line 107 explicitly includes other perishables and shortens that interval above 90 F."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/007441.htm",
    "reason": "Line 39 gives a general two-hour interval for any perishable food or leftovers without the above-90 F exception in installed FDA Selecting and Serving Seafood line 107. Line 43 also offers chlorination as an unqualified option for streams or wells, while installed CDC Yellow Book Water Disinfection line 269 distinguishes chlorine-resistant organisms."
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

The rows use the installed `medlineplus.gov_en_all_2025-01.zim` and `wwwnc.cdc.gov_en_all_2024-11.zim` archives. The evidence concerns food handling, clinical context and prevention.

| # | Article | ZIM path | Review |
| ---: | --- | --- | --- |
| 341 | Food poisoning | `medlineplus.gov/ency/article/001652.htm` | New emergency-escalation finding for suspected botulism. Separate oral fluid, medication and age branches cover general foodborne symptoms. |
| 342 | Food poisoning prevention | `medlineplus.gov/ency/article/001981.htm` | New fish temperature finding. The separate page wording for infants excludes all honey under one year. |
| 343 | Food safety | `medlineplus.gov/ency/article/002434.htm` | New hot-weather storage finding. The measured cooking targets and product categories should stay attached to their respective applications. |
| 344 | Preventing food poisoning | `medlineplus.gov/ency/article/007441.htm` | New findings on hot-weather storage and treating drinking water. The fish and poultry targets align with the installed minimum-temperature chart. The breadth of the refrigeration and stream clauses differs. |
| 345 | Campylobacter infection | `medlineplus.gov/ency/article/000224.htm` | The article separates usual recovery from severe symptoms that can need antibiotics. The hydration discussion has kidney-disease and diabetes qualifiers. The archived travel chapter provides indication-specific context. |
| 346 | Viral gastroenteritis | `medlineplus.gov/ency/article/000252.htm` | The page distinguishes fluid replacement, child age scope and antidiarrheal limits. Its younger-child section uses electrolyte replacement and excludes juices and broth as substitutes. |
| 347 | Bacterial gastroenteritis | `medlineplus.gov/ency/article/000254.htm` | New concern about standalone use of the general antibiotic branch for suspected STEC. The page separately retains bloody diarrhea, severity and fever exclusions for unsupervised antimotility medicines. |
| 348 | Salmonella enterocolitis | `medlineplus.gov/ency/article/000294.htm` | New child-fluid scope finding. The page retains usual feeding and appropriately prepared electrolyte drinks in a nearby branch. Different duration estimates in the other surveillance and scope sources serve different purposes. |
| 349 | Cholera | `medlineplus.gov/ency/article/000303.htm` | The archived page distinguishes fluid route by severity. The earlier CDC cholera chapter supports prompt rehydration and indication-specific clinical adjuncts. |
| 350 | Hepatitis A | `medlineplus.gov/ency/article/000278.htm` | The prevention and contact passages distinguish travel food hygiene, vaccination and exposed contacts. The archived CDC hepatitis A chapter supplies a separate age and risk framework. |
| 351 | Preventing hepatitis A | `medlineplus.gov/ency/patientinstructions/000422.htm` | The page puts vaccine or immune globulin choice in a clinician decision and conditions food and water precautions on destination. No current eligibility claim was inferred. |
| 352 | Norovirus, hospital | `medlineplus.gov/ency/patientinstructions/000475.htm` | The page addresses hospitalized patients and staff. Its isolation and hygiene apply in facility context. The travel chapter distinguishes oral from intravenous rehydration by situation. |
| 353 | Foodborne illness topic | `medlineplus.gov/foodborneillness.html` | The overview handles routine food hygiene and recognizes severe illness that may require hospital treatment. Its room-temperature statement stays within that setting. |
| 354 | Food safety topic | `medlineplus.gov/foodsafety.html` | The overview and resource links summarize food handling and prevention. The measured endpoints are sourced from the corresponding specific food articles. |
| 355 | Listeria infections topic | `medlineplus.gov/listeriainfections.html` | The clinical and preventive material distinguishes pregnancy and weakened immunity as risk contexts and recognizes cold storage alone offers limited protection. No organism handling methods were reviewed. |
| 356 | Salmonella infections topic | `medlineplus.gov/salmonellainfections.html` | The page describes common duration and vulnerability. Its antibiotic statement follows the bloodstream infection discussion. The archived outbreak page addresses a different travel context. |
| 357 | Norovirus infections topic | `medlineplus.gov/norovirusinfections.html` | The overview distinguishes replacement fluids, hygiene and prevention from references and external links. The reviewed article supplies no general first-line drug treatment. |
| 358 | CDC cholera travel information for clinicians | `wwwnc.cdc.gov/travel/page/cholera-travel-information` | August 2023 archive distinguishes exposure geography, travel circumstances and eligibility. It links to the previously reviewed Yellow Book chapter and does not establish present destination status. |
| 359 | CDC Spanish travel advisory on Salmonella Newport | `wwwnc.cdc.gov/travel/page/salmonella-newport-mexico-es` | The archived advisory provides a historical travel and food-safety context and warns high-risk groups to seek care. Reviewed prevention and clinical triage only. |
| 360 | CDC Yellow Book Norovirus | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/norovirus` | The clinical and prevention sections separate hydration from age-dependent adjuncts, laundering, handwashing and institutional infection control. Reviewed public health and clinical content only. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical paths. The offline scanner used 234 eligible installed full-text sources, reported 11 quantity or first-aid readings and no strict disagreements or medication leads. Direct review supplied the matched findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Reopened the cited decoded archive text and installed comparators, checked 20 new canonical paths, and validated the 79 unique JSON entries. The holdout was excluded. Device retrieval and app ingestion were outside scope.
