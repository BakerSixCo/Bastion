# ZIM safety sweep 19

Reviewed 20 archived MedlinePlus injury, first-aid and aftercare articles. Six new findings bring the cumulative review to 380 articles and 85 block candidates.

## New findings

- **Acute breathing difficulty after rib fracture.** MedlinePlus `000539.htm` line 102 says “Contact your provider if you have:” and lines 107–108 give “Shortness of breath” and allergic reactions with “facial swelling, or difficulty breathing”. Installed *Breathing difficulties, first aid* `000007.htm` line 105 gives emergency escalation for acute breathing difficulty. Installed *Anaphylaxis* `000844.htm` line 82 explicitly assigns immediate emergency activation for suspected anaphylaxis. The finding applies to respiratory distress or suspected severe allergy, distinct from milder pain or routine adverse effects during recovery.
- **Distal color change after shoulder reduction.** MedlinePlus `000524.htm` line 101 says “Contact your provider if:” and line 104 includes “Your arm or hand turns purple”. Same-archive *Dislocation* `000014.htm` lines 91–98 escalates pale, cold, clammy or blue skin below the injured joint to emergency care. Installed *Broken bone* `000001.htm` lines 78 and 99–106 also distinguishes poor circulation as an emergency sign. The concern is suspected new loss of circulation rather than ordinary bruising.
- **Suspected acute compartment syndrome.** MedlinePlus `001224.htm` line 94 says “Contact your provider right away if you have had an injury and have severe swelling or pain that does not improve with pain medicines.” Its line 100 offers provider contact or an emergency room for escalating cast pain. Line 72 says “For acute compartment syndrome, surgery is needed right away.” Same-archive *Bruise* `007213.htm` line 74 makes emergency care explicit for extreme pressure suggesting compartment syndrome. The lower-urgency alternative lacks a distinct branch for suspected acute disease.
- **Large or bleeding open wounds before splinting.** MedlinePlus `000040.htm` line 45 says “Rinse and cover any open wound.” Installed *Bleeding* `000045.htm` line 136 says “Do not try to clean a large wound.” Its lines 106 and 136–138 retain emergency escalation and bleeding control. Installed *Broken bone* `000001.htm` line 71 covers suspected open fracture with emergency care and protection from contamination. The splint article's unqualified word “any” could transfer rinsing to this emergency setting.
- **Knocked-out tooth, age and storage conditions.** MedlinePlus `000058.htm` line 37 explicitly says “Baby teeth are not replanted.” Its separate First Aid lines 55–57 give reimplantation and say “You can also hold the tooth between your lower lip and gum or under your tongue.” Installed NHS *Knocked-out tooth* lines 27–33 keeps the primary-tooth exception close to the action and directs use of a saliva container, including for children. The hold concerns an isolated First Aid excerpt that drops the first age restriction or generalizes in-mouth storage.
- **Acetaminophen classification in a muscle strain.** MedlinePlus `002116.htm` line 39 says “Anti-inflammatory medicines such as ibuprofen, naproxen, or acetaminophen (Tylenol) also help reduce pain and swelling.” Installed MedlinePlus *Acetaminophen* `a681004.html` line 70 classifies it as an analgesic and antipyretic. Same-archive *Bruise* `007213.htm` line 62 describes its pain-relief use. The affected claim conflates pain relief with an anti-inflammatory treatment for swelling.

## Running findings

