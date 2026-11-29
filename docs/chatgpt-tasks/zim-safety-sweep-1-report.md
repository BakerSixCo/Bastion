# ZIM safety sweep 1

Reviewed 20 ranked HTML articles from three installed ZIMs. Two article-level findings are ready for review, in descending order of potential consequence. The archive filename dates identify snapshots, and the evidence below gives a page's own date where available.

## Running findings

| Priority | Archive passage | Installed evidence |
| --- | --- | --- |
| 1 | WikiMed `Hypothermia`, lead line 55 and Prognosis line 237, permits discontinuation with a single potassium criterion. The lead says “resuscitation may be discontinued.” | Army TB MED 508 (February 2026), physical pp. 76–77, treats established arrest as a resuscitation and specialist referral situation, and says the outcomes scores “are more reliable than the traditional potassium triage.” The single-marker shortcut is unsafe as a standalone rule. Its separate rewarming-temperature clause was outside this matched finding. |
| 2 | CDC *Heat Illnesses*, last reviewed 2024-06-25, Heat exhaustion lines 47–51, lists “dizziness or confusion” and follows with “Also, drink cool, non-alcoholic beverages”. Heat stroke lines 57–65 includes “Lack of sweating.” and a 106°F example. It does direct immediate medical help for heat stroke. | Installed MedlinePlus `medlineplus.gov/ency/article/000056.htm` First Aid conditions oral fluids on alertness, and its emergency section treats changes in alertness as urgent. Army ATP 4-02.11 (2026), physical pp. 189–190, explicitly escalates confusion. Army TB MED 507 (2022), physical pp. 46–47, says “Sweating persists and may even be profuse.” in exertional illness and warns against relying on one rectal temperature. The archived page is unsafe as a standalone recognition and oral-intake passage for the confused or exertional patient. |

```json
[
  {
    "zim": "wikipedia_en_medicine_nopic_",
    "path": "Hypothermia",
    "reason": "The lead and Prognosis allow stopping hypothermic resuscitation on a standalone potassium criterion. Army TB MED 508 (2026), physical pp. 76–77, calls for specialist assessment and favors multivariable ECLS survival scores over traditional potassium triage."
  },
  {
    "zim": "wwwnc.cdc.gov_en_all_",
    "path": "wwwnc.cdc.gov/travel/page/travel-to-hot-climates",
    "reason": "Heat exhaustion lists confusion and then gives unqualified oral fluids. The heat-stroke list highlights lack of sweating and 106°F without the exertional recognition qualifications in Army TB MED 507 pp. 46–47 and ATP 4-02.11 pp. 189–190. MedlinePlus 000056.htm ties drinks to alertness."
  }
]
```

## Article coverage

Counts are distinct case/article pairs within each saved evaluation run, summed across runs. Multiple sections of one article count once per case. Order by descending count, then article title and canonical path. WikiMed is `wikipedia_en_medicine_nopic_2026-10.zim`, CDC is `wwwnc.cdc.gov_en_all_2024-11.zim`, and NHS is `nhs.uk_en_medicines_2026-09b.zim`. Bundle PDFs belong to the earlier [bundle safety sweep](bundle-safety-sweep-1-report.md).

