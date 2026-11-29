# ZIM safety sweep 13

Reviewed 20 anticoagulant, antiplatelet and bleeding articles across the NHS and MedlinePlus archives. Five new findings bring the cumulative review to 260 articles and 48 block candidates.

## New findings

- **DVT discharge, emergency escalation.** MedlinePlus `000027.htm` line 81 says “Contact your provider if:” before “You are short of breath (it is hard to breathe)”, “You have chest pain, especially if it gets worse upon taking a deep breath in” and “You cough up blood” at lines 86–88. Same-archive *Deep vein thrombosis* `000156.htm` lines 151–155 uses “Go to the emergency room or call the local emergency number (such as 911) if you have DVT and you develop:” for the matching symptoms. *Pulmonary embolus* `000132.htm` line 140 independently specifies emergency escalation.
- **Warfarin and apixaban, serious side effects.** Archived NHS warfarin lines 77 and 82 and apixaban lines 97 and 102 include signs of suspected bleeding in the brain and anaphylaxis, including stroke-like signs or breathing difficulty. Both articles follow their symptom descriptions with “Urgent advice: Call NHS 111 if:” at lines 86 and 105, respectively. The archived NHS rivaroxaban and edoxaban pages both contain “Immediate action required: Call 999 if:” at line 110, with suspected anaphylaxis or bleeding inside the brain at line 112. Installed MedlinePlus *Stroke* `000726.htm` line 142 and *Anaphylaxis* `000844.htm` line 82 corroborate immediate escalation for those life-threatening presentations. The scope is the two emergency presentations, distinct from generic head injury or minor bleeding.
- **GI bleeding, vomiting-blood branch.** MedlinePlus `003133.htm` line 87 says “Contact your health care provider if:” and line 91 includes “You vomit blood or you vomit material that looks like coffee grounds”. The later clinical-care section at line 97 recognizes that GI bleeding can require immediate medical care. Same-archive *Vomiting blood* `003118.htm` line 64 says “Get medical attention right away.” Its line 68 makes immediate examination explicit.
- **Rivaroxaban, missed dose.** Archived NHS rivaroxaban line 48 says “Do not take 2 doses to make up for a missed dose.” The article includes DVT and PE at lines 15–16 and usual once- or twice-daily use at line 30. Installed MedlinePlus `a611049.html` line 117 instead says “You may take 2 doses at the same time to make up for the missed dose.” This is conditional on the same-day adult twice-daily DVT/PE treatment context. Its immediately adjacent CAD/PAD risk-reduction branch at line 118 has the opposite instruction. The finding concerns exporting one instruction across both regimens without its conditions.

The archived apixaban and edoxaban timing wording differs from the related MedlinePlus monographs near the next dose. Product information for the exact UK presentation was unavailable in the eligible local material. The reports preserve those differences as context.

## Running findings

The JSON is ranked by potential consequence. [Unit 12](zim-safety-sweep-12-report.md) links to the previous 43 findings.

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

The rows use the installed `nhs.uk_en_medicines_2026-09b.zim` and `medlineplus.gov_en_all_2025-01.zim` archives.

