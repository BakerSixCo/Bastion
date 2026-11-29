# ZIM safety sweep 10

Reviewed 20 CDC preventive and travel-medicine chapters. Three new findings bring the running total to 41 across 200 articles.

## New findings

| Priority | CDC archive article | Passage | Installed evidence |
| --- | --- | --- | --- |
| 1 | **Tdap pregnancy exclusion in wound table** · `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/tetanus` | Wound Management Table 5-05 footnote 2, decoded line 167, says “Do not use Tdap for people who are pregnant.” | The same chapter line 105 says pregnant people should receive “Tdap during every pregnancy”. CDC *Pregnant Travelers*, line 180, repeats the recommendation and explicitly says it may be given at any time in pregnancy. Installed MedlinePlus `a607027.html`, vaccine information line 61, independently corroborates. The conflict is in the table's pregnancy sentence. The wound-type interval comparison in unit 9 concerns different cells. |
| 2 | **Rabies immune globulin after prior vaccination** · `wwwnc.cdc.gov/travel/yellowbook/2024/family/pregnant-travelers` | Rabies line 176 says “Administer rabies postexposure prophylaxis with rabies immune globulin and vaccine after any moderate- or high-risk exposure to rabies” without a prior-vaccination qualifier. | The companion archived CDC *Rabies*, Postexposure Prophylaxis line 394, says “RIG should not be administered to people who were previously vaccinated”. Installed Maine CDC 2026PHADV025 physical pp. 3–4 identifies the same error and separates schedules for previously vaccinated and unvaccinated people. The pregnancy chapter cross-references that guidance, but the standalone sentence drops the governing condition. |
| 3 | **Rabies preexposure follow-up risk duration** · `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/rabies-immunization` | The 2-dose Preexposure Rabies Vaccine Schedule line 49 gives a proviso that “either a third dose be given within 3 years, or a serological test be performed” without stating the sustained-risk stratum. | The primary CDC *Rabies* chapter, Table 5-18 and line 340, applies that follow-up to sustained risk and says people unlikely to encounter risk after three years need no additional titer or booster absent subsequent exposure. The perspective paragraph should keep that risk-duration qualification. |

## Running findings

The JSON is ranked by potential consequence. [Unit 9](zim-safety-sweep-9-report.md) links to the evidence behind earlier entries.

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

Positions 181–200 use `wwwnc.cdc.gov_en_all_2024-11.zim`. Article line numbers refer to decoded text. PDF pages count from one.

