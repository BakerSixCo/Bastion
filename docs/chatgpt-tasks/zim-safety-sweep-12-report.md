# ZIM safety sweep 12

Reviewed 20 NHS archive articles on insulin. One new meal-timing finding brings the cumulative review to 240 articles and 43 block candidates.

## New finding

Archived NHS *How and when to take biphasic insulin*, dosage line 13 says “it should always be taken about 30 minutes before eating carbohydrates.” The archived NHS companion *Common questions about biphasic insulin* names the aspart, lispro and human insulin mixes at lines 39–41. Line 47 says “they start to work slightly quicker, so you may be able to take them with a shorter gap before eating.” The same-archive distinction makes the universal claim unsafe as standalone dosing evidence. A reader could inject a rapid-acting mixture too far ahead of the meal.

Installed MedlinePlus `a605013.html` line 57 and `a697021.html` line 59 support formulation-specific timing for their US presentations of premixed aspart and lispro. Their timings apply to the products named there. The candidate rests on the NHS articles' own disagreement.

## Other comparisons

- **Storage.** The NHS biphasic storage page's line 15 says “you can keep it out of the fridge at room temperature for up to 4 weeks.” Installed US MedlinePlus `a605013.html` line 148 and `a697021.html` line 144 give shorter limits for explicitly named US premixed pens. Local market labels for the exact UK presentations were unavailable. The archive also distinguishes opened pens, injected formulations and pump reservoirs. See [whole-kit unit 03](safety-sweep-all/unit-03.md) and [D2 unit 11](zim-safety-sweep-11-report.md).
- **Rescue escalation.** Both NHS side-effect pages put “you've given a glucagon injection and they have not recovered within 10 minutes” under their 999 call criteria, with immediate-call branches for unavailable or unfamiliar glucagon and for alcohol use. Installed US MedlinePlus `a682480.html` line 57 says “Once the glucagon has been given, immediately contact a doctor and get emergency medical treatment.” The decision here depends on preserving the jurisdiction and rescue plan alongside the passage. The available comparison does not establish an error in the UK protocol.

## Running findings

The JSON is ranked by potential consequence. [Unit 11](zim-safety-sweep-11-report.md) links to the evidence for the previous 42 entries.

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

All rows below come from the installed `nhs.uk_en_medicines_2026-09b.zim` archive. Article paths are canonical.