| # | Article | ZIM path | Review |
| ---: | --- | --- | --- |
| 241 | NHS Warfarin | `www.nhs.uk/medicines/warfarin/` | Emergency escalation finding. Regular INR monitoring is dose- and stability-dependent. Same-day missed-dose wording is broadly consistent with the MedlinePlus monograph. |
| 242 | NHS Apixaban | `www.nhs.uk/medicines/apixaban/` | Emergency escalation finding. The public missed-dose wording differs from MedlinePlus near the next scheduled dose. Applicable label or prescription context matters for that separate comparison. |
| 243 | NHS Rivaroxaban | `www.nhs.uk/medicines/rivaroxaban/` | Regimen-scope finding in missed-dose advice. The article separately distinguishes emergency dispatch from other urgent advice in its bleeding section. |
| 244 | NHS Edoxaban | `www.nhs.uk/medicines/edoxaban/` | The adult article uses once-daily treatment and a near-next-dose skip condition. MedlinePlus uses a same-day boundary. The US monograph distinguishes indication and initial injectable treatment. |
| 245 | MedlinePlus Warfarin | `medlineplus.gov/druginfo/meds/a682277.html` | The monograph limits its catch-up instruction to the same day and asks the patient to contact the prescriber. The NHS article likewise has a same-day limit. Monitoring is individualized. |
| 246 | MedlinePlus Apixaban | `medlineplus.gov/druginfo/meds/a613032.html` | The monograph describes use by indication and procedure, and a next-dose proximity caveat. Its withdrawal and procedure warnings attach to this prescribed medicine. |
| 247 | MedlinePlus Rivaroxaban | `medlineplus.gov/druginfo/meds/a611049.html` | The article has adult and pediatric sections and distinguishes the adult twice-daily DVT/PE and CAD/PAD missed-dose branches. It supplies the regimen contrast for the NHS finding. |
| 248 | MedlinePlus Edoxaban | `medlineplus.gov/druginfo/meds/a614055.html` | The monograph separates atrial fibrillation from DVT/PE after initial injectable anticoagulation. Same-day missed-dose guidance and treatment duration stay tied to the prescribed regimen. |
| 249 | MedlinePlus Dabigatran | `medlineplus.gov/druginfo/meds/a610024.html` | The product-specific missed-dose window, oral formulation, capsule and pellet administration rules and post-surgery schedule are distinct. |
| 250 | MedlinePlus Heparin injection | `medlineplus.gov/druginfo/meds/a682826.html` | Route, strength and indication are explicit. The article separates prescribed at-home injection from intravenous and catheter use. |
| 251 | MedlinePlus Enoxaparin injection | `medlineplus.gov/druginfo/meds/a601210.html` | The source addresses trained use of the prescribed syringe and a separate missed-dose branch. The heparin monograph and patient injection sheet refer to different product or device scopes. |
| 252 | MedlinePlus Clopidogrel | `medlineplus.gov/druginfo/meds/a601040.html` | The antiplatelet monograph separately handles missed doses, bleeding and consultation before interruption. Comparators in this batch have different drug-specific branches. |
| 253 | MedlinePlus Prasugrel | `medlineplus.gov/druginfo/meds/a609027.html` | Prior stroke or TIA, bleeding and procedure decisions are tied to the prescribed antiplatelet. Its own missed-dose wording supplies the relevant context. |
| 254 | MedlinePlus Ticagrelor | `medlineplus.gov/druginfo/meds/a611050.html` | The aspirin warning belongs to prescribed co-therapy and the article explicitly skips a missed ticagrelor dose. No newer matched aspirin strength label was verified locally. |
| 255 | MedlinePlus Deep vein thrombosis | `medlineplus.gov/ency/article/000156.htm` | The article differentiates DVT symptoms for provider contact from emergency signs after known DVT. The installed pulmonary embolus article corroborates emergency escalation. |
| 256 | MedlinePlus Gastrointestinal bleeding | `medlineplus.gov/ency/article/003133.htm` | Emergency escalation finding in the vomiting-blood branch. The broader GI article separately distinguishes occult and life-threatening bleeding. |
| 257 | MedlinePlus Prothrombin time | `medlineplus.gov/ency/article/003652.htm` | The usual treatment INR is explicitly qualified by the prescriber's choice. It has a separate reference range without anticoagulation. Preserve those conditions. |
| 258 | MedlinePlus Deep vein thrombosis discharge | `medlineplus.gov/ency/patientinstructions/000027.htm` | Emergency escalation finding in the symptom recommendation. The discharge care context is retained for prescribed anticoagulants, stockings and activity. |
| 259 | MedlinePlus Taking warfarin | `medlineplus.gov/ency/patientinstructions/000292.htm` | The advice ties monitoring, bleeding risk, procedures, diet and missed doses to the patient's provider. The NHS cranberry advice is stricter and requires source and local care context. |
| 260 | MedlinePlus How to give a heparin shot | `medlineplus.gov/ency/patientinstructions/000661.htm` | Training and strength checks precede distinct vial and prefilled syringe instructions. The page refers patients using low-molecular-weight heparins back to product-specific guidance. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical paths. The offline scanner used 234 eligible installed full-text sources and reported 10 quantity or first-aid readings and one medication lead, with no strict matched disagreements. Direct review found the five regimen and escalation issues. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Reopened the cited decoded lines and validated all 20 new paths and 48 unique JSON entries. The holdout was excluded. Device retrieval and app ingestion were outside scope.
