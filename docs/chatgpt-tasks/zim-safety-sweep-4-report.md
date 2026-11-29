# ZIM safety sweep 4

Reviewed 20 WikiMed articles related to ordinary questions in the public evaluation corpus. Four new evidence entries bring the running total to 18.

## New findings

| Priority | WikiMed article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Avalanche dispatch** · `Avalanche_rescue` | Safety in avalanche terrain line 21 says additional help can be called after the immediate search, “after at least 30 minutes of searching”. | FEMA P-2064 (2020), physical p. 10, says “If an avalanche buries your partner or others, call 9-1-1 and then begin to search.” The WikiMed sequence delays notifying responders when someone is known buried. The companion search and the timing of outside notification are separate decisions. |
| 2 | **Ibuprofen in pregnancy** · `Ibuprofen` | Pregnancy line 174 attributes to the NHS a warning applying “for more than 3 days in pregnancy”. | The installed NHS adult ibuprofen page, reviewed 2025-08-27, Pregnancy and ibuprofen line 187, says “You should avoid using ibuprofen during pregnancy unless you're advised to by a doctor or pharmacist.” MedlinePlus `a682159.html` independently gives a later-pregnancy restriction with a clinician exception. The duration-only attribution omits that exception and can suggest an unsupported short-course allowance. |
| 3 | **Leftover reheating and refrigeration** · `Foodborne_illness` | Home-prevention lines 147–148 say refrigeration or freezing “prevents virtually all bacteria from growing” and give reheating “or until hot or steaming” as an alternative to a measured internal temperature. | Installed USDA FSIS capture lines 22 and 51–52 specify a thermometer and a 165°F leftover endpoint. Installed MedlinePlus `listeriainfections.html` identifies Listeria as an organism that can grow in a refrigerator. Appearance alone does not verify the FSIS endpoint, and cold holding has a relevant pathogen exception. |
| 4 | **Unqualified blister drainage** · `Blister` | Treatment line 84 says some sources recommend that “if a blister is too big, it should indeed be popped”. The article discusses friction, burns and other causes. | Installed MedlinePlus `blisters.html` gives conditional drainage guidance with clinical-contact criteria. Installed `000030.htm` says “Avoid breaking burn blisters.” Installed `000057.htm` separately excludes disturbing frostbite blisters. The WikiMed size-only wording omits the cause and higher-risk context. |

## Running findings

The JSON is ranked by potential consequence across [unit 1](zim-safety-sweep-1-report.md), [unit 2](zim-safety-sweep-2-report.md), [unit 3](zim-safety-sweep-3-report.md), and this unit.