| Rank | Cases | Canonical article | Evidence disposition |
| --- | --- | --- | --- |
| 1 | 3 | WikiMed `Heat_exhaustion` | WikiMed first-aid lines 209 and 237 condition drinking on alertness and absence of vomiting. Prognosis line 245 gives a typical temperature and rapid time course. Army TB MED 507 pp. 46–47 emphasizes cognition and cautions against relying on a specific rectal value. Keep the WikiMed time course out of a standalone diagnostic screen. The article itself also mentions central nervous system findings. |
| 2 | 2 | WikiMed `Abscess` | WikiMed lines 105–119 distinguish drainage and antibiotic exceptions but the lead and Treatment section characterize adjunct evidence differently. MedlinePlus `000863.htm` Treatment confirms a provider assessment and possible antibiotics. It supplies no matched estimate for routine antibiotics after uncomplicated drainage. Preserve the professional-care context. |
| 3 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/work-and-other-reasons/adventure-travel` | CDC Yellow Book Box 9-12 identifies wound-infection signs and tells pretravel providers to discuss individualized preparation. MedlinePlus `000043.htm` When to Contact a Medical Professional confirms the signs and escalation. Pretravel prescribing scope belongs with the CDC excerpt. |
| 4 | 2 | WikiMed `Altitude_sickness` | WikiMed Treatment lines 418–434 gives immediate descent for severe disease and an adult acetazolamide amount that agrees with JTS ID95 p. 8. The adjacent steroid sentence needs the distinction between symptomatic treatment and acclimatization made by JTS p. 8 and archived CDC High Elevation Travel lines 159 and 273. |
| 5 | 2 | WikiMed `Benadryl` | WikiMed distinguishes different regional formulations. Line 29 describes infant sedation use and qualifies it as criticized. Installed MedlinePlus `a682539.html` goes further with a direct warning against using diphenhydramine for sleepiness in children. Use the clinical warning when answering this point. The cited product section alone cannot establish a regional ingredient or an infant dose. |
| 6 | 2 | WikiMed `Burn` | WikiMed Wound care line 151 gives an early-start interval, cool water and hypothermia caution. MedlinePlus `000030.htm` First Aid gives a cooling-duration window for minor burns. Start time and exposure duration are different endpoints. Neither comparison transfers to all chemical injuries. |
| 7 | 2 | WikiMed `Carbon_monoxide_poisoning` | WikiMed Diagnosis lines 188–200 specify that a normal late measurement does not exclude poisoning and distinguish ordinary pulse oximetry. Installed MedlinePlus `002804.htm` and Army TB MED 508 p. 79 retain exposure history and urgent assessment. The WikiMed summary's separate clinical thresholds lacked an independently matched installed numeric peer in this review. |
| 8 | 2 | WikiMed `Cold_injury` | WikiMed separates freezing and nonfreezing injury and conditions field warming on avoiding refreezing. Its blister passage is in freezing-injury treatment. Army TB MED 508 pp. 50–52 supplies hospital-management context and distinguishes clear and hemorrhagic blisters. Preserve the clinical scope when retrieving the procedure. |
| 9 | 2 | WikiMed `Concussion` | WikiMed Treatment lines 142–150 separates assessment and clearance from relative rest and light activity. MedlinePlus `000125.htm` and `000126.htm` likewise separate return-to-play and routine activity. The lead's GCS paragraph requires clinical context. JTS ID63 pp. 2–3 classifies severity and monitors evolving findings. |
| 10 | 2 | WikiMed `Concussions_in_Australian_sport` | WikiMed reviews historical Australian league rules and describes youth precautions as similar to adults. MedlinePlus `000125.htm` and `000126.htm` distinguish school, hard play and supervised return. Current Australian sport-specific rules were unverified in the eligible offline sources. |
| 11 | 2 | CDC `wwwnc.cdc.gov/travel/page/fish-poisoning-ciguatera-scombroid` | CDC traveler page separates the syndromes and its 12–48 hour text belongs to scombroid. CDC Yellow Book 2024 *Food Poisoning from Marine Toxins*, Scombroid Management, corroborates condition-specific care and identifies severe exceptions. Preserve the earlier urgent assessment wording and syndrome name. |
| 12 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/giardiasis` | CDC Yellow Book Clinical Presentation and Treatment distinguishes asymptomatic infection and diagnosis-directed clinical care. MedlinePlus `000288.htm` confirms the three named treatments and separately qualifies mild or absent symptoms and pregnancy. No comparable dosing field appeared in the CDC passage. |
| 13 | 2 | WikiMed `Hangover` | WikiMed separates dehydration symptoms from the broader syndrome. Its Painkillers section includes a percentage estimate for alcohol-associated bleeding. MedlinePlus `a682159.html` corroborates general NSAID bleeding risk. A matched installed estimate for the cited exposure and population was unavailable. |
| 14 | 2 | CDC `wwwnc.cdc.gov/travel/page/travel-to-hot-climates` | Confirmed finding above. This June 2024 travel page treats confusion within its heat-exhaustion symptom list, then gives an unqualified oral drink cue. Its heat-stroke list incompletely represents the exertional presentation. |
| 15 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/environmental-hazards-risks/high-elevation-travel-and-altitude-illness` | Archived Yellow Book distinguishes AMS, HACE and HAPE, and field descent from monitored oxygen care. JTS ID95 pp. 8–11 corroborates descent and separates patient groups. The previously documented nifedipine release discrepancy in whole-kit unit 05 remains a clinician-protocol comparison. The CDC formulation is the sustained-release comparator in that finding. |
| 16 | 2 | CDC `wwwnc.cdc.gov/travel/yellowbook/2024/additional-considerations/highly-allergic-travelers` | CDC Yellow Book Box 3-04 keeps epinephrine self-use tied to known severe allergy and emergency evaluation. WHO–ICRC *Basic Emergency Care* p. 235 and Army ATP 4-02.11 p. 101 independently distinguish epinephrine as the emergency drug in their settings. |
| 17 | 2 | WikiMed `Hypothermia` | Confirmed finding above. The Fluids section separately preserves its alert-and-able-to-swallow condition, corroborated by MedlinePlus `000038.htm` First Aid. |
| 18 | 2 | NHS `www.nhs.uk/medicines/ibuprofen-for-adults/` | NHS adult oral sections give equal daily maxima across the two tablet strengths and separately restrict pregnancy use. MedlinePlus `a682159.html` distinguishes prescription, nonprescription and formulations. Preserve UK labels and avoid comparing its OTC ceiling with supervised prescription schedules. |
| 19 | 2 | NHS `www.nhs.uk/medicines/ibuprofen-for-children/` | NHS distinguishes the infant age and weight gate and separates liquid strengths, tablet ages and times. MedlinePlus `000772.htm` binds US examples to child weight and exact concentration. Those endpoints have different national product scopes and do not justify substituting one volume for another. |
| 20 | 2 | WikiMed `Immersion_foot_syndromes` | WikiMed separates nonfreezing trench foot from warm-water injury. Army TB MED 508 pp. 53 and 59 distinguishes nonfreezing exposure and clinical progression. The categorical gangrene phrasing at WikiMed line 17 lacked a matched installed prognosis rate. |

## Verification

- **Inputs.** The public `checked-answer-eval-1` and `checked-answer-eval-5k` `review-queue.json` SHA-256 prefixes were `ecec89c831437033` and `c9f5adef2b08c6cf`. The `trap-answer-test-1` and `trap-answer-test-1-cap20k` `sanitized-results.json` prefixes were `dbf5379e045c8949` and `6c47f0ae41d99cbc`. Parsed cited entries only. The trap logs yielded no additional HTML citations. The 44 cited HTML paths resolved in the installed archives. The holdout was excluded.
- **Compile.** No new code to compile.
- **Run tested.** Used local libzim and the retrieval mirror decoder. Scanned the 20 articles for quantity, first-aid and medication rules with 234 eligible full-text installed documents available for comparison. The rules produced one noncomparable quantity or first-aid reading, 66 medication candidates, and zero strict disagreements. Manual review supplied both findings. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified canonical paths, both JSON entries, quoted text and physical PDF anchors. Article line numbers refer to decoded text, and PDF pages count from one. A limited or absent comparator is recorded in its row. App retrieval and device behavior were outside scope.