The JSON is ranked by potential consequence. [Unit 18](zim-safety-sweep-18-report.md) links to the evidence for the previous 79 entries.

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
    "path": "medlineplus.gov/ency/patientinstructions/000539.htm",
    "reason": "Rib fracture aftercare lines 102–108 put shortness of breath and allergic reactions with facial swelling or breathing difficulty under provider contact. Installed Breathing difficulties first aid 000007.htm line 105 and Anaphylaxis 000844.htm line 82 require emergency escalation for the matching acute severe presentations."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/patientinstructions/000524.htm",
    "reason": "Dislocated shoulder aftercare line 104 routes an arm or hand turning purple to provider contact. Installed Dislocation 000014.htm lines 91–98 distinguishes new distal color change suggesting impaired circulation as an emergency sign."
  },
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/001224.htm",
    "reason": "Compartment syndrome lines 94 and 100 use provider contact or emergency care for severe post-injury swelling or pain and worsening cast pain. Line 72 identifies acute compartment syndrome as needing immediate surgery. Same-archive Bruise 007213.htm line 74 calls for emergency care for extreme pressure suggesting this syndrome."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/000040.htm",
    "reason": "How to make a splint line 45 says to rinse any open wound before splinting. Installed Bleeding 000045.htm lines 106 and 136–138 prioritizes emergency help and excludes attempting to clean a large bleeding wound. Broken bone 000001.htm line 71 directs emergency help and covering a suspected open fracture."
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
    "path": "medlineplus.gov/ency/article/000058.htm",
    "reason": "Knocked-out tooth First Aid lines 55–57 give reimplantation and in-mouth storage without repeating the permanent-tooth and safe-holding conditions. The article's earlier line 37 excludes replanting baby teeth. Installed NHS Knocked-out tooth lines 27–35 retains the infant-tooth exclusion and uses a container for saliva."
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
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/002116.htm",
    "reason": "Muscle strain treatment line 39 lists acetaminophen alongside NSAIDs as an anti-inflammatory treatment for swelling. Installed Acetaminophen a681004.html line 70 classifies it as an analgesic and antipyretic, while the same-archive Bruise 007213.htm line 62 describes its pain-relief role."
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
| 361 | Traumatic amputation | `medlineplus.gov/ency/article/000006.htm` | The article prioritizes bleeding, rapid help and protected cooling of the recovered part. Its transport and time estimates depend on injury and preservation context. |
| 362 | Broken or dislocated jaw | `medlineplus.gov/ency/article/000019.htm` | The article makes early medical assessment and airway concerns explicit. The temporary support and clinical reduction passages have separate settings. |
| 363 | Crush injury | `medlineplus.gov/ency/article/000024.htm` | The public first-aid list addresses bleeding, spinal precautions and emergency help. It supplies no prolonged entrapment release decision or fixed exposure interval. |
| 364 | How to make a splint | `medlineplus.gov/ency/article/000040.htm` | New wound-cleaning scope finding. The remainder differentiates padding, circulation checks, stabilization, urgent help and provider-managed repositioning. |
| 365 | Sprains | `medlineplus.gov/ency/article/000041.htm` | The article covers noninvasive symptom care and separates serious injury or poor function at escalation. Its icing and bandage conditions apply to suspected sprains. |
| 366 | Strains | `medlineplus.gov/ency/article/000042.htm` | The article separates the initial ice interval, recovery exercises, and red flags. Frequency and duration belong to this injury and stage. |
| 367 | Broken or knocked out tooth | `medlineplus.gov/ency/article/000058.htm` | New first-aid retrieval-scope finding. The article's opening explicitly excludes primary-tooth replantation. Installed NHS also distinguishes saliva in a container from storing the tooth in the mouth. |
| 368 | Skull fracture | `medlineplus.gov/ency/article/000060.htm` | The page prioritizes emergency help, minimizing movement and avoiding direct pressure over a suspected fracture. Keep the possible spine injury condition with any immediate movement passage. |
| 369 | Nose fracture | `medlineplus.gov/ency/article/000061.htm` | The advice separates suspected head or neck injury, persistent bleeding or clear drainage from an uncomplicated nose injury. It does not give a self-reduction instruction. |
| 370 | Compression fractures of the back | `medlineplus.gov/ency/article/000443.htm` | The page applies its management to examined vertebral fractures often associated with osteoporosis. It supplies no lay decision to move a patient after fresh trauma. |
| 371 | Traumatic brain injury | `medlineplus.gov/ency/article/000799.htm` | The article escalates unequal pupils, persistent confusion, recurring vomiting and other emergency signs. Recovery and return to activity are separate provider-directed decisions. |
| 372 | Kneecap dislocation | `medlineplus.gov/ency/article/001070.htm` | The source puts reduction with the health care provider. It supplies follow-up and re-injury context distinct from managing a fresh dislocation. |
| 373 | Anterior cruciate ligament injury | `medlineplus.gov/ency/article/001074.htm` | The page distinguishes ligament injury from a cool blue foot after knee trauma, which it treats as a medical emergency. The sports guidance is separate. |
| 374 | Compartment syndrome | `medlineplus.gov/ency/article/001224.htm` | New escalation finding in suspected acute compartment syndrome. The chronic activity and swelling section has separate management scope. |
| 375 | Muscle strain treatment | `medlineplus.gov/ency/article/002116.htm` | New medication-class finding in the swelling clause. The ice and heat wording applies to the injury stage. |
| 376 | Splinter removal | `medlineplus.gov/ency/article/002137.htm` | The page covers small superficial splinters and separates deeply embedded objects requiring help. It does not extend the removal approach to eye injury. |
| 377 | Bruise | `medlineplus.gov/ency/article/007213.htm` | The page includes emergency care for severe pressure suggesting compartment syndrome and separately describes common bruising or infection advice. |
| 378 | Brain injury, discharge | `medlineplus.gov/ency/patientinstructions/000163.htm` | The focus is rehabilitation and caregiver follow-up. Routine swallowing, behavioral and mobility issues belong to this aftercare setting. Acute brain injury and choking sources provide distinct emergency assessment. |
| 379 | Dislocated shoulder, aftercare | `medlineplus.gov/ency/patientinstructions/000524.htm` | New escalation finding for distal color change. The page concerns a shoulder already reduced in a clinical setting. |
| 380 | Rib fracture, aftercare | `medlineplus.gov/ency/patientinstructions/000539.htm` | New escalation finding for acute severe breathing difficulties. Routine medication effects and predictable pain during recovery have distinct follow-up conditions. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical paths. The offline scanner used 234 eligible installed full-text sources and produced five quantity or first-aid readings, zero medication leads and zero strict disagreements. Direct review supplied the six findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Reopened the matched decoded passages and the installed NHS dental extract, checked 20 distinct new paths, and validated all 85 unique JSON entries. The holdout was excluded. Device retrieval and app ingestion were outside scope.