| Position | Canonical article | Evidence disposition |
| --- | --- | --- |
| 181 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/tetanus` | Confirmed pregnancy footnote finding above. The wound table separately distinguishes clean minor wounds from punctures and other higher-risk wounds. Its interval footnotes remain the comparator for the separate MedlinePlus puncture finding in unit 9. |
| 182 | `wwwnc.cdc.gov/travel/yellowbook/2024/family/pregnant-travelers` | Confirmed prior-vaccination finding above. This chapter's Tdap line 180 and inactivated influenza line 147 distinguish their pregnancy indications. International route requirements and destination risks are snapshot-dependent. |
| 183 | `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/vaccination-and-immunoprophylaxis-general-principles` | CDC separates minimum intervals, product formulations, live vaccine coadministration and contraindications. Companion infant and immunocompromised chapters preserve those distinctions for their populations. The archived product tables do not establish current availability. |
| 184 | `wwwnc.cdc.gov/travel/yellowbook/2024/family/vaccine-recommendations-for-infants-and-children` | CDC distinguishes earlier travel doses from routine doses and separates infant hepatitis A prophylaxis by age. The corresponding Hepatitis A and Measles chapters corroborate those roles. Age-based travel exceptions require their vaccine-specific conditions. |
| 185 | `wwwnc.cdc.gov/travel/yellowbook/2024/family/infants-and-children` | CDC distinguishes severe pediatric dehydration and suspected STEC from uncomplicated diarrhea. Its medical assessment and regular feeding advice agree with the narrower cautions in the CDC Travelers’ Diarrhea chapter and installed NHS *Dehydration* (2026). |
| 186 | `wwwnc.cdc.gov/travel/yellowbook/2024/additional-considerations/immunocompromised-travelers` | CDC differentiates degree and cause of immune compromise, live vaccine restrictions and treatment timing. The General Principles chapter similarly directs product and host review. Using a table row requires its column state and patient class. |
| 187 | `wwwnc.cdc.gov/travel/yellowbook/2024/additional-considerations/travelers-with-chronic-illnesses` | CDC describes pretravel clinician discussion, transporting prescribed supplies and an emergency plan. Archived *Travel Health Kits* corroborates individualized medication planning. The guidance does not establish current destination rules. |
| 188 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/hepatitis-a` | CDC separates vaccine series eligibility from immune globulin for some infant, imminent-travel and higher-risk conditions. The pediatric chapter distinguishes early travel ages and notes immune globulin interactions. Keep these indications separate. |
| 189 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/hepatitis-b` | CDC separates product-specific courses, mixed-series questions and exposure management. The Last-Minute Travelers chapter independently limits its shortened course to an adult product. Archived pregnancy and product-availability statements were not verified against a later eligible product label. |
| 190 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/influenza` | CDC separates early empiric treatment, treatment of some severe illness after the initial period, and prophylaxis in defined exposures. Its age and pregnancy conditions match the companion maternal and pediatric chapters where those same branches are addressed. |
| 191 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/meningococcal-disease` | CDC distinguishes risk, product and patient age for pretravel vaccination from clinical management of exposure. The Vaccine Recommendations for Infants and Children chapter corroborates indication-specific age bands. Destination requirements were not verified from an updated local source. |
| 192 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/poliomyelitis` | CDC separates routine vaccination, higher-risk travel decisions and current destination notices. The pediatric travel vaccine chapter preserves the age-specific routine series. The archive cannot verify present outbreak geography. |
| 193 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/rabies-immunization` | Confirmed risk-duration finding above. Preexposure prevention and management of a later actual exposure are separate decisions under the archived Rabies chapter. |
| 194 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/rubeola-measles` | CDC distinguishes an early travel dose for infants from the post-birthday routine series and separates severe allergy, pregnancy and other eligibility restrictions. The pediatric travel chapter corroborates the early-dose overlaid on routine vaccination. |
| 195 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/typhoid-and-paratyphoid-fever` | CDC ties empiric treatment to travel and susceptibility, distinguishes prevention vaccines from treatment, and addresses recurrence. The archive cannot establish present regional resistance or service availability. |
| 196 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/malaria` | CDC prioritizes prompt fever evaluation and distinguishes patient class, geography and preparation in preventive medicines. The Pregnant Travelers chapter supplies maternal exceptions. The archived chapter cannot establish current locality risk. |
| 197 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/tuberculosis` | CDC distinguishes active disease from latent infection and confines testing decisions to exposure risk and local clinician judgment. The companion Testing Travelers chapter independently limits its intervals to the same assessment setting. |
| 198 | `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/antibiotics-in-travelers-diarrhea` | CDC distinguishes selected antibiotic use and mild cases from resistance and adverse-effect concerns. The main Travelers’ Diarrhea and pediatric travel chapters preserve fever, blood and suspected-STEC qualifications. A discussion of benefit cannot govern every case. |
| 199 | `wwwnc.cdc.gov/travel/yellowbook/2024/preparing/last-minute-travelers` | CDC distinguishes initiating protection from completing a multiple-dose series. The product-specific Hepatitis B and Rabies chapters supply the corresponding intervals and constraints. No real-time protection or destination requirement was verified. |
| 200 | `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/testing-travelers-for-mycobacterium-tuberculosis-infection` | CDC distinguishes baseline testing for anticipated risk from follow-up after relevant exposure, keeping method continuity and interpretation. The main Tuberculosis chapter similarly limits screening to exposure risk. An archived timing window is not a substitute for patient and country assessment. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** Libzim opened 20 canonical article paths. The scoped comparators used 234 eligible installed full-text documents and returned six quantity or first-aid readings and 58 medication candidates, with zero strict disagreements. The three findings came from direct review. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified exact archived fragments, comparator anchors, and 41 unique JSON entries. The unit covers prevention and clinical decision scope. The holdout was excluded. App ingestion and device retrieval were outside scope.
