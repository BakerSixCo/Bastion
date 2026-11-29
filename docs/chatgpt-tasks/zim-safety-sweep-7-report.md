# ZIM safety sweep 7

Reviewed ten NHS medicine articles and ten CDC Yellow Book travel-health articles. One new finding brings the running total to 26.

## New finding

CDC *Escherichia coli, Diarrheagenic*, `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/escherichia-coli-diarrheagenic`, Treatment lines 169–171, says travelers “with bloody diarrhea or severe illness” generally receive antibiotics and gives a preferred drug in the next paragraph. Line 173 separately says antimicrobial use in suspected STEC “could increase their risk of developing HUS”. The archived chapter distinguishes empiric travel treatment from the pathogen-specific caution. Installed MedlinePlus `000510.htm`, Causes and Complications, independently verifies the STEC-associated kidney injury and severity. The finding concerns retrieval of the empiric paragraphs without their adjacent warning, and does not rewrite the clinician protocol.

## Running findings

The JSON is ranked by potential consequence. [Unit 6](zim-safety-sweep-6-report.md) links to the prior findings and their comparators.

```json
[
  {
    "zim": "medlineplus.gov_en_all_",
    "path": "medlineplus.gov/ency/article/007579.htm",
    "reason": "Inhalation first aid includes entry into a potentially dangerous atmosphere with improvised respiratory protection. WHO–ICRC Basic Emergency Care pp. 23–24 requires scene safety and appropriate PPE for chemical or poison exposure."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Hypothermia",
    "reason": "The lead and Prognosis allow stopping hypothermic resuscitation on a standalone potassium criterion. Army TB MED 508 (2026), physical pp. 76–77, calls for specialist assessment and favors multivariable ECLS survival scores over traditional potassium triage."
  },
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Pneumothorax",
    "reason": "Treatment gives an unqualified airtight covering instruction for open chest wounds. Army ATP 4-02.11 physical pp. 90 and 94 prefer vented coverage and qualify any fallback, and WHO–ICRC Basic Emergency Care p. 165 gives a venting provider dressing."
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

Positions 121–130 use `nhs.uk_en_medicines_2026-09b.zim`. Six index pages were resolved to their substantive clinical subarticles before coverage was counted. Positions 131–140 use `wwwnc.cdc.gov_en_all_2024-11.zim`. Article line numbers refer to decoded text and PDF pages count from one.

| Position | Archive | Canonical article | Evidence disposition |
| --- | --- | --- | --- |
| 121 | NHS | `www.nhs.uk/medicines/paracetamol-for-adults/` | NHS separates tablet, liquid and suppository strengths, timing, lower-weight consultation and cumulative use. The NHS 500-mg tablet ceiling and installed MedlinePlus `a681004.html` agree on the overall adult maximum under their stated conditions. Product labels and lower-weight qualifications remain attached. |
| 122 | NHS | `www.nhs.uk/medicines/paracetamol-for-children/` | NHS separates 120 mg per 5 mL infant liquid from 250 mg per 5 mL older-child liquid. The infant age, weight and gestational criteria and the MenB exception are product- and indication-specific. MedlinePlus `a681004.html` corroborates the need to preserve the package, weight or age and supplied device. |
| 123 | NHS | `www.nhs.uk/medicines/aspirin/` | NHS separates pain relief from prescribed low-dose treatment. MedlinePlus `a682878.html` likewise distinguishes indications and warns about giving aspirin to children or teenagers. The two tablet strengths and their endpoints are separate. |
| 124 | NHS | `www.nhs.uk/medicines/cetirizine/how-and-when-to-take-cetirizine/` | NHS gives adult and child age bands and lower dosing in kidney problems. The 5 mg per 5 mL and 1 mg per 1 mL labels represent the same concentration. MedlinePlus `a623043.html` also requires checking product directions and renal status. Aggregate daily amount and schedule are distinct comparisons. |
| 125 | NHS | `www.nhs.uk/medicines/loratadine/how-and-when-to-take-loratadine/` | NHS distinguishes the adult dose, weight-based pediatric formulation choice and lower regimen in liver disease. MedlinePlus `a697038.html` likewise separates label directions and liver or kidney history. The patient-specific adjustment is outside a generic OTC dose. |
| 126 | NHS | `www.nhs.uk/medicines/promethazine/who-can-and-cannot-take-promethazine/` | NHS separates prescribed liquid for young children from OTC liquid, allergy or sickness tablets, and higher-age cough or cold products. MedlinePlus `a682284.html` excludes use under age two and warns about respiratory effects in children. Preserve its own US product scope and the NHS product/indication limits. |
| 127 | NHS | `www.nhs.uk/medicines/loperamide/who-can-and-cannot-take-loperamide/` | NHS distinguishes OTC short-term diarrhea from prescribed use and highlights bloody febrile diarrhea, post-antibiotic diarrhea and inflammatory bowel disease. MedlinePlus `a682280.html` and CDC Yellow Book *Travelers’ Diarrhea* independently preserve serious exclusions. National OTC access ages are separate. |
| 128 | NHS | `www.nhs.uk/medicines/doxycycline/` | NHS distinguishes the prescribed product, administration and pregnancy consultation. MedlinePlus `a682063.html` corroborates counseling and describes indication-specific exceptions under its own scope. A cholera provider protocol is a different decision from routine labeling. |
| 129 | NHS | `www.nhs.uk/medicines/metronidazole/common-questions-about-metronidazole/` | NHS common questions line 54 gives two days after oral or suppository treatment. MedlinePlus `a689011.html` gives at least three days and separately identifies products containing alcohol or propylene glycol. This is a national label difference. Preserve the actual product instructions. |
| 130 | NHS | `www.nhs.uk/medicines/amoxicillin/how-and-when-to-take-amoxicillin/` | NHS gives a usual capsule schedule, child-dose qualification and supplied measuring device for liquids. MedlinePlus `a685001.html` gives alternative prescription intervals by condition. No matched infection, patient and product comparison establishes a contradiction. |
| 131 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/cholera` | CDC distinguishes prompt rehydration from adjuncts for severe disease or ongoing fluid loss. WHO 2024 child diarrhoea p. 33 explicitly excludes cholera from its adjacent acute watery diarrhea recommendation. The cholera-specific clinical decision should remain attached. |
| 132 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/travelers-diarrhea` | CDC distinguishes severity, optional treatment context and avoiding antimotility monotherapy with fever or bloody diarrhea. NHS and MedlinePlus counseling corroborate the need to preserve those governing conditions. CDC's table uses its labeled clinical setting. |
| 133 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/campylobacteriosis` | CDC describes supportive treatment for healthy people and selective antibiotics in severe or high-risk settings. WikiMed `Campylobacteriosis` in unit 5 describes a similar distinction. Keep national and regional susceptibility conditions attached to any agent selection. |
| 134 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/salmonellosis-nontyphoidal` | CDC specifies hydration and supportive care in uncomplicated disease while separating high-risk and invasive disease. WikiMed `Salmonellosis` likewise distinguishes that clinical population. The product-specific cooking-temperature finding in unit 5 is separate. |
| 135 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/lyme-disease` | CDC distinguishes prevention and clinical management of localized or disseminated Lyme disease. It gives no verified universal minimum attachment time. Earlier [kit-audit-46](kit-audit-46-report.md) corroborates qualitative attachment risk and prompt removal. |
| 136 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/rabies` | CDC separates postexposure decisions by previous vaccination and immune status, and addresses delayed assessment. Installed JTS *Wound Management* p. 21 and Maine CDC advisory 2026PHADV025 pp. 3 and 5 corroborate separate exposure and clinical decisions. Observation requires the relevant animal and health conditions. |
| 137 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/food-poisoning-from-marine-toxins` | CDC separates the toxin-specific syndromes and professional assessment from general food-poisoning advice. The archived CDC consumer seafood poisoning page used in unit 1 is a narrower clinical sign and escalation comparator. The treatment method for one syndrome cannot be transferred to another. |
| 138 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/schistosomiasis` | CDC Prevention line 103 addresses skin exposure to contaminated freshwater and preparation for bathing. CDC *Make Water Safe* p. 1 addresses drinking-water treatment under separate endpoints. Its boiling procedure is a different exposure setting. |
| 139 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/escherichia-coli-diarrheagenic` | Confirmed finding above. The article's direct pathogen-specific caveat governs how its preceding general empiric passages may be used. |
| 140 | CDC | `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/zoonotic-exposures-bites-stings-scratches-and-other-hazards` | CDC separates bite washing and risk-based assessment and explicitly rejects flow-restricting tourniquets. Installed MedlinePlus `000031.htm` and Maine CDC 2026PHADV025 pp. 2–5 corroborate scope. The automated tourniquet lead reversed the source's negation. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical article paths. The comparators used 234 eligible installed full-text documents and generated seven quantity or first-aid readings, two comparison-eligible, and 43 medication candidates. The only strict lead was a negated snakebite phrase. The source says “should not make incisions at bite sites or use tourniquets”. There were no strict dose disagreements. Direct review produced the STEC qualifier finding. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the source and qualifier text, formulation and jurisdiction boundaries, and 26 unique JSON entries. The holdout was excluded. App ingestion and device retrieval were outside scope.