| # | Article | ZIM path | Review |
| ---: | --- | --- | --- |
| 221 | About long-acting insulin | `www.nhs.uk/medicines/insulin/long-acting-insulin/about-long-acting-insulin/` | The archived page specifies brand and concentration, including Toujeo versus other glargine brands. The separate long-acting storage article conditions room-temperature life on brand. The product discontinuation notice is time-sensitive. |
| 222 | How and when to take long-acting insulin | `www.nhs.uk/medicines/insulin/long-acting-insulin/how-and-when-to-take-long-acting-insulin/` | The clinician selects the dose and dosing frequency. The missed-dose window is for this insulin class. The instructions explicitly defer to the particular pen and prohibit doubling a forgotten dose. |
| 223 | Common questions about long-acting insulin | `www.nhs.uk/medicines/insulin/long-acting-insulin/common-questions-about-long-acting-insulin/` | The article distinguishes analogues, strengths and usual frequency. It describes equal prescribed insulin units at different volumes, with equipment selected by brand. |
| 224 | How and when to take rapid-acting insulin | `www.nhs.uk/medicines/insulin/rapid-acting-insulin/how-and-when-to-take-rapid-acting-insulin/` | The usual premeal timing explicitly depends on brand. The installed aspart and lispro monographs give examples with a meal-start or post-start window. The NHS page distinguishes pens and pumps. |
| 225 | Storing and travelling with rapid-acting insulin | `www.nhs.uk/medicines/insulin/rapid-acting-insulin/storing-and-travelling-with-rapid-acting-insulin/` | The room-temperature allowance follows the disposable-pen and cartridge scope. The installed aspart and lispro monographs have separate reservoir and dilution limits. Preserve that device and preparation context when retrieving the storage section. |
| 226 | Common questions about rapid-acting insulin | `www.nhs.uk/medicines/insulin/rapid-acting-insulin/common-questions-about-rapid-acting-insulin/` | The page qualifies meal timing by brand and discusses pump boluses separately. The product monographs distinguish pump compatibility and concentration. |
| 227 | How and when to take short-acting insulin | `www.nhs.uk/medicines/insulin/short-acting-insulin/how-and-when-to-take-short-acting-insulin/` | The premeal estimate includes a brand qualifier. Missed-dose handling points to the care team and the article prohibits doubling. Pump advice carries training and device context. |
| 228 | Storing and travelling with short-acting insulin | `www.nhs.uk/medicines/insulin/short-acting-insulin/storing-and-travelling-with-short-acting-insulin/` | The page explicitly conditions its two possible room-temperature intervals on cartridge brand. The installed human insulin monograph also separates its product presentations. |
| 229 | Common questions about short-acting insulin | `www.nhs.uk/medicines/insulin/short-acting-insulin/common-questions-about-short-acting-insulin/` | The page discusses trained pump use alongside injection. Read pump eligibility with the relevant formulation, manufacturer instructions and the separate type 1 diabetes article. |
| 230 | How and when to take intermediate-acting insulin | `www.nhs.uk/medicines/insulin/intermediate-acting-insulin/how-and-when-to-take-intermediate-acting-insulin/` | The timing and missed-dose branch are class-specific. The companion FAQ singles out intermediate-acting insulin as unsuitable for pump use. |
| 231 | Storing and travelling with intermediate-acting insulin | `www.nhs.uk/medicines/insulin/intermediate-acting-insulin/storing-and-travelling-with-intermediate-acting-insulin/` | The two in-use intervals apply to a disposable pen or cartridge and depend on brand. The article separately addresses unopened refrigeration and frozen-product disposal. |
| 232 | Common questions about intermediate-acting insulin | `www.nhs.uk/medicines/insulin/intermediate-acting-insulin/common-questions-about-intermediate-acting-insulin/` | The basal role, brand-specific equipment and pump exclusion are explicit. Separate mealtime therapy is contingent on the care plan. |
| 233 | How and when to take biphasic insulin | `www.nhs.uk/medicines/insulin/biphasic-insulin/how-and-when-to-take-biphasic-insulin/` | Confirmed meal-timing scope finding. The dosage section uses a universal rule covering rapid-acting analogue mixes and short-acting human mixes. |
| 234 | Storing and travelling with biphasic insulin | `www.nhs.uk/medicines/insulin/biphasic-insulin/storing-and-travelling-with-biphasic-insulin/` | The UK page gives an in-use disposable-pen or cartridge interval. Installed US monographs identify shorter intervals for particular opened premixed pens. Exact cross-market label equivalence was unavailable. |
| 235 | Common questions about biphasic insulin | `www.nhs.uk/medicines/insulin/biphasic-insulin/common-questions-about-biphasic-insulin/` | The page names the fixed-proportion mixes and distinguishes meal timing by formulation. It is direct same-archive evidence for the finding above. |
| 236 | Insulin for type 1 diabetes | `www.nhs.uk/medicines/insulin/insulin-for-type-1-diabetes/` | The page separates pump and injection regimens. It distinguishes faster brands from typical premeal timing and puts regimen choice with the care team. |
| 237 | Insulin for type 2 diabetes | `www.nhs.uk/medicines/insulin/insulin-for-type-2-diabetes/` | The page separates basal-only, basal-plus-mealtime and premix options. The short-course examples and regimen decisions are scoped to type 2 diabetes. |
| 238 | Insulin for gestational diabetes | `www.nhs.uk/medicines/insulin/insulin-for-gestational-diabetes/` | The postpartum stopping language is scoped to gestational diabetes and the care team's advice. The type 1 article supplies distinct continued replacement context. |
| 239 | Side effects of rapid-acting insulin | `www.nhs.uk/medicines/insulin/rapid-acting-insulin/side-effects-of-rapid-acting-insulin/` | The UK severe-hypoglycaemia decision is jurisdiction-specific. The installed US injection monograph asks for immediate emergency treatment after administration. Product and referral context matter. |
| 240 | Side effects of short-acting insulin | `www.nhs.uk/medicines/insulin/short-acting-insulin/side-effects-of-short-acting-insulin/` | The same UK escalation decision is present. The US injection and nasal monographs distinguish immediate escalation from rescue-device repeat timing. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 NHS pages. The offline scanner compared them with 234 eligible installed full-text sources. It produced 54 medication leads and zero strict matched disagreements. Direct review found the meal-timing conflict. The generic lexicon has limited coverage of brand-specific timing and dispensing or rescue devices. The Python suite passed 81 cases with four live-kit skips.
- **Correctness checked.** Reopened the matched NHS and MedlinePlus pages, checked exact decoded quotes and line numbers, and validated the 20 new canonical paths and 43 unique JSON paths. The holdout was excluded. Device retrieval and app ingestion were outside scope.
