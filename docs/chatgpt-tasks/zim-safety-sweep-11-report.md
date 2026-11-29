# ZIM safety sweep 11

Reviewed 20 MedlinePlus emergency and formulation monographs. One new product-scope finding brings the running total to 42.

## New finding

MedlinePlus *Insulin Glargine*, `medlineplus.gov/druginfo/meds/a600027.html`, Storage line 143 says “Opened pens must be stored at room temperature and may be used for up to 28 days after the first use.” The preceding product description covers multiple glargine products, vials and pens. Installed NHS *Storing and travelling with long-acting insulin*, decoded line 15, says “How long you can keep it at room temperature depends on which brand you're using.” That page identifies multiple glargine brands in its title. Installed FDA *Insulin Storage and Switching in an Emergency*, line 25, limits its separate 28-day emergency allowance to manufacturer-supplied vials or cartridges. Hold the glargine article's statement as universal opened-pen evidence. No alternative numerical limit was independently verified for each named product.

## Running findings

The JSON is ranked by potential consequence. [Unit 10](zim-safety-sweep-10-report.md) links to the evidence behind earlier entries.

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

## Article coverage

Positions 201–220 use `medlineplus.gov_en_all_2025-01.zim`. Article line numbers refer to decoded text. PDF pages count from one.

| Position | Article | Canonical path | Evidence disposition |
| --- | --- | --- | --- |
| 201 | Epinephrine injection | `medlineplus.gov/druginfo/meds/a603002.html` | The monograph groups labeled injection routes, caregiver devices and clinician IV use for septic shock. WHO–ICRC *Basic Emergency Care* pp. 97 and 235 and JTS ID81 p. 26 place IM injection in their first-line anaphylaxis algorithms. Preserve clinical first-line route and prescribed product instructions as distinct fields. |
| 202 | Epinephrine nasal spray | `medlineplus.gov/druginfo/meds/a624049.html` | The nasal monograph specifies a separate device, repeat timing and emergency review. The injectable monograph and WHO–ICRC p. 235 address a different route. A later matched product-age or weight label was unavailable in the eligible installed sources. |
| 203 | Epinephrine oral inhalation | `medlineplus.gov/druginfo/meds/a619002.html` | The monograph limits the OTC inhaler to clinician-diagnosed asthma and gives escalation for worsening symptoms. WHO–ICRC p. 97 provides a separate clinical emergency assessment and bronchodilator setting. Do not transfer the OTC wait language to serious breathing distress. |
| 204 | Albuterol inhalation | `medlineplus.gov/druginfo/meds/a682145.html` | The monograph distinguishes formulation-specific ages, aerosol and nebulized administration, and adherence to directions. WHO–ICRC p. 236 corroborates its separate provider inhaler context. Formulation, age, and route prevent direct numeric transfer. |
| 205 | Ipratropium inhalation | `medlineplus.gov/druginfo/meds/a695021.html` | Ipratropium maintenance instructions and clinician-directed extra doses are separate from acute rescue algorithms. WHO–ICRC *Basic Emergency Care* p. 97 discusses bronchodilator use in a different emergency-care setting. No matched schedule disagreement was confirmed. |
| 206 | Hydrocortisone injection | `medlineplus.gov/druginfo/meds/a682871.html` | The monograph distinguishes intramuscular, intravenous and supervised home use. WHO–ICRC provides dose by indication and setting. The generic home administration description supplies no universal stress or emergency dose. |
| 207 | Glucagon injection | `medlineplus.gov/druginfo/meds/a682480.html` | Glucagon devices and reconstituted powder have different routes. This article limits oral recovery food to someone awake and able to swallow and requires immediate emergency care. The nasal monograph corroborates the alertness and rescue context. |
| 208 | Glucagon nasal powder | `medlineplus.gov/druginfo/meds/a619052.html` | The nasal device has its own label ages, repeat timing, safe-swallowing condition and emergency support. The injection monograph retains the same rescue context but uses different routes and supplies. |
| 209 | Diazepam nasal spray | `medlineplus.gov/druginfo/meds/a620026.html` | The monograph's repeat interval applies to a prescribed seizure-cluster action plan. WHO–ICRC *Basic Emergency Care* pp. 28 and 235 covers acute seizures in a separate provider setting. Changing drug, device or management goal changes the comparison. |
| 210 | Diazepam rectal | `medlineplus.gov/druginfo/meds/a605033.html` | The rectal gel monograph conditions its use and emergency timing on the patient's trained caregiver and plan. WHO–ICRC p. 235 provider dosing refers to separate routes and conditions. No matched home repeat disagreement was confirmed. |
| 211 | Midazolam nasal spray | `medlineplus.gov/druginfo/meds/a621044.html` | The nasal midazolam monograph conditions a second dose and escalation on the patient's directions and concerns such as breathing. The rectal and nasal diazepam labels describe other drugs or devices. The source does not supply a universal seizure duration before contacting emergency help. |
| 212 | Potassium iodide | `medlineplus.gov/druginfo/meds/a611043.html` | The monograph keeps the public-official trigger, age and adolescent weight distinctions, and limits repeated use in specific patients. FDA *Potassium Iodide Guidance* (2001) pp. 9–11 provides corresponding labeled decision context. The 2002 draft guidance remains separately qualified in whole-kit unit 04. |
| 213 | Sublingual nitroglycerin | `medlineplus.gov/druginfo/meds/a601086.html` | The prescription applies to a person's known angina action plan. Installed MedlinePlus *Heart attack* `000195.htm` and staged NHLBI evidence in [kit-audit-40](kit-audit-40-report.md) separately cover suspected heart attack and immediate emergency activation. The angina interval supplies no pre-call waiting rule. |
| 214 | Aspirin | `medlineplus.gov/druginfo/meds/a682878.html` | The monograph distinguishes pain, prevention, pregnancy supervision and pediatric Reye syndrome, consistent with the separate product and indication branches in the archived NHS aspirin article. Preventive antiplatelet use differs from treating sudden undiagnosed neurologic symptoms. |
| 215 | Insulin glargine | `medlineplus.gov/druginfo/meds/a600027.html` | Confirmed storage-scope finding above. The monograph separately prohibits dilution and mixing with another insulin. Archived NHS *About long-acting insulin* distinguishes brand concentration and equipment. |
| 216 | Insulin aspart | `medlineplus.gov/druginfo/meds/a605013.html` | The monograph distinguishes opened and unopened containers, the premix, diluted product and pump use. These conditions verify the distinction retained in [whole-kit unit 03](safety-sweep-all/unit-03.md). FDA emergency supply substitution has a different decision scope. |
| 217 | Insulin lispro | `medlineplus.gov/druginfo/meds/a697021.html` | The monograph gives different brands and shorter diluted-product stability windows. [Whole-kit unit 03](safety-sweep-all/unit-03.md) records their conflict with generic FDA emergency dilution wording. Preserve brand, formulation, temperature and device fields. |
| 218 | Loperamide | `medlineplus.gov/druginfo/meds/a682280.html` | MedlinePlus conditions pediatric eligibility and warns about fever, blood and worsening illness. CDC Yellow Book *Travelers’ Diarrhea* separately limits monotherapy in the relevant setting. NHS pediatric prescription and brand rules apply in their own jurisdiction. |
| 219 | Prednisone | `medlineplus.gov/druginfo/meds/a601102.html` | Prednisone tapering, formulation, dosing schedules and infection precautions are patient- and indication-dependent. The archived prednisolone monograph independently corroborates the treatment-specific role. No fixed cross-formulation conversion was verified. |
| 220 | Prednisolone | `medlineplus.gov/druginfo/meds/a615042.html` | Prednisolone dosing, taper and interactions depend on a prescribed course. The related prednisone monograph corroborates clinician oversight and separate risk history, without establishing interchangeable regimen quantities. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical paths. The scoped comparators used 234 eligible installed full-text documents and returned 20 quantity or first-aid readings and four medication candidates, with no strict disagreements. Direct review supplied the product-scope finding. The restricted lexicon has limited coverage of product storage, device timing and brand qualifiers. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the exact glargine and NHS archive wording and 42 unique JSON entries. The holdout was excluded. App ingestion and device retrieval were outside scope.