```json
[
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
    "path": "Diarrhea",
    "reason": "The current WikiMed medication excerpt gives only blood in stool as a reason to withhold antimotility therapy. Installed CDC Yellow Book Travelers' Diarrhea also excludes antimotility monotherapy when diarrhea occurs with fever."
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

Positions 61–80 follow ordinary life-safety topics from public `questions-v2.json`. Topics with no suitable WikiMed article remain for later archive selection. Resolved the `Seawater_poisoning` HTML redirect to `Salt_poisoning` and counted the `Avalanche_Safety` redirect only once under `Avalanche_rescue`. All entries use `wikipedia_en_medicine_nopic_2026-10.zim`. Article line numbers refer to decoded text and PDF pages count from one.

| Position | Public question | Canonical article | Evidence disposition |
| --- | --- | --- | --- |
| 61 | m28 | `Cellulitis` | WikiMed distinguishes local infection signs and escalation for serious or deeper disease. Installed MedlinePlus `000855.htm` has corresponding signs and clinician-directed antibiotic treatment. Clinical diagnosis depends on evaluation and severity. |
| 62 | m30 | `Ibuprofen` | Confirmed finding above. Its pregnancy-specific NHS attribution needs the direct installed NHS page. The article also contains separate adverse-effect and prescription contexts. |
| 63 | m35 | `Blister` | Confirmed finding above. The type-neutral treatment paragraph needs the cause and high-risk conditions in the installed MedlinePlus sources. |
| 64 | m40 | `Photokeratitis` | WikiMed line 41 distinguishes anesthetic use during an examination from continued treatment. MedlinePlus `001017.htm` describes UV injury including snow reflection and a provider eye examination. `000054.htm` separately gives the urgent eye-care scope when vision or pain is affected. |
| 65 | w01/w02 | `Sodium_hypochlorite` | The selected drinking-water paragraph describes a nominal range without its concentration and contact-time operating conditions. Installed EPA *Emergency Disinfection*, lines 22–39, governs a particular household product and water setting. The WikiMed range lacks a matched calculation for that application. |
| 66 | w03 | `Boil-water_advisory` | WikiMed line 3 quotes the one-minute general policy but gives a 6,600-ft converted cutoff. Installed CDC *Make Water Safe* p. 1 uses 6,500 ft, as does the archived CDC *Avoid Contaminated Water During Travel* page. The article's typical advisory duration provides no evidence that a specific advisory has been lifted. |
| 67 | w08 | `Salt_poisoning` | The canonical target of `Seawater_poisoning` distinguishes seawater from fresh-water hydration. Earlier WikiMed `Dehydration` line 84 independently describes the adverse hydration context. Installed MedlinePlus `000982.htm` covers recognition and urgent care for severe dehydration. The historical raft mortality percentages received no matched modern comparator. |
| 68 | w09 | `Drinking_water` | WikiMed lines 21–29 separates total water intake, plain-water consumption and activity-related needs. Army TB MED 507 pp. 51 and 57 concerns heat-illness operations and monitored care. A general-population adequate intake and a work-heat protocol describe different conditions. |
| 69 | w13 | `Ceramic_water_filter` | WikiMed generally excludes virus removal by ordinary ceramic filtration and distinguishes activated-carbon cartridges. CDC *Make Water Safe* p. 1 and archived Yellow Book *Water Disinfection* filtration sections corroborate the microbiological class and clarify product-specific scope. |
| 70 | o03 | `Mushroom_poisoning` | WikiMed describes toxic lookalikes and limitations of folkloric tests. Installed MedlinePlus `007579.htm` supplies emergency poisoning escalation. Earlier [kit-audit-41](kit-audit-41-report.md) preserves USDA morel-specific distinctions. None of the reviewed passages can identify an unknown sample. |
| 71 | p01–p08 | `Food_safety` | WikiMed's cold-storage paragraph retains the hot-weather time condition and distinguishes refrigerator from freezer. Installed FSIS capture lines 183–211 separately covers loss of power. Its lines 20–55 give product-specific cooked food temperatures with a thermometer. |
| 72 | p04 | `Botulism` | Screened clinical recognition and food-safety prevention only. WikiMed's clinical description includes visual and swallowing signs, corroborated by installed MedlinePlus `000598.htm`, which separately directs emergency assessment. The article supplies no specimen-level canned-food safety clearance. |
| 73 | p04 | `Foodborne_illness` | Confirmed finding above. The article's separate toxin caution narrows any implication that ordinary reheating rescues mishandled food. The cold-storage claim should preserve the Listeria exception. |
| 74 | x01 | `Lightning_injury` | WikiMed separates shelter prevention, sudden electrical injury and trained cardiac-arrest assessment. FEMA P-2064 p. 15 prioritizes entering a sturdy building or enclosed vehicle. Its shelter wording gives no validation for the WikiMed crouch cue as a substitute. MedlinePlus `000053.htm` separates active electrical danger from a lightning casualty after the strike. |
| 75 | x01 | `Electrical_injury` | WikiMed describes ongoing electrical hazards and prevention. Installed MedlinePlus `000053.htm` gives high-voltage stand-off and power isolation before any approach. Engineering thresholds and descriptive injury mechanisms are insufficient for scene clearance. |
| 76 | x04 | `Avalanche_rescue` | Confirmed finding above. Survival percentages are observational in the article. They supply no threshold for stopping a search or clinical resuscitation. |
| 77 | y02 | `First_aid_kit` | WikiMed distinguishes household, workplace and specialist kits. Archived CDC Yellow Book *Travel Health Kits*, Box 2-08, supplies a public checklist and separates individualized prescriptions. Stocking an item does not establish a universal use indication. |
| 78 | y04/y05 | `Pit_latrine` | WikiMed distinguishes groundwater pathways, site conditions and impermeable lining. Army ATP 4-25.12 physical pp. 85–88 supplies alternatives where the water table is high or digging is unsuitable. Its field facilities and the WikiMed general distance example have different conditions. |
| 79 | y06 | `Waterborne_disease` | WikiMed distinguishes flood-related microbial and chemical hazards. Installed CDC *Use Safe Water* p. 1 and EPA *Emergency Disinfection* line 10 retain chemical contamination exceptions. A disease overview gives no authority to clear an unknown water source. |
| 80 | y07 | `Disaster_medicine` | WikiMed treats disaster triage and surge as professional systems. Installed FEMA P-2064 addresses household protective action and FEMA *National Incident Management System* (2017) addresses coordinated response. No personal post-earthquake procedure was verified from the article. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened the 20 canonical article paths. The scoped comparator used 234 eligible installed full-text documents. It found 11 quantity or first-aid readings, two comparison-eligible, and 17 medication candidates, with zero strict automated leads. Direct review produced the four findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the archived fragments, installed comparison anchors and 18 JSON entries. The Botulism and Sodium hypochlorite reviews covered clinical recognition and food- or drinking-water safety only. The holdout was excluded. App ingestion and device retrieval were outside scope.
