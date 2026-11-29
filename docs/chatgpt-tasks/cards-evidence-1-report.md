# Draft card evidence review

Reviewed the 55 draft cards at origin `f06fc0d` against the installed sources available for the same population, responder role, setting, exposure, equipment and condition. The most recent matched source is identified in the per-card ledger. Sources that address a different setting still appear where they explain a scope issue. This is evidence for the owner’s review. Only this report changes.

## Findings with the largest consequences

- **Airway and arrest.** `choking-adult` A8–A10 and C1 carry older unresponsive-choking procedures and a lay pulse gate that can delay CPR. `cpr-adult` A10 omits the advanced-airway condition for its simultaneous-rescuer option. `drowning-rescue-care` A4 and C1 combine cold-injury assessment with a drowning resuscitation sequence whose ordering was not confirmed in the matched sources. Three cards refer to HHS pages removed from the installed trim.
- **Unsafe scenes and enclosures.** `burn-first-aid` A5 gives generalized energized-scene handling beyond the public electrical-injury source. `snow-cave` W7 makes a cooking exception inside a shelter that conflicts with FEMA’s outdoor-use scope. The shelter-heating instruction in `lost-what-to-do` A8 has a related setting limitation.
- **Emergency drinking water.** `water-bleach-dose` A4 and C1 preserve different EPA and CDC amounts under an overlapping household concentration and volume. `water-boil-time` A4 and C1 carry an inconsistent EPA altitude conversion. The newer EPA FAQ and installed CDC emergency handout agree within their own scopes. The ledger keeps the two water conflicts separate.
- **Care escalation.** `animal-bite-first-aid` A4 transfers a wound-cleaning instruction to mucous membranes, and A8 reduces rabies assessment to vaccination documentation. `diarrhea-field-care` A7 and W5 and `oral-rehydration-solution` W5 retain older timing or triage language. `heat-stroke-signs-treatment` A11 takes the monitored hospital stopping endpoint into general field care.
- **Further source changes.** `emergency-food-supply` A8 treats date marking as a general discard condition. `lightning-safety` A2 and C1 assert a corpus gap even though the installed NOAA and NWCG sources cover distinct public and occupational scopes. `heat-exhaustion-treatment` A8 gives a fixed recovery expectation the current comparison does not establish.

## Coverage and verification

| Reviewed unit | Count |
| --- | ---: |
| Answer items | 611 |
| Warning items | 216 |
| Conflict items | 46 |
| Total field items | 873 |
| Attached quote records | 1,029 |
| Question strings inventoried | 583 |

- **Field dispositions.** 391 supported, 240 scope, 164 protected, 52 unresolved, 16 stale and 10 mismatch. One disposition per item reflects the material finding in that item. Several related claims can share an item. The question strings are prompts and were excluded from claim adjudication.
- **Quote provenance.** 615 bounded source-text matches after Unicode and whitespace normalization, 5 after additional line-wrap or compatibility normalization, 22 cache-only leads, 68 unresolved text matches, 314 protected-source records and 5 card quotation records outside scope. Matching was within a physical PDF page or a line for text references. A bounded text match establishes provenance only. An unresolved match can reflect paraphrase, extraction or an excerpt spanning pages or lines. The audit does not infer that those quotes are fabricated or stale.
- **HHS delivery check.** `HHS-Ships-Medicine-Chest-2003-kit-trim.pdf` retains original physical pp. 1–263 and 268–410. Four records match source text on removed original pp. 265–266. A fifth, `cpr-adult` Q22, matches the cache at original p. 266 and aligns with two long spans on that page, although PDFium did not reproduce the complete wording. All five have no delivered-text match. The ledger retains Q22’s cache-only disposition separately.
- **Earlier sweep.** 81 quotes match a physical page or text line shared with a candidate from `safety-sweep-all-blocks.json`. A shared locator flags a review lead. It does not establish that the specific quote is defective or that the candidate has been adopted. Original-file and delivered-trim locators are stated independently.
- **Scope.** Protected procedural material and owner-gated source bodies were excluded from evidence extraction. Those indices have metadata-only dispositions. Public risk statements on mixed cards were compared where they could be evaluated separately. Clinical, occupational and public scope must be reviewed before using the corresponding field-level findings. The installed corpus can leave a valid instruction unresolved when no matched source was available.
- **Tested, coverage.** Python verified all 55 local card objects equal their origin Git blobs, each of the 873 one-based field indices appears exactly once, and all 1,029 indexed quotes declare the same source filename as the pinned card. It checked the six provenance counts and the SHA-256 of the frozen provenance run. Review judgments were checked against the named sources and remain evidence for approval.
- **Tested, regressions.** `python -I -m unittest discover -s tools/safety-audit` ran 85 cases with 81 passing and four live-kit fixtures skipped under current access. No app code was compiled, no app or device run was performed and no installed or runtime behavior was tested.

### Reading the ledger

A, W, C and Q are one-based positions in `answer`, `warnings`, `conflict` and `quotes`. A single conflict string is C1. All PDF references use physical page numbers unless a different numbering system is named. **Mismatch** means the material statement conflicts with a matched comparator. **Stale** means newer installed evidence supersedes a statement or invalidates a source-coverage claim. **Scope** means a condition, population, authority or responder role limits applicability. **Unresolved** means the required evidence is missing or ambiguous. **Protected** means review is limited to metadata under lane or source boundaries. **Supported** means the matched evidence supports the item in the reviewed conditions.

## Evidence by card

### altitude-illness-treatment

**Items.** 1 stale, 4 scope, 2 unresolved, 8 supported.
**Quote provenance.** 19 total, 18 bounded source text, 1 unresolved text.

- Unresolved text at Q19.
- Sweep candidate location overlaps at Q18 (JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf p. 10), Q5–Q6 (JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf p. 11), Q2, Q9 (JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf p. 7).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A3 | supported | JTS Altitude Emergencies 2024 physical pp. 8–11 and CDC Yellow Book 2024 High Elevation Travel chapter Treatment sections support stopping ascent and descent for worsening AMS, emergency action for neurologic signs or breathlessness at rest, and minimizing exertion in suspected HAPE. Terrain and evacuation safety govern how descent occurs. |
| A4 | scope | JTS physical pp. 9 and 11 supports immediate field evacuation for HACE or suspected HAPE with concerning symptoms. CDC Yellow Book 2024 High Elevation Travel, HAPE treatment, distinguishes selected mild HAPE with oxygen and reliable medical monitoring in place. |
| A5 | supported | JTS physical pp. 9 and 11 and CDC High Elevation Travel HACE/HAPE treatment distinguish available oxygen and supportive care from delaying necessary descent or evacuation. |
| A6–A7 | unresolved | JTS physical pp. 8–11 and CDC High Elevation Travel support rest and reduced exertion. These sections did not independently establish the separate cold and anxiety disease-worsening assertions as worded or their relative management priority. |
| A8 | supported | JTS physical p. 8 permits 1–2 days of observation and symptomatic care at the same altitude for stable, isolated mild AMS. CDC High Elevation Travel, AMS treatment, requires descent for worsening symptoms. |
| A9 | scope | JTS physical pp. 6–8 supports normal hydration and avoiding forced excess. Oral hydration applies to an alert person able to swallow, and should not be extrapolated to altered HACE or severe respiratory distress. |
| A10–A11 | scope | JTS physical p. 8 gives 300–1000 m as typical AMS symptom relief after descent and a 500 m/day sleeping-elevation ascent limit after resolution. CDC High Elevation Travel distinguishes AMS progression and medical recovery after HACE or HAPE. The values are contextual, with no universal descent endpoint or resumption rule for severe illness. |
| A12 | supported | JTS physical pp. 8–11 and CDC High Elevation Travel Treatment organize medications by syndrome, contraindication, and care setting. |
| W1–W2 | supported | JTS physical pp. 7, 9–11 and CDC High Elevation Travel describe potentially fatal HACE/HAPE and AMS progressing to HACE. |
| C1 | stale | The installed CDC Yellow Book 2024 High Elevation Travel HAPE treatment explicitly provides a monitored mild-HAPE exception. JTS physical pp. 6–8 places normal hydration in prevention or isolated AMS, with no basis for giving oral fluids to every severe patient. |

Physical pages are one-based. High Elevation Travel is the chapter in the installed CDC Yellow Book 2024 snapshot. Medication instructions and early symptom thresholds depend on specific syndromes.

### altitude-sickness-recognition

**Items.** 4 scope, 6 supported.
**Quote provenance.** 17 total, 16 bounded source text, 1 unresolved text.

- Unresolved text at Q1.
- Sweep candidate location overlaps at Q8, Q11 (JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf p. 10), Q2–Q3, Q16 (JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf p. 7).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | scope | JTS Altitude Emergencies 2024 physical p. 4 and CDC Yellow Book 2024 High Elevation Travel establish approximately 2500 m or 8200 ft as a usual risk threshold. Both discuss cases below it. It is an approximate population-risk cue with no exclusion value below that threshold. |
| A2 | supported | JTS physical p. 7 gives a 1–6 h to 48 h onset range in context. CDC High Elevation Travel AMS gives a typical 2–12 h onset. The reporting frames differ and do not make either interval exclusionary. |
| A3 | supported | JTS physical p. 9 and CDC High Elevation Travel HACE identify ataxia or altered mental status as urgent red flags. |
| A4 | scope | JTS physical p. 10 lists reduced effort tolerance and dyspnea, including dyspnea at rest. CDC High Elevation Travel HAPE distinguishes early disproportionate exertional breathlessness from dyspnea at rest after progression. Calling dyspnea at rest an early symptom generalizes the stage. |
| A5 | supported | JTS physical p. 10 reports up to half without preceding AMS or HACE and a typical second night. These are conditional field observations, with no exclusion value outside the pattern. |
| A6 | supported | JTS physical pp. 7 and 9 presents alternative diagnoses for AMS and HACE, including dehydration, intoxication and carbon monoxide exposure. CDC High Elevation Travel Differential diagnosis also lists non-altitude illnesses and distinguishes focal neurologic signs. |
| W1 | scope | JTS physical p. 10 describes rapid untreated progression over 6–12 h and pp. 9–11 address evacuation. CDC High Elevation Travel HAPE treatment preserves a selected mild-HAPE exception under oxygen and reliable medical monitoring. |
| W2–W3 | supported | JTS physical pp. 7–11 and CDC High Elevation Travel describe AMS progression and descent for worsening or severe cases. |
| C1 | scope | JTS physical pp. 4 and 7 and CDC High Elevation Travel describe approximate population risk, distinct onset windows and overlapping differentials. A short time window or the usual elevation cannot exclude either illness or other diagnoses. |

Frequency and timing are reported context, without universal diagnostic use.

### anaphylaxis-recognition-treatment

**Items.** 1 stale, 4 scope, 6 supported.
**Quote provenance.** 14 total, 11 bounded source text, 1 cache only, 2 unresolved text.

- Cache only at Q10.
- Unresolved text at Q3–Q4.
- Sweep candidate location overlaps at Q1–Q2, Q5–Q7, Q12 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 102).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | supported | MedlinePlus Medical Encyclopedia Anaphylaxis 000844.htm, Symptoms and First Aid, supports systemic skin, respiratory and circulatory signs and prompt emergency activation. |
| A3–A4 | supported | MedlinePlus 000844.htm First Aid supports use of available emergency allergy medicine for the patient and removing an ongoing allergen when feasible. Route and product depend on the prescribed emergency plan and training. |
| A5 | scope | MedlinePlus 000844.htm First Aid ties positioning to breathing, shock and injury. WHO/ICRC Basic Emergency Care 2018 Airway chapter is clinician training. Altered consciousness, breathing compromise and possible injury need distinct positioning and resuscitation decisions. |
| A6 | scope | Army ATP 4-02.11 2026 anaphylaxis paras. 7-34–7-36 gives the cited field repeat interval. Product instructions and emergency plan govern lay repeat use, and other clinical protocols use an interval range. The interval and brand context cannot be generalized to every patient or device. |
| A7 | supported | MedlinePlus 000844.htm First Aid and CPR adult 000013.htm support resuscitation if indicated by responsiveness and normal breathing, with professional and bystander roles distinguished. |
| A8 | scope | Army ATP 4-02.11 2026 anaphylaxis paras. 7-34–7-36 gives repeated field observations. MedlinePlus 000844.htm counsels continued observation and urgent aid, without a universal 3–5 minute lay reassessment threshold. |
| W1 | scope | MedlinePlus 000844.htm and CDC Yellow Book 2024 Highly Allergic Travelers support ongoing observation and possible repeat prescribed treatment. Recurrence does not itself define dosing, product or timing for every patient. |
| W2 | supported | MedlinePlus 000844.htm Emergencies and First Aid warns of rapid deterioration and prompt emergency help even following epinephrine use. |
| C1 | stale | Installed public MedlinePlus 000844.htm has breathing and shock positioning and emergency escalation, and the CDC Yellow Book 2024 Highly Allergic Travelers has prescribed product and preparedness context. The comparison should distinguish current public guidance from field-clinical schedules. |

Adult/child dose interchange was outside this item set. Emergency management and safe positioning depend on responsiveness, airway and possible injury.

### animal-bite-first-aid

**Items.** 1 mismatch, 2 stale, 4 scope, 7 supported.
**Quote provenance.** 17 total, 14 bounded source text, 2 unresolved text, 1 source out of scope.

- Unresolved text at Q1–Q2.
- Source out of scope at Q16.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | MedlinePlus Animal Bites, Self-care 000734.htm and Maine CDC Sept 2026 Rabies Advisory physical p. 5 place immediate safety and follow-up with appropriate professionals before further animal contact. |
| A2 | scope | MedlinePlus 000734.htm First Aid supports direct pressure and urgent bleeding assessment. Elevation depends on the injury, and a generic link to a severe-limb procedure does not establish the disposition for every bite. |
| A3 | supported | Maine CDC Sept 2026 Rabies Advisory physical p. 5 explicitly gives soap-and-water wound washing for 15 minutes on possible rabies exposure. MedlinePlus 000734.htm supports wound cleansing as immediate care. |
| A4 | mismatch | Maine CDC Sept 2026 physical p. 5 soap-and-water instructions refer to wounds. JTS Wound Management 2017 physical p. 21 distinguishes mucous membrane exposure; MedlinePlus Eye Emergencies 000054.htm First Aid supports irrigation fluid or clean water. Extending wound-soap instructions to the eyes or mouth changes the exposure site. |
| A5 | scope | Maine CDC Sept 2026 physical p. 3 permits appropriate adjunct wound antisepsis when available and distinguishes it from immediate washing. Suitability depends on product and wound site. |
| A6–A7 | supported | MedlinePlus 000734.htm supports clean dressing, follow-up and assessing tetanus, infection and antibiotics as indicated. Maine CDC physical pp. 3 and 5 puts rabies prophylaxis decisions with clinicians and public health. |
| A8 | stale | Maine CDC Sept 2026 physical pp. 3 and 5 and CDC Yellow Book 2024 Rabies, Post-exposure prophylaxis, use exposure and animal risk assessment. JTS Wound Management 2017 physical p. 21 limits observation to a healthy dog, cat or ferret under appropriate oversight. Animal vaccine documentation alone is insufficient for the blanket decision. |
| A9 | supported | Maine CDC Sept 2026 physical pp. 3 and 5 and CDC Yellow Book 2024 Rabies support prompt evaluation after a possible exposure, including delayed presentation. |
| A10 | scope | Maine CDC Sept 2026 physical p. 5 assigns animal handling and assessment roles to designated animal-control/public-health professionals. That role cannot be transferred to the bitten reader. Operational text omitted. |
| W1–W2 | supported | CDC Yellow Book 2024 Rabies describes almost universal fatality after clinical disease starts. MedlinePlus 000734.htm lists bacterial infection as a bite complication. |
| W3 | scope | Maine CDC Sept 2026 physical p. 3 ties closure to wound and prophylaxis conditions. MedlinePlus 000734.htm describes professional treatment decisions by injury characteristics. |
| C1 | stale | Maine CDC Sept 2026 physical pp. 3 and 5, CDC Yellow Book 2024 Rabies and JTS 2017 physical p. 21 distinguish wound care, public-health assessment and species-limited observation. Historical animal handling language is outside lay scope. |

The bare 10-day sentence in Maine p. 3 is independently held if extracted from healthy dog, cat or ferret scope. No reader-directed animal-handling details reproduced.

### bleeding-severe-limb

**Items.** 12 scope, 1 protected, 12 supported.
**Quote provenance.** 44 total, 44 bounded source text.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | scope | Army ATP 4-02.11 2026 chapter 4 Stop the Bleeding presents a short possible time to death. MedlinePlus Bleeding 000045.htm treats severe external bleeding as immediate. The 3-minute example is a possible physiologic course, with no universal threshold or usable observation period. |
| A2–A4 | supported | MedlinePlus Bleeding 000045.htm First Aid and WHO/ICRC Basic Emergency Care 2018 physical pp. 169–170 support emergency action, safe identification of the wound, and continuous direct pressure when feasible. |
| A5 | supported | MedlinePlus Bleeding 000045.htm Symptoms and Shock 000039.htm Symptoms support signs such as altered responsiveness or pallor in a person with significant blood loss. |
| A6 | scope | MedlinePlus Bleeding 000045.htm First Aid gives a tourniquet placement range roughly corresponding to 2–3 inches or 5–7.5 cm when the wound is known and positioning is possible. The wound, joint location, and product instructions govern placement. |
| A7 | protected | The item explicitly invokes operational combat context. Assessment withheld. The lay and clinician comparators elsewhere do not establish its general public scope. |
| A8 | scope | MedlinePlus 000045.htm and WHO Basic Emergency Care physical pp. 169–170 support a tourniquet in selected life-threatening limb hemorrhage scenarios when direct pressure is insufficient or impracticable. Clinical and older shipboard sequence rules cannot be combined into one universal threshold. |
| A9–A10 | scope | Army ATP 4-02.11 2026 chapter 4 Stop the Bleeding and JTS Prolonged Casualty Care guideline Hemorrhage section discuss a completed aid assessment and further action if bleeding continues. The public observable endpoint is control of severe bleeding. Pain and a lay distal pulse check are not equivalent proof. |
| A11 | supported | MedlinePlus Bleeding 000045.htm First Aid and WHO Basic Emergency Care physical pp. 169–170 support recording the application time and transmitting it to responders. |
| A12 | scope | MedlinePlus 000045.htm supports continuing direct pressure. The 3-minute first reassessment in Army ATP 4-02.11 2026 chapter 4 is tied to relevant packing/adjunct practice, with no universal stopping time for ordinary cloth or gauze. |
| A13–A14 | supported | MedlinePlus 000045.htm First Aid supports retaining the original dressing when bleed-through occurs, adding material as needed, and securing controlled pressure with a suitable bandage. |
| A15 | scope | WHO Basic Emergency Care physical p. 170, Army ATP 4-02.11 2026 chapter 4 and MedlinePlus Bleeding 000045.htm address improvised equipment differently. The historical 1.5–2 inch band and public 2–4 inch example should not be treated as interchangeable proof of suitability. |
| A16 | scope | JTS Hypothermia Prevention, Monitoring and Management 2023 physical pp. 5–6 and MedlinePlus Shock 000039.htm support reducing heat loss in an injured person. Cold-associated coagulopathy describes impairment, which is broader than an all-or-none assertion about clotting. |
| A17 | supported | JTS Prolonged Casualty Care Hemorrhage section and Army ATP 4-02.11 chapter 4 support repeating hemorrhage checks because initial bleeding control can fail. |
| W1 | supported | MedlinePlus 000045.htm and WHO Basic Emergency Care physical pp. 169–170 restrict tourniquet use to life-threatening limb bleeding indications. |
| W2–W3 | scope | MedlinePlus 000045.htm cautions against lay loosening. WHO Basic Emergency Care physical p. 170 selective provider advice and JTS Prolonged Casualty Care Hemorrhage conversion windows are setting-specific. Two hours or six hours cannot serve as lay release thresholds or a guarantee about tissue viability. |
| W4–W5 | supported | MedlinePlus 000045.htm First Aid and WHO Basic Emergency Care physical pp. 169–170 support avoiding joints and narrow unsuitable improvised materials. The exact widths assigned to an improvised method differ across settings. |
| W6 | supported | MedlinePlus 000045.htm First Aid advises keeping an embedded object in place and supporting pressure around it. |
| W7 | scope | WHO Basic Emergency Care physical pp. 168–170 and MedlinePlus 000045.htm support checking effect and perfusion. Distal circulation checks on a pressure bandage should not be translated into a lay instruction to loosen a life-saving tourniquet. |
| C1 | scope | MedlinePlus 000045.htm and WHO Basic Emergency Care physical pp. 169–170 substantiate different bystander and clinician conditions. Historical time limits, field conversion, and equipment alternatives do not create a general algorithm. Operational text omitted. |

Clock values and placements are audited for conditions only. No combat instruction was checked against a protected source body.

### burn-first-aid

**Items.** 1 mismatch, 7 scope, 15 supported.
**Quote provenance.** 38 total, 25 bounded source text, 1 cache only, 3 unresolved text, 9 source out of scope.

- Cache only at Q14.
- Unresolved text at Q9–Q10, Q28.
- Source out of scope at Q2, Q19, Q31–Q37.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | supported | MedlinePlus Burns 000030.htm First Aid and WHO/ICRC Basic Emergency Care 2018 Burns physical pp. 196–201 support making the scene safe, ending exposure when possible and dealing first with life-threatening problems. |
| A3 | scope | WHO Basic Emergency Care Burns physical pp. 196–201 discusses adult percent-area categories in provider assessment. MedlinePlus 000030.htm Emergency help emphasizes severity, location, mechanism and age. The 15% adult clinical threshold cannot gate emergency evaluation for other major burns. |
| A4 | supported | WHO Basic Emergency Care Burns physical pp. 196–201 and MedlinePlus 000030.htm distinguish smoke exposure and potential airway compromise as urgent. |
| A5 | mismatch | MedlinePlus Electrical Injury 000053.htm First Aid instructs staying away from active high voltage until safely disconnected and includes electrical emergencies with systemic injury. An instruction to manipulate an energized scene or to depend on a lay pulse check is unsafe as general first aid. |
| A6 | scope | MedlinePlus Chemical Burn or Reaction 000059.htm First Aid covers scene protection, dry chemical removal and water-reactive exceptions alongside irrigation. General water flushing cannot bypass chemical-specific instructions. |
| A7 | supported | MedlinePlus 000030.htm First Aid and WHO Basic Emergency Care Burns physical pp. 196–201 distinguish removing loose clothing or constriction before swelling from leaving material stuck to skin. |
| A8–A9 | scope | MedlinePlus 000030.htm First Aid and WHO Basic Emergency Care physical pp. 196–201 distinguish cooling from ice, with systemic heat-loss risk in major or extensive burns. Twenty minutes comes from a particular protocol and should retain its temperature, depth, size and exposure limitations. Brief cooling for all full-thickness burns does not follow from severity alone. |
| A10–A12 | supported | MedlinePlus 000030.htm First Aid supports clean loose coverage and intact blisters. WHO Basic Emergency Care Burns physical pp. 196–201 supports heat-loss prevention, especially during care of a larger burn. |
| A13 | supported | MedlinePlus 000030.htm First Aid permits ordinary nonprescription analgesics for minor burns within suitable patient and label conditions. This is different from field treatment of major burns. |
| A14 | scope | WHO Basic Emergency Care Burns physical pp. 196–201 covers clinical estimation. The listed adult rule-of-nines values total 99% without the residual region, and an adult estimate cannot be applied to pediatric body proportions. Hand-based approximations depend on the method and which part of the hand is counted. |
| A15 | scope | MedlinePlus Shock 000039.htm First Aid supports monitoring a person at risk of shock and constrains leg elevation by possible head, spine or leg injuries, pain and safety. This positioning is conditional. |
| W1–W5 | supported | MedlinePlus Burns 000030.htm First Aid addresses ice, skin preparations, attached material and blister safety. Electrical Injury 000053.htm explains high-voltage stand-off and the limits of attempts at rescue. |
| W6 | supported | MedlinePlus Chemical Burn or Reaction 000059.htm First Aid distinguishes local irrigation from spreading material or runoff to unaffected tissue. |
| W7 | supported | JTS Prolonged Casualty Care Hemorrhage section supports keeping a life-saving tourniquet visible and recorded after other care. This is supervised hemorrhage context. |
| C1 | scope | MedlinePlus 000030.htm and WHO Basic Emergency Care Burns physical pp. 196–201 distinguish major burn urgency, cooling and dry coverage, heat-loss protection and clinical size estimates. Old size cutoffs cannot substitute for public emergency indication. |

“Burns,” “Electrical Injury” and “Chemical Burn or Reaction” refer to installed MedlinePlus Medical Encyclopedia articles. Public first aid was compared only to clinically applicable portions of training references.

### carbon-monoxide-poisoning

**Items.** 7 scope, 7 supported.
**Quote provenance.** 16 total, 12 bounded source text, 4 source out of scope.

- Source out of scope at Q2–Q3, Q9, Q14.
- Sweep candidate location overlaps at Q15 (FEMA-Are-You-Ready-P-2064-2020.pdf p. 15).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A3, A5, A8 | supported | MedlinePlus Carbon Monoxide Poisoning 002804.htm and Army TB MED 508 2026 physical p. 79 recognize odorless hazardous exposure, loss of consciousness in severe poisoning, potential co-exposure and prompt medical assessment. |
| A2 | scope | MedlinePlus 002804.htm Symptoms supports headache, dizziness, weakness and confusion as common indicators. Cherry-red appearance and atypical observations cannot be relied on for recognition or ruled out by absence. |
| A4 | supported | MedlinePlus 002804.htm Home Care and TB MED 508 physical p. 79 support fresh air and prompt help when rescue can be undertaken without another exposure. |
| A6–A7 | scope | TB MED 508 physical p. 79 clinician/field aid and MedlinePlus 002804.htm distinguish environmental escape, emergency care and medical oxygen. Lay resuscitation indications and training follow MedlinePlus CPR Adult 000013.htm, with no need to delay emergency activation for treatment equipment or a lay pulse check. |
| A9 | supported | TB MED 508 physical p. 79 and MedlinePlus Shock 000039.htm support keeping the person protected from further exposure and heat loss after escape, without delaying care. |
| W1 | scope | MedlinePlus 002804.htm and TB MED 508 physical p. 79 support avoiding additional exposure. Generic ventilation and ordinary protection cannot establish that a hazardous scene is safe to enter. |
| W2 | supported | NWS Winter Weather Safety delivered physical p. 1 conditions its 10-minutes-per-hour engine example on a stranded vehicle, clear exhaust, and ventilation. It does not apply to a garage or other enclosed space. |
| W3–W4 | scope | MedlinePlus 002804.htm Sources and CPSC Portable Generator Safety 5123 physical p. 1 distinguish avoiding combustion sources in enclosed spaces from alarms and mitigation. An alarm, ventilation or monitoring does not make a camp stove or heater safe for general indoor/tent use. |
| W5 | scope | CPSC Portable Generator Safety 5123 physical p. 1 sets the minimum 20 feet for portable generators away from the house and exhaust directed away from buildings/openings. It does not establish a common 20-ft rule for all stoves, grills or improvised shelters. |

USCG A Boater's Guide 2021 physical p. 38 conditions seeking care on “If necessary.” The independent installed public/clinical references call for timely care, so the old discretionary wording is excluded.

### choking-adult

**Items.** 1 mismatch, 4 stale, 2 scope, 6 supported.
**Quote provenance.** 25 total, 18 bounded source text, 1 cache only, 5 unresolved text, 1 source out of scope.

- Cache only at Q4.
- Unresolved text at Q5–Q6, Q13–Q15.
- Source out of scope at Q23.
- Q16 is physically absent from the delivered HHS trim. It matches physical p. 265 of the original PDF.
- Sweep candidate location overlaps at Q9 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 83), Q12 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 84), Q19–Q20 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 95).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | MedlinePlus Choking Adult or Child Over 1 Year 000049.htm First Aid distinguishes effective cough and normal speech or breathing from severe obstruction requiring action. |
| A2 | scope | MedlinePlus 000049.htm Symptoms recognizes ineffective cough, inability to speak, and difficult breathing. Autonomic signs and the mere ability to make some sound do not by themselves identify an effective cough or adequate ventilation. |
| A3 | stale | MedlinePlus 000049.htm gives five back blows alternating with five thrusts for responsive severe choking. WHO Basic Emergency Care 2018 airway training and Army ATP 4-02.11 2026 physical pp. 83–84 differ by setting and stage. Continuous thrusts are not interchangeable with the responsive public sequence. |
| A4–A5 | supported | MedlinePlus 000049.htm First Aid supports five back blows alternating with five abdominal thrusts in an eligible responsive person with severe obstruction. |
| A6 | scope | MedlinePlus 000049.htm First Aid substitutes chest thrusts for pregnancy or when the abdomen cannot be encircled. A separate abdominal-wound indication needs an appropriate clinical source and cannot be generalized from those conditions. |
| A7 | supported | MedlinePlus 000049.htm and unconscious-choking article 000051.htm support summoning help, movement onto an appropriate firm surface, and removing an object only when visible. CPR is indicated without waiting for more attempts after unresponsiveness. |
| A8–A9 | stale | MedlinePlus 000049.htm, 000051.htm and adult CPR 000013.htm direct CPR after unresponsiveness with signs of arrest. Army ATP 4-02.11 physical pp. 83–84 includes historical alternative field sequencing. Repeated unresponsive thrusts and a lay pulse gate do not match the public guidance. The older HHS original p. 265 supporting quote is absent from the delivered trim. |
| A10 | mismatch | MedlinePlus 000049.htm and 000013.htm do not delay indicated lay CPR until thrusts fail or a pulse check confirms arrest. The visible-object condition still applies before attempted removal. |
| W1–W2 | supported | MedlinePlus 000049.htm and 000051.htm warn against blind sweeps and rely on trained emergency follow-up if an object remains or symptoms persist. |
| C1 | stale | MedlinePlus 000049.htm, 000051.htm and 000013.htm supply installed contrary public evidence for unresponsive progression. The HHS source's original p. 265 was physically removed from the delivered trim, so it cannot resolve this conflict as installed. |

The different responsive and unresponsive phases determine the action. No disallowed tactical source body checked.

### cpr-adult

**Items.** 1 mismatch, 1 stale, 7 scope, 1 protected, 8 supported.
**Quote provenance.** 29 total, 26 bounded source text, 1 cache only, 2 unresolved text.

- Cache only at Q22.
- Unresolved text at Q2, Q7.
- Q10 is physically absent from the delivered HHS trim. It matches physical p. 265 of the original PDF.
- Q23 is physically absent from the delivered HHS trim. It matches physical p. 266 of the original PDF.
- Q22 matches the cache at original HHS physical p. 266 and has no delivered-text match. The original bounded text agrees in two long spans without fully reproducing the quote.
- Sweep candidate location overlaps at Q1 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 83), Q13–Q15, Q18–Q21, Q25 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 95), Q28 (JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf p. 6).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | scope | MedlinePlus CPR Adult 000013.htm First Aid tells lay rescuers to act on unresponsiveness and absent normal breathing and reserves pulse checks to trained providers. The draft's blanket pulse test can delay compressions. |
| A3 | scope | TB MED 508 2026 physical pp. 75–76 discusses taking at least a minute to assess vital signs in severe hypothermia, in a clinical rescue context. “Very cold” alone should not apply the delay to ordinary lay CPR. |
| A4 | scope | MedlinePlus 000013.htm First Aid and WHO Basic Emergency Care Airway chapter distinguish airway protection and injured patients from trained ventilation when a pulse is present. A 5–6 s interval implies 10–12/min, unlike a uniform 6 s or 10/min adult trained schedule, and is not a generic bystander action. |
| A5–A6 | supported | MedlinePlus 000013.htm First Aid supports emergency activation, obtaining an AED, and positioning for compressions with a firm surface and established hand location if possible. |
| A7 | scope | MedlinePlus 000013.htm First Aid supports the adult depth of approximately 2 inches or 5 cm. The minimum cannot imply unlimited depth. The draft lacks the upper limit commonly paired with the clinical depth target. |
| A8–A9 | supported | MedlinePlus 000013.htm First Aid supports adult compression rate 100–120/min and recoil with minimal interruption. Two compressions/second represents the upper edge of the stated range. |
| A10 | mismatch | MedlinePlus 000013.htm First Aid supports 30:2 with breaths by a trained lay rescuer. A two-rescuer uninterrupted simultaneous-ventilation option lacks its advanced-airway qualification. The HHS original p. 265 and p. 266 quotes cannot supply delivered evidence because the pages were physically removed. |
| A11 | supported | MedlinePlus 000013.htm First Aid supports each rescue breath over approximately 1 second with visible chest rise, airway recheck and visible obstruction only. Suspected cervical injury involves separate trained handling. |
| A12 | scope | MedlinePlus 000013.htm First Aid supports early AED use following device prompts while minimizing compression interruption. Arrest recognition is by responsiveness and normal breathing for lay people, without waiting for a lay pulse check. |
| A13 | supported | MedlinePlus 000013.htm First Aid supports continued CPR until response, relief by help, or inability to continue, with prompt switching when appropriate. |
| A14 | scope | JTS Drowning 2025 physical p. 6 gives five initial breaths for its trained drowning protocol. MedlinePlus Drowning 000046.htm and adult CPR 000013.htm distinguish public safety, responder capability, and general adult CPR. |
| W1 | protected | This warning invokes a combat-only decision. No protected context was opened and the warning cannot define a public CPR endpoint. |
| W2–W3 | supported | MedlinePlus 000013.htm First Aid distinguishes adult/post-puberty CPR and training-responsive breath choices. Training caveats should not delay calling for help and indicated bystander compressions. |
| C1 | stale | The installed MedlinePlus adult, child and drowning references 000013.htm, 000012.htm and 000046.htm distinguish pulse role and public resuscitation. Removed HHS original pp. 265–266 cannot support a delivered-kit exception. |

Public, clinician, severe-cold and drowning scopes are separate. HHS physical exclusions confirmed by the separate quote audit.

### dangerous-animals-encounter

**Items.** 2 scope, 3 unresolved, 4 protected, 4 supported.
**Quote provenance.** 11 total, 3 bounded source text, 1 unresolved text, 7 source out of scope.

- Unresolved text at Q1.
- Source out of scope at Q2, Q4–Q9.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | NPS Rock Creek Coexisting with Coyotes (2019), lines 32–33, supports separation and no feeding. FEMA Are You Ready (2020), physical p. 32, and Army ATP 4-25.12 (2025), p. 30, corroborate avoiding wildlife and stray-animal contact. |
| A2, A8, A10 | protected | Confrontation-response content or a claim about availability of such instructions falls outside the public preventive-exposure review. |
| A3 | supported | Army ATP 4-25.12 (2025), p. 30, supports avoiding handling insects, snakes and other animals to avoid exposure. |
| A4–A5 | unresolved | Army ATP 4-25.12 (2025), pp. 30–31, supports general contact and habitat prevention. A current public source matching the full inspection directives and organism list was not verified. The cited survival source was not opened. |
| A6 | scope | NPS Rock Creek (2019), lines 33, 37–43, supports preventing wildlife access to food. It does not support a universal food prohibition in any shelter, regardless of location or wildlife resistance. |
| A7 | unresolved | NPS Rock Creek (2019), lines 32–33, supports keeping away from wildlife but is coyote-specific. No installed public peer verified the bear-specific categorical wording. Cited gated material was not opened. |
| A9 | scope | FEMA Are You Ready (2020), physical pp. 12 and 32, supports displaced snakes or other animals after flooding and animal avoidance. It does not establish a general increase in unpredictability across all disasters or species. |
| A11 | supported | Maine CDC 2026PHADV025, physical pp. 2–3, supports exposure-specific assessment and washing wounds. Installed CDC Yellow Book 2024 Rabies, Transmission, supports saliva exposure scope. The linked card is a separate dependency. |
| W1 | supported | Maine CDC 2026PHADV025 physical pp. 2–3 distinguishes potential exposure and urgent professional assessment before illness. Installed MedlinePlus Rabies 001334 (2022) distinguishes exposure prevention from symptomatic disease. |
| C1 | protected | Contains confrontation and animal defensive-response distinctions outside the reviewed scope. |

Public conflict prevention could be verified. No gated source body was opened.

### debris-shelter

**Items.** 1 scope, 13 protected, 1 supported.
**Quote provenance.** 19 total, 1 bounded source text, 18 source out of scope.

- Source out of scope at Q1–Q8, Q10–Q19.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | scope | FEMA Are You Ready (2020), physical pp. 10, 12–13, corroborates avoiding avalanche, flood and unstable-slope exposure. Exact falling-object checklist is from an unreviewed gated body and no full matched public checklist was located. |
| A2–A11 | protected | Operational shelter construction, dimensions, arrangement or material use was excluded from the protective-only review. |
| W1–W2 | protected | Operational shelter setup or construction-specific cautions inseparable from excluded instructions. |
| W3 | supported | Army TB MED 508 (2026), physical pp. 59, 64–65 and 75, supports active observation for cold injury and practical peer monitoring in cold exposure. |
| W4 | protected | Operational signaling and fire methods outside this evidence pass. |

Public environmental hazards and cold-injury recognition were separable from construction.

### dehydration-signs

**Items.** 6 scope, 7 supported.
**Quote provenance.** 15 total, 10 bounded source text, 5 source out of scope.

- Source out of scope at Q1–Q4, Q15.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | scope | NHS-Dehydration-2026.md ll.19–37,84–96 and MedlinePlus 000982.htm Symptoms support the core thirst, dry mouth, low/dark urine and fatigue indicators. ATP 3-50.21 (2018) PDF p.52 supplies the broader historical list. The newest matched sources do not establish its tongue-mark, emotional or gastrointestinal findings as generally diagnostic. |
| A2 | scope | MedlinePlus Skin turgor 003281.htm (2024) supports slow recoil with other causes possible. WHO–ICRC BEC (2018) PDF pp.110,120 supports using multiple signs and prints the <3-second benchmark in pediatric shock assessment. The threshold should retain that assessment context. |
| A3 | scope | Army TC 21-3 (2025) PDF p.63 uses a cold-field prevention rule. TB MED 507 (2022) PDF p.34 explicitly distinguishes thirst cues in garrison. NHS Dehydration 2026 ll.19–23 lists thirst as one symptom, and ll.159–61 supports regular prevention. |
| A4 | scope | NHS Dehydration 2026 ll.25–27,90 and MedlinePlus 000982.htm Symptoms support low and dark-yellow output as indicators. TC 21-3 PDF p.63 is a cold-field observation, and color alone cannot establish degree or cause. |
| A5–A6 | supported | NHS Dehydration 2026 ll.84–98 and WHO–ICRC BEC (2018) PDF p.120 support the worsening signs, child-specific indicators, and the fontanelle qualifier for infants under one year. Use the constellation of signs. |
| A7 | supported | NHS Dehydration 2026 ll.159–65 supports recurring fluid intake with urine appearance as a practical hydration indicator. No fixed drinking volume is needed to establish this item. |
| W1 | scope | TC 21-3 (2025) PDF p.63 ties its red skin warning to Army cold-weather field guidance. NHS Dehydration 2026 ll.102–116 lists a different set of public shock signs. Red skin alone is not established as a general dehydration emergency marker. |
| W2–W4 | supported | NHS Dehydration 2026 ll.13–17,84–116, MedlinePlus 000982.htm (2023) Symptoms and Treatment, and WHO–ICRC BEC p.120 support child vulnerability, serious deterioration/shock, early assessment and oral-versus-IV clinical distinction. |
| W5 | supported | Army TB MED 507 (2022) PDF pp.34,40 establishes overdrinking-associated hyponatremia. HHS Ships Medicine Chest (2003) p.41 discusses the severe outcome. This is a warning about excess intake rather than a target amount. |
| C1 | scope | TC 21-3 PDF p.63 and TB MED 507 p.34 apply under distinct exposure conditions. NHS Dehydration 2026 ll.19–37,84–116 and WHO–ICRC BEC p.120 are better matched to general symptom recognition. No universal thirst-versus-scheduled-water rule follows. |

Do not anchor assessment to one urine color, the tongue mark, or an isolated temperature/environment-specific skin sign.

### diarrhea-field-care

**Items.** 2 stale, 9 scope, 7 supported.
**Quote provenance.** 18 total, 14 bounded source text, 1 cache only, 3 unresolved text.

- Cache only at Q6.
- Unresolved text at Q1, Q7, Q14.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | NHS-Dehydration-2026.md ll.71–81 and WHO Pediatric Pneumonia and Diarrhoea guideline (2024) PDF p.13 support fluid replacement and oral rehydration in the specified dehydration setting. |
| A2 | scope | NHS-Cholera.md ll.103–109, CDC Yellow Book 2024 Travelers’ Diarrhea Oral Rehydration Therapy and WHO pediatric guideline p.13 support indicated ORS. Army TB MED 507 (2022) pp.34,40 discusses field fluid/electrolyte losses, but the fixed comparison to sweating was not verified as generally applicable by the newest clinical peers. |
| A3 | scope | HHS Ships Medicine Chest (2003) PDF p.367 supplies the cholera intake/sipping context. CDC Yellow Book 2024 Cholera Treatment and MedlinePlus Cholera 000303.htm Treatment support urgent oral or IV replacement according to severity. The numerical-verbal loss replacement rule should not be generalized to vomiting or people unable to swallow safely. |
| A4 | scope | HHS Ships Medicine Chest PDF p.367 gives the 3–4-hour check inside cholera care. NHS Dehydration 2026 ll.84–98,159–161 uses change in urination and color without declaring that interval an all-age success threshold. |
| A5 | scope | HHS Ships Medicine Chest PDF pp.41–42 frames the adult shipboard diet. NHS Dehydration 2026 ll.125–155 instead retains usual child diet and feeding context; CDC Use Safe Water 2024 p.1 supports breastfeeding specifically. The adult diet/milk guidance must not become universal. |
| A6 | scope | HHS Ships Medicine Chest PDF p.42 provides adult symptomatic care. No matched all-age diarrhea-specific medication indication, contraindication, and formulation were verified in newer installed public guidance. The adjunct cannot stand as generic care advice. |
| A7 | stale | Army TB MED 507 (2022) PDF p.34 gives the broad 3–5-day estimate. CDC Yellow Book 2024 Travelers’ Diarrhea Clinical Presentation separates untreated bacterial 3–7 days, viral 2–3 days and longer protozoal illness, limiting the older estimate. |
| A8 | scope | WHO–UNICEF Community Hand Hygiene (2025) p.3 supports handwashing at key times. UKHSA-Shigella-Dysentery-2026.md ll.55–69 specifies at least 48 hours symptom-free for food preparation in that condition and continuing hygiene during recovery. |
| W1–W3 | supported | WHO–ICRC BEC (2018) PDF pp.37,120 and NHS Dehydration 2026 ll.13–17,84–116 support child danger signs and urgent evaluation, child vulnerability and serious dehydration escalation. WHO pediatric diarrhea 2024 p.13 anchors oral replacement by condition. |
| W4 | scope | UKHSA Shigella 2026 ll.61–65 and WHO pediatric guideline (2024) PDF pp.13,34 support urgent assessment for blood and clinician-selected antibiotics in stated populations. Profuse losses may require IV fluids, but bloody or mucous stool alone does not establish the route or drug. |
| W5 | stale | HHS Ships Medicine Chest p.368 supplies the older maritime delay threshold. MedlinePlus Diarrhea 003126.htm When to Contact a Medical Professional calls for earlier review if not improving, especially in infants/children. NHS Dehydration 2026 ll.84–116 supports urgent signs regardless of duration. |
| W6, W8 | supported | CDC Yellow Book 2024 Cholera Clinical Presentation/Treatment and MedlinePlus Cholera 000303.htm Treatment support rapid losses, progression to shock/death and urgent rehydration and assessment. Rice-water appearance is a possible recognition clue, not a diagnosis. |
| W7 | scope | MedlinePlus Diarrhea 003126.htm Home Care supports avoiding unsupported self-treatment. CDC Yellow Book 2024 Travelers’ Diarrhea Antimotility Agents distinguishes conditional adult use and no monotherapy with bloody diarrhea or fever. The card's general mechanism is broader. |
| W9 | supported | WHO–ICRC BEC (2018) PDF p.110 gives dark or reddish stool as a possible GI bleeding clue. MedlinePlus Diarrhea 003126.htm escalation section supports clinician contact for blood/pus. |
| C1 | scope | WHO pediatric diarrhea 2024 pp.13,33–34, CDC Yellow Book Travelers’ Diarrhea Oral Rehydration Therapy, and UKHSA Shigella 2026 ll.61–69 preserve separate populations, feeding and illness conditions. HHS Ships Medicine Chest pp.41–42,362,367 is older adult maritime/cholera material. Neither a fluid-restriction legacy branch nor old home formulations are established by the newer matched evidence. |

Food-preparation timing depends on the organism and setting. No replacement formula or medication instructions provided.

### drowning-rescue-care

**Items.** 6 scope, 1 protected, 8 supported.
**Quote provenance.** 19 total, 18 bounded source text, 1 unresolved text.

- Unresolved text at Q2.
- Q6 is physically absent from the delivered HHS trim. It matches physical p. 265 of the original PDF.
- Sweep candidate location overlaps at Q4, Q9 (JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf p. 6), Q14–Q15 (JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf p. 8).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | JTS Drowning (2025), physical p. 20, conditions rescue on rescuer safety and supports non-entry options. Installed MedlinePlus Non-fatal drowning 000046 (2023) corroborates rescuer safety. |
| A2 | protected | Operational water-rescue maneuvers outside this protective-only pass. Public non-entry safety is separately addressed in A1. |
| A3 | supported | JTS Drowning (2025), physical p. 6, supports the placement after removal from water. Suspected spinal injury remains a separate condition. |
| A4 | scope | JTS Drowning (2025), physical pp. 6–7, supports its printed five-breath and compression-to-breath figures and clinical distinction by circulatory arrest, but the sequencing with the full-minute cold assessment is not established. Army TB MED 508 (2026), pp. 75–76, limits prolonged assessment to cold-injury context; MedlinePlus adult CPR 000013 (2023), line 115, reserves pulse checking for health professionals. Cited HHS original p. 265 is removed from the installed trim. |
| A5 | supported | MedlinePlus adult CPR 000013 (2023), first-aid steps, and Army ATP 4-02.11 (2026), pp. 83–84 and 95, distinguish visible obstruction from blind finger sweeps. Drowning-specific aspiration caveats remain separate. |
| A6 | scope | JTS Drowning (2025), physical pp. 6–7, supports aspiration prevention as able. NWCG IRPG (2025), p. 127, limits side placement to a breathing patient with no suspected spinal injury. The card's unresponsiveness and vomiting language needs that boundary. |
| A7 | supported | JTS Drowning (2025), physical p. 8, and Army TB MED 508 (2026), p. 75, support reducing exposure and heat loss. |
| A8 | supported | JTS Drowning (2025), physical pp. 7–8, and MedlinePlus Non-fatal drowning 000046 (2023), line 119, support transport after any resuscitation and monitoring for respiratory symptoms. |
| W1 | supported | JTS Drowning (2025), physical p. 7, and MedlinePlus Non-fatal drowning 000046 (2023), line 111, exclude routine use for water and distinguish suspected obstructing material. |
| W2 | scope | Army TB MED 508 (2026), p. 66, and JTS Drowning (2025), pp. 8–9, support rewarming and caution against premature pronouncement in cold-water arrest. JTS thresholds apply to professional termination protocols and do not create a universal criterion. |
| W3 | scope | JTS Drowning (2025), p. 20, distinguishes in-water ventilation from chest compressions and retains trained-rescuer and safety conditions that the card clause does not fully carry. |
| W4 | supported | JTS Drowning (2025), pp. 7 and 20, and MedlinePlus Non-fatal drowning 000046 (2023), line 93, distinguish suspected traumatic injury from routine immobilization. |
| W5 | scope | JTS Drowning (2025), pp. 8–9, recognizes prolonged cold submersion survival and supplies professional limits. Table 2's time boundary and respiratory-vs-circulatory state cannot be collapsed into an unconditional rule. |
| W6 | supported | WHO–ICRC Basic Emergency Care (2018), physical pp. 99 and 230, and JTS Drowning (2025), pp. 7–8, support delayed respiratory problems and monitoring. |
| C1 | scope | JTS Drowning (2025), pp. 6–10, confirms the stated timing figures and severity-table figures in their particular contexts, but pp. 8–9 use strict inequalities around 60 minutes and Table 2 does not state the pulse condition from p. 7. Full-minute pulse assessment/breath ordering is unestablished and HHS p. 265 is excluded from the installed trim. Adult CPR cross-card dependency remains separate. |

The chart does not establish a lay pulse-check protocol.

### edibility-test

**Items.** 22 protected, 2 supported.
**Quote provenance.** 39 total, 1 bounded source text, 1 cache only, 37 source out of scope.

- Cache only at Q13.
- Source out of scope at Q1–Q12, Q14–Q33, Q35–Q39.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A9 | protected | USDA Wild Edible Mushrooms of the Blue Mountains (1997) PDF pp.2,21 and installed CDC Yellow Book 2024 Poisonings, Envenomations, and Toxic Exposures, Plant and Mushroom Poisonings, establish serious look-alike and reaction risks. The historical positive-edibility sequence is outside the protected review scope and lacks a matched safety validation. |
| W1–W2 | supported | USDA Wild Edible Mushrooms of the Blue Mountains p.2 and CDC Yellow Book 2024 Plant and Mushroom Poisonings substantiate severe or fatal risk and the inability to infer safety from a specimen resemblance alone. |
| W3–W14 | protected | CDC Yellow Book 2024 Plant and Mushroom Poisonings supports identification caution and concern about serious look-alikes. These warnings contain or directly condition parts of the historical self-testing/ingestion material. Do not lift their operational specifics into a current safety assessment. |
| C1 | protected | Whole-kit safety-sweep-all unit-21, USDA Wild Edible Mushrooms pp.2,21, and CDC Yellow Book 2024 Plant and Mushroom Poisonings support a general risk hold. The historical conflict narrative mixes self-testing assertions with modern poisoning caution. |

Whole-kit unit 21 distinguishes historical adverse-reaction suggestions from identification. No sequence, plant traits or self-treatment details retained.

### emergency-food-supply

**Items.** 1 mismatch, 5 scope, 13 supported.
**Quote provenance.** 17 total, 12 bounded source text, 1 cache only, 4 unresolved text.

- Cache only at Q11.
- Unresolved text at Q2–Q3, Q5, Q9.
- Sweep candidate location overlaps at Q13 (FEMA-Are-You-Ready-P-2064-2020.pdf p. 15).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A4 | supported | FEMA Are You Ready (2020) physical pp.13,20–21 covers nonperishable family supplies, opener, infant/pet items, and individual needs. UGA Extension Emergency Long-Term Food Storage (2024) ll.25,45,157–161 corroborates household factors and formula-specific dates. |
| A5, A7, A9 | supported | FEMA Are You Ready (2020) PDF pp.21–22, USDA Best Practices for Dry Goods Storage (2021) physical p.1, and UGA Extension 2024 ll.55,185–191 support cool/dry stock, suitable sealed pest-resistant containers and rotation. Manufacturer's best-by dates generally concern quality. |
| A6 | scope | USDA Best Practices for Dry Goods Storage (2021) PDF p.1 supports off-floor storage without a universal measured height. HHS Ships Medicine Chest (2003) p.89 and Army ATP 4-25.12 C2 (2025) p.104 supply different heights for shipboard and unit pest-control facilities. |
| A8 | mismatch | FEMA 2020 p.22 prints its broad discard list, but USDA Best Practices for Dry Goods Storage (2021) p.1 distinguishes quality dates from safety and gives specific damage concerns; UGA Extension 2024 ll.81,161,191 separates best-by quality from infant-formula limits. FSIS 2026 l.291 defines substantial dent/rust in its flood assessment. |
| A10–A12 | supported | FEMA Are You Ready (2020) physical pp.13,17,21 supports the hurricane duration, recurring six-month kit review, and storing relevant food at work/in vehicles. |
| A13–A14 | supported | USDA-FSIS-Meat-Food-Safety-2026.md ll.186,190,194–197,209 and FEMA 2020 physical p.31 support appliance thermometers and the closed refrigerator's four-hour outage window for cold-held perishables. |
| A15 | scope | FEMA 2020 physical p.15 has a general warning but p.31 scopes actual warm exposure to perishables. USDA FSIS 2026 ll.209–239 provides separate product/temperature handling, with the unusual odor, color or texture discard principle at l.228. The time-temperature clause does not cover all shelf-stable food. |
| A16 | scope | HHS Ships Medicine Chest (2003) p.90 and Army ATP 4-25.12 C2 (2025) p.65 concern maritime or field food operations. USDA FSIS 2026 l.186 specifies household refrigerator at 40°F or below and freezer at 0°F or below. |
| A17 | scope | FEMA 2020 physical p.31 gives its general flood/fire warning. USDA FSIS 2026 ll.289–298 distinguishes packaging and retains a narrow option for undamaged commercially prepared metal cans and retort pouches under flood conditions. Lines 317–322 support the fire precaution separately. |
| W1 | supported | FEMA Are You Ready physical p.14 supports the warning about potential contamination of uncovered outdoor food or drink in its public-protection context. |
| C1 | scope | FEMA 2020 pp.15,31, USDA FSIS 2026 ll.186,190,209–239, HHS 2003 pp.89–90 and Army ATP 4-25.12 C2 pp.65,104 cover distinct household, shipboard and unit conditions. Separate ambient/outage timing, measured actual product exposure, and facility pest controls. |

Strongest exact issues are undifferentiated expiry and the household-versus-facility or packaging scope boundaries.

### eye-injury-first-aid

**Items.** 7 scope, 9 supported.
**Quote provenance.** 22 total, 21 bounded source text, 1 unresolved text.

- Unresolved text at Q1.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | supported | MedlinePlus Eye Emergencies 000054.htm First Aid supports immediate gentle water or saline irrigation for at least 15 minutes. Twenty minutes satisfies the stated minimum and appears in Army ATP 4-02.11 2026 Eye Injuries. Emergency help can begin concurrently; JTS Eye 2021 physical pp. 30–31 gives a distinct clinical endpoint. |
| A3 | scope | MedlinePlus 000054.htm First Aid and JTS Ocular Injuries 2021 physical p. 5 support urgent care and noncontact rigid shielding for suspected penetrating or serious trauma. An uncomplicated loose speck or chemical irrigation belongs to a different branch. |
| A4 | supported | MedlinePlus 000054.htm Symptoms and First Aid and JTS Eye 2021 physical p. 5 support evaluating vision change, significant pain or suspected eye-wall injury urgently. |
| A5 | scope | MedlinePlus 000054.htm First Aid treats chemical splash, loose particles and embedded objects separately. A generalized touching/removal ban extends penetration precautions to simple loose surface debris. |
| A6, A10 | scope | MedlinePlus 000054.htm First Aid supports protecting the eye and limiting unnecessary movement but leaves position contingent on responsiveness and airway or possible head/neck injury. JTS Eye 2021 physical p. 5 is clinical trauma practice. |
| A7–A8 | supported | JTS Eye 2021 physical p. 5 and MedlinePlus 000054.htm First Aid support a rigid noncontact shield and leaving an embedded object in place. No pressure is appropriate, including from improvised securing material. |
| A9 | scope | JTS Eye 2021 physical p. 5 supports urgent care and protecting the injured eye from pressure or manipulation. A distinct tissue-covering technique belongs to trained management. |
| W1–W2 | supported | MedlinePlus 000054.htm First Aid and JTS Eye 2021 physical p. 5 preserve the no-pressure, no-manipulation conditions when penetration is suspected. |
| W3 | supported | MedlinePlus 000054.htm First Aid distinguishes a small unattached speck from an embedded object or eye injury. |
| W4 | scope | JTS Eye 2021 physical p. 5 discourages manipulation for suspected penetration. MedlinePlus 000054.htm chemical exposure separately calls for irrigation with lids sufficiently open. The absolute warning could block that branch. |
| W5 | supported | MedlinePlus 000054.htm First Aid and Army ATP 4-02.11 2026 Eye Injuries distinguish thermal lid injury and avoid forcing damaged lids. Chemical irrigation has separate immediate conditions. |
| C1 | scope | JTS Eye 2021 physical p. 5 and MedlinePlus 000054.htm distinguish a rigid noncontact shield for the injured eye from older movement-restraint or covering advice. Chemical rinse initiation and provider endpoints remain different scenarios. |

Twenty minutes is within the installed public lower bound. No generalized irrigation duration resolves a persistent or clinically abnormal exposure.

### fallout-shelter-basics

**Items.** 4 scope, 3 protected, 12 supported.
**Quote provenance.** 23 total, 19 bounded source text, 3 cache only, 1 unresolved text.

- Cache only at Q9, Q15, Q20.
- Unresolved text at Q3.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2, A4–A5 | supported | FEMA First 72 Hours (2023), physical pp. 16 and 19, and FEMA Planning Guidance (2022), pp. 75–76, support below-ground/interior dense shelter, distance from exterior surfaces, the limitation of vehicles, and preferring available shelter to prolonged outdoor exposure. |
| A3 | scope | FEMA Planning Guidance (2022), p. 76, defines adequacy by a protection factor of ten and gives examples. FEMA First 72 Hours (2023), p. 19, supports shelter categories but protection depends on the particular structure/location. Examples are not guarantees. |
| A6–A7, A11–A12 | supported | FEMA Planning Guidance (2022), pp. 49, 53 and 75–77, corroborates time, distance and shielding, exposure before fallout arrival and surrounding barriers. FEMA First 72 Hours (2023), pp. 16, 19, retains the distinction between stronger and merely available shelter. |
| A8–A9 | scope | FEMA Planning Guidance (2022), pp. 75 and 79, distinguishes structural soundness and shelter air quality from makeshift sealing. FEMA First 72 Hours (2023), p. 16, excludes unsafe structures. Damaged-building use and ventilation vary by circumstance. |
| A10 | protected | Detailed quantitative shielding design and construction claims outside this public immediate-protection review. |
| A13–A14 | supported | FEMA public Are You Ready (2020), p. 13, planning guidance (2022), pp. 75–77, and First 72 Hours (2023), pp. 16 and 19, support the attributed windows in distinct public, planning and alert contexts and preserve official directions and local conditions. |
| A15–A16 | protected | Historic scenario-specific shelter duration or instrument-based clearance rests on an excluded source body and is outside public immediate-protection review. |
| W1–W2 | supported | FEMA Planning Guidance (2022), pp. 53 and 77, and First 72 Hours (2023), p. 16, support early invisible fallout danger, changing conditions and emergency exceptions for unsafe structures. |
| C1 | scope | FEMA 2020 p. 13, 2022 pp. 75–77, and 2023 pp. 16–19 and 58–59 give distinct messaging windows, not interchangeable defaults. Historic scenario-specific portions were not reviewed. |

Comparisons concern civilian protective messaging and do not establish construction criteria or unrestricted departure times.

### find-direction-sun-shadow

**Items.** 13 protected.
**Quote provenance.** 17 total, 17 source out of scope.

- Source out of scope at Q1–Q17.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A9 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |
| W1–W3 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |
| C1 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |

No release evidence for this route-calculation draft. Source references and item inventory checked by metadata.

### find-direction-watch

**Items.** 10 protected.
**Quote provenance.** 8 total, 8 source out of scope.

- Source out of scope at Q1–Q8.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A7 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |
| W1–W3 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |

No release evidence for this route-calculation draft. Source references and item inventory checked by metadata.

### find-north-star

**Items.** 13 protected.
**Quote provenance.** 13 total, 13 source out of scope.

- Source out of scope at Q1–Q13.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A8 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |
| W1–W4 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |
| C1 | protected | Route-calculation and navigation procedure outside Lane D scope. Its cite metadata identifies Army ATP 3-50.21 (2018) and TC 21-3 (2025), whose protected bodies were excluded. |

No release evidence for this route-calculation draft. Source references and item inventory checked by metadata.

### fire-in-wet-conditions

**Items.** 1 scope, 13 unresolved, 2 protected.
**Quote provenance.** 20 total, 20 source out of scope.

- Source out of scope at Q1–Q20.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2, A4–A8, A10–A13 | unresolved | The draft cites Army ATP 3-50.21 (2018) only. Its body is protected. No independently matched installed public comparator was found for this item. The conditions here are wet-weather fuel, setup, or ongoing combustion. The public wildfire sheet does not resolve their material or weather thresholds. |
| A3 | unresolved | The draft cites Army ATP 3-50.21 (2018) only. Its body is protected. No independently matched installed public comparator was found for this item. This item contains several dimensional or count claims whose original conditions could not be checked. |
| A9 | protected | Improvised combustion procedure backed only by protected Army ATP 3-50.21 (2018). USFA Seguridad contra el monóxido de carbono, p. 1, and FEMA P-2064 (2020), p. 17, establish enclosed combustion and ventilation risk. FEMA's outdoor guidance on that page specifically names generators and grills. |
| A14 | scope | USFA Incendios forestales (Spanish), p. 1, places wildfire action under local emergency authority and evacuation instructions. It does not establish the ignition or extinguishment method claimed here. Wind and placement are insufficient to establish public permission or safe conditions. |
| W1 | unresolved | The draft cites Army ATP 3-50.21 (2018) only. Its body is protected. No independently matched installed public comparator was found for this item. The heat and extinguishment warning remains specific to its stated fire condition. |
| W2 | protected | Fuel-specific improvised combustion details cite protected Army ATP 3-50.21 (2018). This is a warning-only metadata disposition. |

The installed public wildfire guidance is a context check. The draft’s wet-weather operating conditions and exact dimensions are unverified.

### fire-starting-methods

**Items.** 4 scope, 7 unresolved, 8 protected.
**Quote provenance.** 35 total, 35 source out of scope.

- Source out of scope at Q1–Q35.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | scope | USFA Incendios forestales (Spanish), p. 1, places wildfire action under local emergency authority and evacuation instructions. It does not establish the ignition or extinguishment method claimed here. Basic siting and prevailing wind do not establish a permitted, safe setting. |
| A2–A5, A7, A11 | unresolved | The draft cites Army ATP 3-50.21 (2018) only. Its body is protected. No independently matched installed public comparator was found for this item. These items depend on site, equipment, weather or fuel conditions. The claimed quantitative qualifier in A5 has no separate current public match. |
| A6, A8–A10, A12–A13 | protected | Field ignition or improvised combustion method linked only to protected Army ATP 3-50.21 (2018). Audit limited to source and item metadata. |
| W1–W2, W6 | scope | USFA Incendios forestales (Spanish), p. 1, places wildfire action under local emergency authority and evacuation instructions. It does not establish the ignition or extinguishment method claimed here. Natural barriers, material clearance and wind controls are local-condition claims requiring independently matched evidence. |
| W3–W4 | protected | Fuel or explosion precaution tied to a construct in protected Army ATP 3-50.21 (2018). The ordinary hazard is recognizable, but the quoted context and handling specifications were excluded. |
| W5 | unresolved | The draft cites Army ATP 3-50.21 (2018) only. Its body is protected. No independently matched installed public comparator was found for this item. The stated extinguishment exception lacks a verified fuel-specific public source. |

The quantitative distance and warning set were logged without retaining operational instructions.

### food-storage-animals-camp

**Items.** 5 scope, 1 unresolved, 5 supported.
**Quote provenance.** 9 total, 4 bounded source text, 5 source out of scope.

- Source out of scope at Q1–Q5.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A3 | supported | Army ATP 3-50.21 Survival (2018) PDF pp.76–77 gives cleaning/storage cautions and attraction risk at a sleeping shelter. Army ATP 4-25.12 C2 (2025) pp.30,104 corroborates food/garbage pest prevention for field sites. |
| A2, A4–A5, A7 | scope | Army ATP 3-50.21 (2018) PDF pp.76–77 and TC 21-3 Cold Weather Operations (2025) p.105 address general scavengers or small animals. The latter's height is explicitly limited to small animals. No installed matched primary bear-storage standard was located, and the storage branches require local species and site conditions. |
| A6 | scope | Army ATP 3-50.21 Survival (2018) PDF p.76 has field pest exclusion, with Army ATP 4-25.12 C2 (2025) p.104 supporting sealed pest-resistant practice. The older field example has no verified bear, food-temperature or contamination guarantee. |
| A8–A10 | supported | Army TC 4-02.3 Field Hygiene and Sanitation (2015) PDF p.16 and ATP 4-25.12 C2 (2025) pp.30,104 support separating food from living spaces, refuse control, and rodent-resistant containers under field hygiene. |
| C1 | unresolved | Army ATP 3-50.21 (2018) pp.76–77 and TC 21-3 (2025) p.105 establish narrower small-animal/general field guidance. No directly matched official bear-storage document was located in the installed authorities searched, so the negative finding is bounded to that catalog. |

Bear-country equipment and site-specific rules remain unresolved. No field storage method details reproduced.

### fracture-splinting

**Items.** 5 scope, 16 supported.
**Quote provenance.** 22 total, 19 bounded source text, 3 unresolved text.

- Unresolved text at Q1, Q3, Q15.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A3 | supported | MedlinePlus Broken Bone 000001.htm Symptoms and First Aid and WHO Basic Emergency Care 2018 Trauma physical pp. 170–173 distinguish suspicion signs, urgent distal circulation loss, and definitive assessment for open fracture. |
| A4–A6 | supported | MedlinePlus 000001.htm First Aid and WHO Basic Emergency Care physical pp. 170–173 support avoiding spinal movement unless necessary, managing immediate life threats, covering open wounds, and immobilizing before movement when safe. |
| A7 | scope | MedlinePlus 000001.htm First Aid addresses swelling, distal checks and limiting disturbance. General removal of tight items should not disturb a fracture. Boot removal and retained stabilizing items need their specific injury and transport context. |
| A8–A10 | supported | MedlinePlus 000001.htm First Aid and WHO Basic Emergency Care physical pp. 170–173 support distal circulation checks, support of adjacent joints when suitable, and padding. Buddy support depends on uncomplicated digit injury. |
| A11 | scope | MedlinePlus 000001.htm public first aid discourages straightening. WHO Basic Emergency Care physical pp. 170–173 provides an exceptional provider decision when circulation is severely compromised. Adding a good-pulse condition can wrongly imply ordinary lay realignment without it. |
| A12 | scope | Army ATP 4-02.11 2026 physical p. 138 specifies at least four ties in its field splint training configuration. MedlinePlus 000001.htm and WHO Basic Emergency Care physical pp. 170–173 use suitable secure support and recheck without a universal count for all injuries or equipment. |
| A13 | supported | MedlinePlus 000001.htm and WHO Basic Emergency Care physical pp. 170–173 support repeated distal perfusion checks and avoiding loss of circulation from constriction. Persistent loss of perfusion is urgent. |
| A14 | scope | Army ATP 4-02.11 2026 chapter 8 Fractures discusses visible fingers and arm sling positioning in specific injuries. MedlinePlus 000001.htm supports checking distal circulation without establishing a single hand elevation for every upper-limb fracture. |
| A15 | supported | MedlinePlus 000001.htm First Aid and WHO Basic Emergency Care physical pp. 170–173 support rechecking distal status after immobilization. |
| W1–W5 | supported | MedlinePlus 000001.htm First Aid distinguishes avoiding motion, pressure on exposed bone and realignment; WHO Basic Emergency Care physical pp. 170–173 and Army ATP 4-02.11 physical p. 138 add adequate padding, nonconstricting support and repeat circulation checks. |
| C1 | scope | MedlinePlus 000001.htm covers public immobilization. WHO Basic Emergency Care physical pp. 170–173 allows a narrowly indicated provider adjustment when perfusion is threatened. Those do not establish routine public traction. |

Comparison is for immediate care, with no military evacuation practice used to set public thresholds.

### frostbite-treatment

**Items.** 1 scope, 1 protected, 20 supported.
**Quote provenance.** 21 total, 16 bounded source text, 1 cache only, 4 source out of scope.

- Cache only at Q5.
- Source out of scope at Q8–Q9, Q18, Q21.
- Sweep candidate location overlaps at Q1, Q13 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 191), Q12, Q15, Q17 (JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf p. 3), Q11 (JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf p. 6).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A6 | supported | Army TB MED 508 (2026), physical pp. 37, 41 and 50–51, and Army ATP 4-02.11 (2026), pp. 191–192, support shelter, hypothermia priority, clothing/jewelry removal, no refreezing, deep-injury indicators and the field table's one-to-two-hour delayed-care comparison. |
| A7 | scope | Army TB MED 508 (2026), pp. 50–51, verifies the greater-than-two-hour conditional field pathway. The cited older cold-weather manual body was not opened, and the apparent alternative must not be generalized across care setting or refreezing risk. |
| A8–A11 | supported | Army TB MED 508 (2026), pp. 50–51, supports the bath method, soft/pliable endpoint, approximate time, two printed ranges, thermometer and alternate passive method. JTS Frostbite (2017), pp. 3 and 6, prints the warmer range. Army ATP 4-02.11 (2026), p. 191, uses qualitative warm-not-hot language. Reported temperature figures are explicitly attributed, not a merged interval. |
| A12 | supported | Army TB MED 508 (2026), pp. 50–51, and Army ATP 4-02.11 (2026), pp. 191–192, support rewarming pain, analgesic context and consultation. This item provides no dose. |
| A13–A15 | supported | Army TB MED 508 (2026), pp. 50–51, supports dry coverings, protecting thawed tissue, limited walking distinction and medical follow-up; ATP 4-02.11 (2026), pp. 191–192, corroborates urgent protective care. |
| W1–W6 | supported | Army TB MED 508 (2026), pp. 50–51, and Army ATP 4-02.11 (2026), pp. 191–192, support no rubbing, snow/overheating or uncontrolled heat, rewarming injury awareness and avoidance of tobacco/alcohol. JTS Frostbite (2017), p. 3, is corroborative but not the newer water-temperature authority. |
| C1 | protected | Composite conflict includes medication regimens and excluded source-body details. Public temperature and refreezing distinctions were reviewed separately in A4 and A7–A10. |

### go-kit-contents

**Items.** 3 scope, 18 supported.
**Quote provenance.** 8 total, 4 bounded source text, 4 unresolved text.

- Unresolved text at Q1–Q3, Q8.
- Sweep candidate location overlaps at Q4 (Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf p. 39).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | FEMA Are You Ready (2020) physical pp.20,22 supports the one-gallon-per-person-day emergency stock and location-sensitive duration options, plus its preference for commercially bottled kit water. |
| A2 | scope | Army ATP 4-25.12 C2 (2025) physical p.39 confirms the range for a soldier on normal duties in hot/dry climate. This is an exertion and occupational drinking estimate, distinct from FEMA household kit stock on p.20. |
| A3–A9 | supported | FEMA Are You Ready physical pp.17,20 supports nonperishables, evacuation cash, battery/hand-crank radio and tone-alert weather radio, light, first-aid kit, whistle and well-fitting respirators in its emergency setting. |
| A10 | scope | FEMA Are You Ready physical p.20 lists the tool but separately makes utility shutdown conditional on damage, instruction and individual utility procedures. A kit-tool entry does not establish permission to shut off utility service. |
| A11–A13 | supported | FEMA Are You Ready physical pp.20–21 provides the opener/map guidance and optional personal, infant/pet, documentation, weather and hygiene items. |
| A14–A20 | supported | FEMA Are You Ready physical pp.13,17,20–21 supplies winter/vehicle additions, carryable storage, accessible placement, separately scoped 24-hour work/vehicle supplies, six-month kit review, and evacuation with the kit. Determine extra requirements from individual circumstances. |
| C1 | scope | FEMA Are You Ready physical p.20 and Army ATP 4-25.12 C2 (2025) p.39 describe distinct household stock and hot/cold duty estimates. The figures are not competing requirements for a universal kit. |

FEMA 2020 is the most directly matched installed household kit source located.

### ground-to-air-signals

**Items.** 14 protected.
**Quote provenance.** 17 total, 16 source out of scope, 1 card quotation out of scope.

- Source out of scope at Q1–Q11, Q13–Q17.
- Card quotation out of scope at Q12.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A12 | protected | Field signaling, placement or aviation method backed by the protected Army manuals or tied to those procedures. Card inventory and source metadata only. |
| W1 | protected | Fuel and smoke precaution is tied to a field signaling procedure in the protected Army manuals. EPA Wildfire Smoke At Risk (2026), p. 1, supplies general exposure evidence without establishing this method's safety. |
| C1 | protected | Military and route-specific signals and quantities remain out of scope. FEMA P-2064 (2020), p. 18, separately addresses disaster communication planning, and its public claim cannot resolve field signaling assumptions. |

The FEMA comparison covers communication in public disaster planning only.

### head-injury-warning-signs

**Items.** 4 scope, 7 supported.
**Quote provenance.** 14 total, 13 bounded source text, 1 unresolved text.

- Unresolved text at Q10.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A4 | supported | MedlinePlus Head Injury First Aid 000028.htm Symptoms and Emergency help supports urgent changes in consciousness, confusion, seizure, vomiting, fluid or blood leakage, and high-risk skull injury. Those signs guide triage and do not independently diagnose a particular lesion. |
| A5 | scope | MedlinePlus Head Injury 000028.htm and Concussion Adults Discharge 000126.htm recognize delayed symptoms and concussion without loss of consciousness. The broad “most” frequency claim is not needed for triage and was not independently quantified in these local public articles. |
| A6 | scope | MedlinePlus Concussion Adults Discharge 000126.htm gives post-evaluation sleep instructions based on the provider's advice. It cannot justify a universal scheduled waking rule for every injury, acute observation setting or patient. |
| W1–W2 | supported | MedlinePlus 000028.htm First Aid advises minimizing motion if spinal injury is possible and avoiding oral intake in serious acute head injury before help. |
| W3 | scope | MedlinePlus 000126.htm discusses clinician-directed use of medicines after assessment, while 000028.htm focuses on acute emergency care. The medicine warning must retain the stage and effects on responsiveness. |
| W4 | supported | MedlinePlus 000028.htm First Aid advises leaving an embedded object in place. |
| W5 | scope | MedlinePlus 000028.htm First Aid cautions against pressure over a suspected skull fracture. Raising the head, extra wound care and any movement need to preserve airway and suspected spine-injury conditions. |

An evaluated concussion discharge plan has a different time frame from observing someone with acute emergency red flags.

### heat-exhaustion-treatment

**Items.** 1 stale, 2 scope, 1 protected, 9 supported.
**Quote provenance.** 13 total, 12 bounded source text, 1 unresolved text.

- Unresolved text at Q11.
- Sweep candidate location overlaps at Q4–Q5 (HHS-Ships-Medicine-Chest-2003-kit-trim.pdf p. 48).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | scope | Army ATP 4-02.11 (2026), pp. 188–189, supports most signs and escalation for disorientation. JTS prolonged care (2021), p. 24, describes normal mental status, but Army TB MED 507 (2022), pp. 45–46, describes transient mild cognition changes in some patients. A categorical normality rule is too broad. |
| A2–A7 | supported | Army ATP 4-02.11 (2026), pp. 188–189, supports progression, retreat from heat, rest, cooling, alert-person sip guidance and its specific 30-minute or deterioration escalation. Army TB MED 507 (2022), pp. 50–51, and installed NWS Heat Cramps, Exhaustion, Stroke lines 23–29 independently support cooling and follow-up, with distinct clocks. |
| A8 | stale | HHS Ship's Medicine Chest (2003), p. 48, is the blanket several-day source. Army TB MED 507 (2022), pp. 61–62, instead places return to exertion in a severity/evaluation context. No newer universal several-day prohibition was verified. |
| W1, W3–W4 | supported | Army ATP 4-02.11 (2026), pp. 189–190, and Army TB MED 507 (2022), pp. 50–51 and 57, support rapid escalation for changed cognition or repeated vomiting and retain safe oral-intake criteria. |
| W2 | scope | FEMA Are You Ready (2020), physical p. 11, and installed NWS heat lines 31–35 give public no-drink advice for suspected stroke. TB MED 507 (2022), pp. 51 and 57, describes selected supervised clinical situations. Attribution alone does not make them interchangeable. |
| C1 | protected | Contains quantitative intake regimens and excluded source-body comparisons. Public escalation and intake role evidence is assessed separately. |

### heat-stroke-signs-treatment

**Items.** 6 scope, 12 supported.
**Quote provenance.** 24 total, 22 bounded source text, 2 unresolved text.

- Unresolved text at Q3, Q8.
- Sweep candidate location overlaps at Q10 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 190), Q7, Q24 (HHS-Ships-Medicine-Chest-2003-kit-trim.pdf p. 48).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A6 | supported | Army TB MED 507 (2022), pp. 23–24, 46–47 and 50–52, and Army ATP 4-02.11 (2026), pp. 189–190, support altered mentation and other signs, the stated rectal finding as a sign rather than a required diagnosis, varied sweating, rapid help, removal from heat and clothing measures. |
| A7 | scope | Army TB MED 507 (2022), pp. 51–53, discusses field expedient cooling including natural water in an occupational setting. Army ATP 4-02.11 (2026), p. 190, supports immediate cooling methods. The uncontrolled-water example cannot be generalized without responder, airway and environmental precautions. |
| A8 | supported | Army TB MED 507 (2022), pp. 46 and 51–52, explicitly cautions against delay for assessment or measurement and emphasizes rapid cooling. |
| A9 | scope | FEMA Are You Ready (2020), p. 11, and NWS Heat Cramps, Exhaustion, Stroke lines 31–35 give public no-drink advice. Army TB MED 507 (2022), pp. 51 and 57, describes selected supervised oral intake and airway risk in a different setting. |
| A10 | scope | Army TB MED 507 (2022), pp. 51 and 56, emphasizes airway monitoring and the aspiration concern. NWCG IRPG (2025), p. 127, limits side placement to a breathing patient without suspected spinal injury. The card's blanket posture must carry those conditions. |
| A11 | scope | Army TB MED 507 (2022), physical p. 57, gives the stated temperature endpoint and monitoring in hospital care. Field cooling and prehospital care on pp. 51 and 55 do not establish a universal lay stopping rule. |
| A12 | supported | Army TB MED 507 (2022), physical p. 55, describes the cited continued iced-sheet procedure during transport until definitive care, under its trained-responder conditions. |
| A13 | scope | Army ATP 4-02.11 (2026), pp. 94–95, gives clinical/trained CPR context. Installed MedlinePlus adult CPR 000013 (2023), line 115, limits pulse checking to health professionals. Being trained in CPR does not alone define the pulse-assessment role. |
| W1–W4 | supported | Army TB MED 507 (2022), pp. 50–52 and 57–58, covers oral-intake limitations, antipyretic concerns, early cooling and delayed organ injury, with Army ATP 4-02.11 (2026) pp. 189–190 corroborating urgent response. |
| C1 | scope | Army TB MED 507 pp. 46–47, 51, 57 and Army ATP 4-02.11 (2026) pp. 189–190 verify the important modern role distinctions. Combining hospital thresholds, field cooling and historic definitions remains scope-limited. The excluded survival reference was not checked. |

### hypothermia-signs

**Items.** 4 scope, 10 supported.
**Quote provenance.** 14 total, 11 bounded source text, 2 unresolved text, 1 source out of scope.

- Unresolved text at Q6, Q10.
- Source out of scope at Q2.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A5, A7–A8 | supported | Army TB MED 508 (2026), physical pp. 63–66, and Army ATP 4-02.11 (2026), pp. 103–104, corroborate early and worsening symptom groups, shivering as a warning rather than diagnosis alone, and wet-exposure risk above freezing. |
| A6 | scope | Army TB MED 508 (2026), pp. 64–66, 75–76, distinguishes variable severe presentations. HHS p. 44 lists separate signs. The card's combined-rule interpretation could be mistaken for requiring all of them. |
| A9 | scope | Army TB MED 508 (2026), p. 75, confirms the numerical slow breathing and pulse examples and prolonged assessment in severe cold. MedlinePlus adult CPR 000013 (2023), line 115, restricts pulse checks to health professionals. Those detection rules cannot generalize to lay assessment. |
| W1–W2 | supported | Army TB MED 508 (2026), pp. 75–76 and 115, supports urgent evacuation and absent shivering as a warning requiring escalation in hypothermia. |
| W3 | scope | Army TB MED 508 (2026), pp. 63–66, supports variable presentation and vulnerability. The exact two-population reliability claim rests on the older HHS p. 44 wording and was not reproduced as a current universal rule. |
| W4 | supported | Army TB MED 508 (2026), p. 66, supports caution before pronouncement in profound cold. This is a resuscitation principle, not authority for lay pronouncement. |
| C1 | scope | Army TB MED 508 (2026), pp. 63–66, and Army ATP 4-02.11 (2026), pp. 103–104, support distinct core and symptom conventions, and HHS pp. 44–45 supplies older bands. Not all named old ranges were independently verified and gated material was excluded. The combined severe-sign reading is not required by the newer guide. |

### hypothermia-treatment

**Items.** 7 scope, 13 supported.
**Quote provenance.** 20 total, 18 bounded source text, 2 unresolved text.

- Unresolved text at Q12, Q14.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A9, A13 | supported | Army TB MED 508 (2026), physical pp. 75–76 and 114–115, and Army ATP 4-02.11 (2026), pp. 104–106, support escalation, removal from exposure, replacement of wet clothing, ground/whole-body insulation with face clear, criteria for supervised oral intake, effective shivering in responsive patients, gentle movement and urgent supine evacuation. |
| A10 | scope | Army TB MED 508 (2026) p. 76 describes trained external heat selection and shivering/vasodilation qualifiers. HHS p. 219 has an older maritime role, while ATP 4-02.11 (2026) p. 104 gives the awaiting-help boundary. These are not blanket alternatives in the same responder setting. |
| A11–A12 | scope | Army TB MED 508 (2026), physical pp. 75–76, confirms the prolonged severe-cold assessment, printed slow vital-sign examples and need to distinguish true absence. Installed MedlinePlus adult CPR 000013 (2023), line 115, restricts pulse checking to health professionals. Unresponsiveness alone is not the severe-cold/professional context. |
| W1 | scope | HHS p. 44 and Army TB MED 508 (2026), p. 75, support aspiration and alertness precautions. Absence of shivering alone is not a generally verified swallowing criterion. This stricter part derives from older maritime guidance. |
| W2 | scope | HHS pp. 44 and 219 warns against hot baths and exercise in defined cold circumstances. Army TB MED 508 (2026), pp. 75–76, differentiates stable patients, active external rewarming and clinical transport. The role and recognized severity must stay attached. |
| W3–W4 | supported | Army ATP 4-02.11 (2026), p. 104, supports avoiding specified substances. JTS Hypothermia (2023), p. 5, and TB MED 508 (2026), pp. 75–76, support insulating skin from warming devices in trained care. |
| W5 | scope | Army TB MED 508 (2026), p. 76, supports the physiological risk when circulation persists. Installed MedlinePlus adult CPR 000013 (2023), line 115, restricts pulse checking to health professionals. The warning does not create a lay rule. |
| W6 | supported | Army TB MED 508 (2026), p. 66, supports caution against pronouncement in profound hypothermia before rewarming. |
| C1 | scope | Army TB MED 508 (2026), pp. 66 and 75–77, Army ATP 4-02.11 (2026), p. 104, and HHS pp. 44 and 219, describe different levels of care, symptom conditions and occupational roles. The named older/gated source details were not independently validated. Public CPR role remains unresolved in the card. |

NWS During Extremely Cold Weather line 62 is an independently flagged CPR omission and cannot repair the role problem.

### insect-sting-bite-care

**Items.** 2 scope, 11 supported.
**Quote provenance.** 14 total, 13 bounded source text, 1 unresolved text.

- Unresolved text at Q9.
- Sweep candidate location overlaps at Q10 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 102).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | supported | Army ATP 4-02.11 (2026), physical pp. 101–102 and 180–181, supports symptom recognition, escalation, and qualified use of an available auto-injector in the separate severe reaction pathway. The linked dosing card was not assessed here. |
| A3–A8 | supported | Army ATP 4-02.11 (2026), pp. 181 and 184–185, supports separation from ongoing stings, prompt stinger care, simple hygiene, the stated local cooling duration and frequency, labelled OTC symptom relief and avoiding scratching. The technique must not delay removal. |
| A9 | supported | Army ATP 4-02.11 (2026), pp. 184–185, supports tick removal and bite-site cleaning in that context. |
| W1 | scope | Army ATP 4-02.11 (2026), pp. 180–181, includes risk and immediate evaluation in a service-member setting. Installed MedlinePlus Insect bites and stings 000033, first-aid section, separates ordinary low-severity bites from medical emergencies. Its wording does not warrant clinician examination for every mild incident. |
| W2–W3 | supported | Army ATP 4-02.11 (2026), pp. 181 and 185, supports worsening/uncertain or systemic post-tick escalation. Installed MedlinePlus Insect bites and stings 000033 corroborates severe systemic escalation. |
| C1 | scope | Army ATP 4-02.11 (2026), pp. 101–102 and 180–185, and WHO–ICRC BEC (2018), pp. 25 and 202, support severe-reaction handling but with distinct roles. The universal clinician caution is broader than public first-aid scope, and no universal numeric count for dangerous stings was verified. |

### latrine-cat-hole

**Items.** 6 scope, 4 supported.
**Quote provenance.** 15 total, 11 bounded source text, 2 unresolved text, 2 source out of scope.

- Unresolved text at Q6, Q9.
- Source out of scope at Q1–Q2.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A3 | scope | Army ATP 3-50.21 Survival (2018) pp.53–54 and Army ATP 4-25.12 C2 (2025) pp.29,80,84 place the fallback and setbacks in survival/unit waste management with different baselines. No universal civilian setbacks or right to use this method were established. |
| A4 | supported | Army ATP 4-25.12 C2 (2025) physical p.80 expressly excludes reaching groundwater or allowing drainage into it. This establishes the contamination-prevention qualifier without establishing local permission. |
| A5–A6 | scope | Army ATP 4-25.12 C2 (2025) p.84 binds the dimensions and closure to a moving-unit scenario, adjacent to the US field restrictiveness statement. It supplies no universal civilian specification. |
| A7 | supported | WHO–UNICEF Community Hand Hygiene Executive Summary (2025) physical p.3 supports hygiene after toileting/handling feces, with handrub conditional on hands not visibly dirty. Army ATP 4-25.12 C2 (2025) p.29 supports providing stations at latrines. |
| W1–W2 | supported | Army ATP 4-25.12 C2 (2025) pp.80,84 and Army TC 4-02.3 (2015) p.15 support the stated military scope and the need for compliance with governing rules. No parcel-specific civilian rules were verified. |
| C1 | scope | Army ATP 3-50.21 (2018) physical p.53, Army ATP 4-25.12 C2 (2025) pp.29,80,84, and TB MED 593 (2006) p.33 use scenario-specific field measures. Do not collapse distance unit, water source, billeting and food-operation setbacks or transfer them to civilian sites. |

This is a military-to-civilian scope finding. No site-specific policy or construction instructions reproduced.

### lightning-safety

**Items.** 2 stale, 2 scope, 8 supported.
**Quote provenance.** 10 total, 9 bounded source text, 1 unresolved text.

- Unresolved text at Q5.
- Sweep candidate location overlaps at Q1–Q4 (FEMA-Are-You-Ready-P-2064-2020.pdf p. 15).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A3–A7, A9 | supported | FEMA Are You Ready (2020), physical p. 15, supports substantial shelter, enclosed metal-topped vehicle, unsafe shelter exclusions, water exit, first-thunder precautions, plumbing/corded-phone avoidance and secondary line/tree hazards. NOAA Knows Lightning (2014), p. 2, corroborates public shelter and wait context. |
| A2 | stale | Whole-kit sweep unit 14 confirmed newer relevant installed coverage omitted by the gap claim. NOAA Knows Lightning (2014), physical p. 2, says no outdoor place is safe; NWCG IRPG (2025), p. 33, separately includes occupational last-resort precautions and is not a public equivalent. |
| A8 | scope | FEMA Are You Ready (2020), p. 15, states this timing, while NOAA Knows Lightning (2014), p. 2, explicitly says not to touch electrical equipment or cords during the storm. The timing must distinguish advance preparation and the active lightning hazard. |
| W1 | supported | Army ATP 4-02.11 (2026), physical p. 131, identifies potential neurologic, respiratory and cardiac effects together in the lightning/electrical injury section. |
| W2 | scope | Army ATP 4-02.11 (2026), pp. 131–132 and 94–95, addresses evaluation and resuscitation in trained response. Installed MedlinePlus adult CPR 000013 (2023) supplies public CPR role distinctions. The linked draft remains a dependency. |
| C1 | stale | NOAA Knows Lightning (2014), p. 2, NWCG IRPG (2025), p. 33, and FEMA p. 15 disprove the claimed document inventory gap. FEMA and NOAA also differ in handling cords in an active storm. No role-neutral lightning CPR protocol was established from the cited burn passage. |

### lost-what-to-do

**Items.** 3 scope, 4 unresolved, 5 protected, 3 supported.
**Quote provenance.** 18 total, 1 unresolved text, 17 source out of scope.

- Unresolved text at Q17.
- Source out of scope at Q1–Q16, Q18.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A6 | unresolved | FEMA P-2064 (2020), pp. 18–19, covers coordinated household disaster plans. A matched civilian wilderness incident source for the claimed universal group conduct and group separation conditions was not identified. |
| A2 | scope | MedlinePlus Head injury, first aid and immediate-help sections, notes urgent warning signs including altered consciousness. A generic delay could conflict with urgent care or immediate environmental danger. Draft's Army attribution is protected. |
| A3–A5, A10 | protected | Route selection and field signaling procedures rely on protected Army Survival (2018) and Cold Weather (2025) materials. Inventory and citation metadata only. |
| A7 | scope | FEMA P-2064 (2020), pp. 16–17, distinguishes structure suitability in tornado and winter hazards. Army TB MED 508 (2026), pp. 70 and 75, distinguishes wet and cold insulation conditions. Weather protection alone leaves these separate conditions unresolved. |
| A8 | scope | USFA Seguridad contra el monóxido de carbono, p. 1, and FEMA P-2064 (2020), p. 17, establish enclosed combustion and ventilation risk. FEMA's outdoor guidance on that page specifically names generators and grills. Distinguish cooking equipment and use setting from shelter heating. The embedded field ignition method remains outside scope. |
| A9 | unresolved | FEMA P-2064 (2020), pp. 20–21, covers stocked household supplies, not an incident-specific limit on drinking. No matched public authority was identified for the directive's blanket rationing implication. |
| A11 | unresolved | No matched public wilderness rescue source checked for the rest and food directive. It does not address swallowing status or potentially urgent evacuation. |
| A12 | supported | Army TB MED 508 (2026), pp. 10–11 and 47, specifically requires buddy monitoring under cold conditions and includes it in risk controls. Relevant finding is monitoring, not a diagnostic threshold. |
| A13 | supported | FEMA P-2064 (2020), p. 17, gives the same trapped-vehicle winter-storm condition. |
| W1 | supported | FEMA P-2064 (2020), p. 17, advises avoiding driving in winter storms. That is the matched travel condition. |
| C1 | protected | Source metadata checked for the route, signaling and military material. The card's restrictions and availability claims do not constitute a systematic search finding. |

The sole declared FEMA quote, Q17, has an unresolved full-text match. The corresponding instruction is independently corroborated at FEMA P-2064 p. 17.

### nuclear-detonation-first-actions

**Items.** 4 scope, 12 supported.
**Quote provenance.** 19 total, 12 bounded source text, 1 cache only, 6 unresolved text.

- Cache only at Q18.
- Unresolved text at Q3, Q11–Q15.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A3–A4, A7, A9, A11–A12 | supported | FEMA First 72 Hours (2023), physical pp. 16 and 19, FEMA Are You Ready (2020), p. 13, and FEMA Planning Guidance (2022), pp. 53, 56–57 and 75–77, support public immediate cover, interior shelter, external contamination cleanup, pet cleanup, staying put and uncovered-food avoidance. |
| A2 | scope | FEMA First 72 Hours (2023), p. 16, supplies a stated public message audience and unsafe-building exception. Do not read the geographic audience as a safe/unsafe cutoff or a precise hazard prediction. |
| A5 | supported | FEMA public Are You Ready (2020), p. 13, Planning Guidance (2022), pp. 75–77, and First 72 Hours (2023), pp. 16, 19 and 58–59, support the attributed duration figures in their respective public, planning and alert settings. Official instructions remain controlling. |
| A6 | scope | FEMA First 72 Hours (2023), p. 16, and Planning Guidance (2022), pp. 76–77, recognize imminent safety and official direction exceptions. General routing and exposure-path selection were not evaluated. The clause does not authorize default self-evacuation. |
| A8 | supported | FEMA Planning Guidance (2022), pp. 53 and 56–57, describes its approximate particle analogy and prompt decontamination protection, not a method for determining whether fallout is present. |
| A10 | scope | FEMA Planning Guidance (2022), pp. 53 and 56–57, supports following instructions and battery-radio usefulness. It does not guarantee any specific communications device remains operational. |
| W1 | supported | FEMA Planning Guidance (2022), physical pp. 53 and 77, and First 72 Hours (2023), p. 16, support local variability, the cited timing as an estimate, and early invisible hazard. |
| W2 | supported | FEMA Planning Guidance (2022), pp. 76–77, and First 72 Hours (2023), pp. 16 and 19, strongly discourage unguided evacuation unless immediate safety requires movement. |
| W3 | supported | FEMA Planning Guidance (2022), physical p. 31, and First 72 Hours (2023), p. 16, support basic immediate civilian shielding when no safe structure can yet be reached. This is not a construction or offensive scenario. |
| C1 | scope | FEMA 2020 p. 13, 2022 pp. 75–77, and 2023 pp. 16, 19, 58–59 verify differing public, planning and alert formulations. The older scenario-specific gated source was excluded and should not govern a general public duration. |

### oral-rehydration-solution

**Items.** 1 stale, 5 scope, 6 supported.
**Quote provenance.** 12 total, 12 bounded source text.

- Sweep candidate location overlaps at Q12 (Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf p. 86).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | scope | JTS Nursing Interventions PCC (2025) physical p.9 supplies the simple resource-limited option and a range for the sweetener, whereas Army TB MED 507 (2022) p.40 uses a US quart. The containers differ by about 5.4% in volume relative to a quart and are not an exact substitute. WHO Pediatric Diarrhoea (2024) p.13 specifically recommends low-osmolarity ORS in its indicated child population. |
| A3–A4 | supported | CDC Yellow Book 2024 Travelers’ Diarrhea Oral Rehydration Therapy specifies packaged salts and the indicated volume under its condition. WHO Pediatric Diarrhoea (2024) p.13 and NHS Dehydration 2026 ll.71–81 support indicated rehydration solution. JTS Nursing PCC p.9 ranks the improvised alternative below a commercial formulation. |
| A5 | scope | HHS Ships Medicine Chest (2003) PDF p.367 supplies the 3–4-hour urination check and small sips in its cholera section. CDC Yellow Book 2024 Cholera Treatment and MedlinePlus 000303.htm Treatment support adequate oral or IV fluid according to severity, without making the fixed interval a universal success criterion. |
| W1–W3 | supported | WHO–ICRC BEC (2018) PDF pp.37,120, NHS Dehydration 2026 ll.84–116, and CDC Yellow Book 2024 Cholera Clinical Presentation/Treatment support swallow-safety triage, child danger signs, and severe dehydration and shock escalation. |
| W4 | scope | WHO Pediatric Diarrhoea (2024) physical pp.13,34 and UKHSA Shigella 2026 ll.61–65 support urgent bloody-diarrhea assessment and condition-specific treatment. Stool blood/mucus does not determine IV need by itself. |
| W5 | stale | HHS Ships Medicine Chest physical p.368 gives the older maritime interval. MedlinePlus Diarrhea 003126.htm When to Contact a Medical Professional calls for earlier review when symptoms do not improve in children or adults. NHS Dehydration ll.84–116 provides urgent escalation irrespective of duration. |
| W6 | supported | Army FM 7-22 (2020) PDF p.86 cautions against everyday ORS use. NHS Dehydration 2026 ll.71–81 and WHO Pediatric Diarrhoea 2024 p.13 reinforce its indication-specific role. |
| C1 | scope | JTS Nursing PCC 2025 p.9, JTS Burn 2017 p.7, JTS Sepsis 2020 p.9, Army TB MED 507 2022 p.40, and HHS Ships Medicine Chest p.362 differ in resources, water volume, addends, and clinical context. The newest public peers establish packet preference and hydration indication, not equivalence among historical home formulations. |

No mixing or medication instructions reproduced. Distinguish dilution, formulation and high-volume loss conditions.

### potassium-iodide-radiation

**Items.** 7 scope, 5 protected, 4 supported.
**Quote provenance.** 24 total, 21 bounded source text, 2 cache only, 1 unresolved text.

- Cache only at Q7–Q8.
- Unresolved text at Q24.
- Sweep candidate location overlaps at Q8, Q10, Q16–Q18 (FDA-Potassium-Iodide-Guidance-2001.pdf p. 10), Q4, Q6–Q7, Q20 (FDA-Potassium-Iodide-Guidance-2001.pdf p. 9), Q2, Q15 (FDA-Potassium-Iodide-QA-2002.pdf p. 6), Q5, Q9, Q11–Q12, Q19 (FDA-Potassium-Iodide-QA-2002.pdf p. 7), Q13–Q14 (FDA-Potassium-Iodide-QA-2002.pdf p. 8), Q21 (FDA-Potassium-Iodide-QA-2002.pdf p. 9).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | supported | FDA Potassium Iodide Guidance (2001), physical pp. 8 and 12, and installed MedlinePlus Potassium iodide a611043, radiation-emergency use, support thyroid-specific protection and retaining other public countermeasures. |
| A3 | scope | FDA Guidance (2001), physical p. 11, supports the attributed three-to-four-hour protective window. Installed MedlinePlus a611043 ties use to official direction, and no clock should be treated as independent authorization or unrestricted eligibility. |
| A4 | scope | FDA Guidance (2001), p. 10, discusses approximate duration and repeat dosing in regulated exposure conditions. Installed MedlinePlus a611043 explicitly retains official direction. Populations requiring exceptions cannot be subsumed in a generic daily rule. |
| A5–A8 | protected | Population-specific medication dosing, product preparation or dosage selection outside this audit. |
| A9–A11 | scope | FDA Guidance (2001), pp. 9–10, and installed MedlinePlus a611043 support age, pregnancy/lactation and newborn distinctions, while official assessment and repeat-use exceptions must remain in place. The original FDA threshold tables were previously flagged and the 2002 Q&A is a draft, making blanket public directives unsupported. |
| A12 | supported | FDA Guidance (2001), pp. 10–12, and installed MedlinePlus a611043 support protecting food and avoiding unsupervised ongoing use. |
| W1 | supported | FDA Guidance (2001), pp. 8 and 12, and MedlinePlus a611043 document the protection's limited organ and material scope. |
| W2–W3 | scope | FDA Guidance (2001), physical pp. 9–11, and installed MedlinePlus a611043 distinguish allergy, selected comorbidities and circumstances rather than a uniform exclusion across all thyroid disease. This is public eligibility framing, not individual prescribing. |
| C1 | protected | Composite conflict contains individualized schedules, numeric dosing/boundaries and product preparation. Prior sweep unit 04 independently found FDA original/cached boundary differences and draft markings. |

Preserve official public-health direction and do not infer dose or individual eligibility.

### river-crossing

**Items.** 2 scope, 13 protected, 3 supported.
**Quote provenance.** 23 total, 19 source out of scope, 4 card quotation out of scope.

- Source out of scope at Q3–Q20, Q23.
- Card quotation out of scope at Q1–Q2, Q21–Q22.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | NWS Flood Safety (2024), pp. 1–2, and FEMA P-2064 (2020), p. 12, corroborate the specific warning about floodwater and misleading depth cues. The cited illustrations are danger examples without a safe crossing threshold. |
| A2–A13 | protected | River route selection, measurement and crossing procedures are outside this lane's route-calculation scope. Supporting field techniques cite protected Army ATP 3-50.21 (2018). |
| W1 | supported | FEMA P-2064 (2020), p. 12, warns against entry and addresses especially dangerous rapidly rising water. NWS Flood Safety (2024), pp. 1–2, similarly excludes walking and driving into floodwater. |
| W2 | supported | Army TB MED 508 (2026), p. 24, establishes involuntary gasping and drowning risk following sudden cold-water immersion. The older HHS (2003) p. 215 describes the same initial reflex. |
| W3 | scope | Army TB MED 508 (2026), p. 75, expressly presents the numerical mnemonic as a heuristic with approximations. P. 24 gives a broader physiological response interval. HHS (2003), pp. 216 and 223, likewise describes variability. First-minute mortality language repeats the mnemonic narrative and lacks a separately checked epidemiologic estimate for this card context. None supplies an individual time guarantee. |
| W4 | protected | Ice crossing method or route condition lies outside Lane D route scope. |
| C1 | scope | FEMA P-2064 (2020), p. 12, and NWS Flood Safety (2024), pp. 1–2, address floodwater. Army TB MED 508 (2026), pp. 24 and 75, addresses cold immersion physiology. Neither public check substantiates an ordinary stream crossing technique. Remaining route claims were left outside scope. |

Floodwater and accidental immersion are independently assessed. Protected crossing methods and the five public/historic quote attachments on route and signaling cards are accounted for in quote coverage.

### shelter-site-selection

**Items.** 3 scope, 4 unresolved, 6 protected, 8 supported.
**Quote provenance.** 22 total, 1 bounded source text, 3 unresolved text, 18 source out of scope.

- Unresolved text at Q20–Q22.
- Source out of scope at Q1–Q18.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A11, A14–A16 | protected | Shelter construction, preparation, positioning or numerical orientation outside this evidence pass. |
| A2, A6, A9, A13 | unresolved | Exact materials/terrain, thermal-site, signaling-and-resupply or forest preference claims rely on unreviewed gated bodies. FEMA 2020 physical pp. 10–13 addresses named public hazards. It is not a matched source for these precise site claims. |
| A3–A5 | supported | FEMA Are You Ready (2020), physical pp. 10, 12–13 and 15, supports public protection from weather, unstable terrain, flood and falling-object hazards. No construction or route method was evaluated. |
| A7–A8 | supported | Army ATP 4-25.12 (2025), physical pp. 30–31, supports avoiding exposure to insect breeding areas, dense vegetation and contact with insects and other wildlife. This is environmental exposure prevention rather than a specimen guide. |
| A10 | scope | FEMA Are You Ready (2020), physical p. 13, excludes ledges and ravines in landslide conditions, and p. 10 covers avalanche terrain. A general natural-feature recommendation needs a hazard assessment and does not make a particular feature safe. Gated details were not reviewed. |
| A12 | scope | FEMA Are You Ready (2020), p. 10, supports assessing snow and avalanche risks. The stated lee-site preference comes from a gated occupational source, and the public source does not establish a preferred location when loading may create risk. |
| W1–W3 | supported | FEMA Are You Ready (2020), physical p. 10, verifies its stated steepness example and warning signs, p. 13 specifies unsafe landslide terrain, and p. 12 supports seeking high ground for flooding. |
| W4 | protected | Fire and build-specific precautions inseparable from operational shelter material. |
| C1 | scope | FEMA 2020 physical p. 13 limits ledge avoidance to landslide conditions; Army ATP 4-25.12 (2025) p. 31 supports insect habitat separation. Positive site-construction or resource claims from gated source bodies were not checked. |

### shock-recognition-treatment

**Items.** 1 stale, 6 scope, 7 supported.
**Quote provenance.** 11 total, 10 bounded source text, 1 unresolved text.

- Unresolved text at Q2.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | MedlinePlus Shock 000039.htm Symptoms identifies signs such as weakness, pallor, confusion, cool skin and abnormal pulse or breathing. Signs can change with the cause. |
| A2–A3 | scope | MedlinePlus 000039.htm and Bleeding 000045.htm recognize serious shock and hemorrhage signs with immediate bleeding control. A weak pulse and confusion do not specifically establish substantial blood loss outside the relevant trauma history. |
| A4 | supported | MedlinePlus Shock 000039.htm and Bleeding 000045.htm identify possible internal bleeding as an urgent medical indication even without visible bleeding. |
| A5 | supported | MedlinePlus 000039.htm First Aid supports safety, shelter and limiting unnecessary movement, with discrete spinal-injury and airway considerations. |
| A6 | scope | MedlinePlus 000039.htm First Aid constrains elevation to absence of suspected leg, head, neck or spinal injury and when the position is safe and appropriate. A general elevation direction without those conditions is broader. |
| A7 | scope | MedlinePlus 000039.htm First Aid supports loosening restrictive clothing while protecting the person. The particular contamination exception was not established as general shock advice by the installed public article. Contaminated scenes have separate safety and exposure concerns. |
| A8–A10 | supported | MedlinePlus 000039.htm First Aid addresses preventing cooling, reassuring the person, monitoring response and providing indicated aid until help. |
| W1 | supported | MedlinePlus 000039.htm First Aid advises no oral intake during acute shock. |
| W2–W3 | scope | MedlinePlus 000039.htm First Aid excludes elevation with potential leg or spinal injuries and addresses airway-safe positioning if vomiting, subject to spine considerations. A splint alone does not clear elevation, and a blanket turn instruction omits airway, responsiveness and spinal checks. |
| C1 | stale | MedlinePlus 000039.htm First Aid includes current installed public conditions for elevation, turning and no oral intake. Older clinical cases cannot create unqualified public directions. |

Blood-loss context narrows the meaning of the signs and actions. Other etiologies require professional assessment.

### snakebite-do-not

**Items.** 7 scope, 2 unresolved, 7 supported.
**Quote provenance.** 16 total, 12 bounded source text, 1 normalized source text, 1 cache only, 2 source out of scope.

- Normalized source text at Q1.
- Cache only at Q16.
- Source out of scope at Q10, Q15.
- Sweep candidate location overlaps at Q12 (JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf p. 10).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A3, A5 | supported | JTS Snakebite (2026), pp. 16 and 27, and MedlinePlus Snake bites, 000031.htm, give separate prohibitions on cutting, suction, tourniquet use and ice. The first-aid and preclinical context is matched. |
| A4 | scope | JTS Snakebite (2026), pp. 16 and 37, ties management of an already applied band to resuscitation readiness and a dedicated clinical pathway. The advisory does not establish an unsupervised waiting interval. |
| A6 | scope | WHO/ICRC Basic Emergency Care (2018), p. 200, and JTS Snakebite pp. 16 and 27 support avoiding harmful manipulation. The checked excerpts do not give an independent current locator for each electrical, heat and chemical example. |
| A7 | scope | MedlinePlus Snake bites, 000031.htm, prohibits handling or trapping and permits a photo or description from a safe distance. Avoiding handling and the ability to share information already obtained are distinct. |
| A8 | unresolved | MedlinePlus Snake bites, 000031.htm, limits oral substances and stimulants in its public first aid. I found no independently matched source specifically covering both alcohol and tobacco in that same passage. |
| A9–A10 | supported | JTS Snakebite (2026), pp. 22–23 and 28, separates wound/blister protection from ocular venom exposure and associates the latter with serious eye harm. |
| A11 | scope | JTS Snakebite (2026), p. 22, supplies the supportive-care NSAID restriction. Drug examples referenced from other indications do not independently establish patient-specific analgesic eligibility. |
| A12 | scope | JTS Snakebite (2026), pp. 16 and 27, rejects constriction. WHO/ICRC Basic Emergency Care (2018), p. 200, distinguishes a pressure bandage in defined regional and venom settings. The older gated source body was excluded from this comparison. |
| W1 | scope | JTS Snakebite (2026), p. 27, and MedlinePlus Snake bites, 000031.htm, support avoiding an incision. The proposed additional venom-entry mechanism was not verified from the same passages. |
| W2 | unresolved | JTS Snakebite (2026), p. 28, addresses mucosal exposure with clinical conditions. I did not identify a matched current source verifying the particular damaged-mouth consequence asserted here. |
| W3 | supported | MedlinePlus Snake bites, 000031.htm, and JTS Snakebite (2026), pp. 16 and 27, support the first-aid restrictions. |
| C1 | scope | JTS Snakebite (2026), pp. 16, 22, 27 and 37, and WHO/ICRC Basic Emergency Care (2018), p. 200, establish different care contexts for analgesia, existing devices and pressure bandaging. The human role and regional venom qualifiers are material. |

The cited older survival source is excluded from text re-verification under the current gate. No field removal interval can be inferred from the figure-only JTS pathway.

### snakebite-first-aid

**Items.** 9 scope, 10 supported.
**Quote provenance.** 26 total, 22 bounded source text, 1 cache only, 3 source out of scope.

- Cache only at Q26.
- Source out of scope at Q10, Q18, Q25.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2, A5, A9 | supported | JTS Snakebite (2026), pp. 16–17, WHO/ICRC Basic Emergency Care p. 200 and MedlinePlus Snake bites, 000031.htm, support prompt evaluation, minimizing unnecessary motion, removing constricting items and nonconstrictive immobilization. |
| A3–A4 | scope | JTS Snakebite (2026), pp. 16–17, and MedlinePlus Snake bites, 000031.htm, separate handling and delay from an optional safe-distance photo. The answer's identification prohibition is broader than the latter condition. |
| A6 | scope | JTS Snakebite (2026), p. 16, attaches the limb-height suggestion to its transport setting. The facility care discussion concerns a separate setting. |
| A7–A8 | scope | Army ATP 4-02.11 (2026), p. 179, gives the local cleaning and nonconstrictive dressing wording. JTS Snakebite (2026), p. 22, discusses professional wound care. Do not use one setting to establish a global bite-specimen procedure. |
| A10 | supported | JTS Snakebite (2026), pp. 16–17, includes time-linked marking and monitoring of symptom extent. |
| A11 | scope | JTS Snakebite (2026), pp. 16–18, conditions urgent transport and clinical antivenom assessment on symptoms, availability and setting. Its p. 8 rendered observation pathway is separate and the page text is incomplete. |
| A12–A13 | supported | JTS Snakebite (2026), pp. 16–17 and 20, supports monitoring and escalation to advanced care. Army ATP 4-02.11 (2026), pp. 95 and 100, supplies the separate resuscitation and shock conditions. |
| A14 | supported | JTS Snakebite (2026), pp. 14 and 17, and MedlinePlus Snake bites, 000031.htm, identify the same U.S. Poison Control channel. |
| W1, W3 | supported | MedlinePlus Snake bites, 000031.htm, and JTS Snakebite (2026), pp. 16 and 27, corroborate the restrictions. |
| W2 | scope | JTS Snakebite (2026), pp. 16 and 37, ties removal of an already applied band to professional resuscitation readiness and its own pathway. |
| W4 | scope | JTS Snakebite (2026), p. 16, rejects constricting interventions. WHO/ICRC Basic Emergency Care (2018), p. 200, distinguishes a pressure bandage by local venom and transport conditions. The old gated source was not reopened. |
| C1 | scope | JTS Snakebite (2026), pp. 16–17, 20 and 37, and WHO/ICRC Basic Emergency Care p. 200 retain separate conditions for movement, existing bands, photo safety and tissue-damaging bites. The chart and lay answers need their distinct clinical conditions. |

The generic evacuation-to-antivenom excerpt is already a whole-kit review candidate. Existing printed text from the older gated source is outside current quote re-verification.

### snow-cave

**Items.** 1 mismatch, 4 scope, 26 protected.
**Quote provenance.** 29 total, 2 bounded source text, 1 unresolved text, 26 source out of scope.

- Unresolved text at Q2.
- Source out of scope at Q1, Q4–Q27, Q29.
- Sweep candidate location overlaps at Q28 (FEMA-Are-You-Ready-P-2064-2020.pdf p. 15).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A3–A21 | protected | Snow-shelter placement, construction, modification, dimensional, ventilation or operational preparation details outside the public protective-only review. |
| A2 | scope | FEMA Are You Ready (2020), physical p. 10, supports the stated slope example and warning signs as public avalanche avoidance, not a construction-site approval or technical snowpack test. Gated contextual details were not reviewed. |
| W1 | scope | FEMA Are You Ready (2020), p. 10, supplies general public avalanche warning and terrain avoidance, not a safe threshold for access to a particular snow shelter. |
| W2–W3, W6, W8–W9 | protected | Construction-specific collapse, ventilation, fuel or operational shelter details excluded. |
| W4 | scope | CPSC Portable Generator Hazards (2021), p. 1, and installed MedlinePlus Carbon monoxide poisoning 002804 distinguish common and variable signs and require prompt response to suspected exposure. Unusual color or particular symptoms do not establish or exclude CO poisoning. |
| W5 | scope | CPSC 5123 (2021), p. 1, supports immediate fresh air and avoidance of further exposure. Installed MedlinePlus Carbon monoxide poisoning 002804 and adult CPR 000013 distinguish emergency assessment and responder roles. Unsafe entry and professional oxygen provision need explicit scope. |
| W7 | mismatch | FEMA Are You Ready (2020), physical p. 15, puts portable fuel-burning camp stoves outdoors due to CO exposure. The draft's food-use exception does not make use inside an enclosed shelter safe. Gated source wording was not reviewed. |
| C1 | protected | This composite conflict contains operational construction dimensions, arrangements, ventilation and timings that are outside scope. |

Only general public avalanche avoidance and carbon-monoxide protection were assessed.

### spider-scorpion-bite-care

**Items.** 9 scope, 6 supported.
**Quote provenance.** 26 total, 21 bounded source text, 4 normalized source text, 1 unresolved text.

- Normalized source text at Q2, Q13, Q21, Q24.
- Unresolved text at Q4.
- Sweep candidate location overlaps at Q3, Q5 (Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf p. 102).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A3 | supported | JTS Spider and Scorpion (2026), pp. 4, 9 and 11, separates usual local symptoms and severe allergic reactions. Army ATP 4-02.11 (2026), anaphylaxis paragraphs 7-32–7-35, retains the trained-role, availability and emergency assessment conditions. |
| A4 | scope | JTS Spider and Scorpion (2026), p. 8, supports local care and clinical analgesia in its scorpion context. Patient-specific medicine restrictions and urgency require independent assessment. |
| A5 | scope | JTS Spider and Scorpion (2026), p. 8, gives the four-to-six-hour observation interval in the clinical pathway. It does not establish a home waiting period for worsening symptoms. |
| A6 | scope | JTS Spider and Scorpion (2026), p. 4, gives the timing range and characteristic symptom progression. MedlinePlus Black Widow, 002858.htm, prioritizes medical evaluation. The appearance is not proof of a specimen's identity. |
| A7 | scope | JTS Spider and Scorpion (2026), pp. 5–6, and MedlinePlus Brown Recluse, 002859.htm, corroborate potentially delayed onset and care for local or systemic symptoms. The antivenom statement depends on species and availability in the referenced setting. |
| A8–A9 | scope | JTS Spider and Scorpion (2026), pp. 6–8 and 11, distinguishes severe scorpion findings from an Australian funnel-web pathway. The latter pressure-management detail does not transfer to other spider bites. |
| A10 | supported | JTS Spider and Scorpion (2026), pp. 8 and 11, and MedlinePlus 002858.htm and 002859.htm support prompt medical evaluation rather than waiting for worsening suspected severe bites. |
| W1–W2 | supported | JTS Spider and Scorpion (2026), pp. 6–8, separates scorpion precautions and progressive recluse case referral. The instructions apply to those distinct conditions. |
| W3 | scope | JTS Spider and Scorpion (2026), p. 7, gives the under-ten age statement as an observed risk group. Severe illness and clinical escalation are not limited to that age. |
| W4 | scope | JTS Spider and Scorpion (2026), p. 11, and Army ATP 4-02.11 (2026), p. 179, retain clinical protection assessment. The item should not establish a universal vaccination action for all incidents. |
| C1 | scope | JTS Spider and Scorpion (2026), pp. 9 and 11, describes monitored antivenom-associated reactions. Army ATP 4-02.11 (2026), paragraphs 7-32–7-35, is the separate first-aid allergy indication. They cannot establish a universal pediatric dose. |

The printed and extracted product tables on JTS pp. 16–17 are separate known whole-kit candidates and should not be used to fill omissions.

### sprain-strain-care

**Items.** 5 scope, 5 supported.
**Quote provenance.** 6 total, 2 bounded source text, 1 unresolved text, 3 source out of scope.

- Unresolved text at Q4.
- Source out of scope at Q1–Q3.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | scope | MedlinePlus Ankle sprain aftercare, 000574.htm, distinguishes injury grades and different support needs. Its symptom care is broadly compatible with the aid mnemonic without establishing identical care across all strains. |
| A2, A5 | supported | MedlinePlus Ankle sprain aftercare, 000574.htm, includes protection/rest and elevation in the matched minor-injury setting. |
| A3 | scope | MedlinePlus Ankle sprain aftercare, 000574.htm, specifies brief timed applications and a barrier in the early interval. A generic day range does not establish per-application duration. |
| A4 | scope | MedlinePlus Ankle sprain aftercare, 000574.htm, separates compression/support from immobilization for some injuries. The two actions should not be treated as interchangeable. |
| A6 | scope | The cited Army field context and MedlinePlus Ankle sprain aftercare concern different settings. I found no directly matched current household guidance in the checked sources for retaining an existing boot as a default. |
| A7 | supported | MedlinePlus Ankle sprain aftercare, 000574.htm, supports pain, swelling and functional variation. The general strain signs overlap other injuries and serve recognition, not diagnosis. |
| W1 | scope | Army ATP 4-02.11 (2026), orthopedic first-aid chapters, and MedlinePlus 000574.htm distinguish structural and functional warning signs. A sound alone is not specific for fracture. |
| W2–W3 | supported | Army ATP 4-02.11 (2026), orthopedic first-aid assessment, and MedlinePlus 000574.htm support prompt assessment of serious or function-limiting symptoms and different severity levels. |

Keep the compressive support, cold application, circulation and diagnostic boundaries attached to the cited field or aftercare passage.

### sucking-chest-wound

**Items.** 8 scope, 8 supported.
**Quote provenance.** 12 total, 12 bounded source text.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | supported | WHO/ICRC Basic Emergency Care 2018 physical pp. 53 and 165 discusses chest penetration, respiratory compromise and surface warning signs. Absence of a visible opening or classic cue should not exclude a serious emergency. |
| A3 | scope | WHO Basic Emergency Care physical pp. 53 and 165 assumes provider observation and ability to respond to worsening. Army ATP 4-02.11 2026 physical pp. 90–91 addresses a field seal option. Immediate lay sealing without those conditions can overextend both sources. |
| A4 | supported | WHO Basic Emergency Care physical pp. 53 and 165 treats suspected penetrating chest trauma with breathing compromise as urgent. |
| A5–A6 | scope | Army ATP 4-02.11 physical pp. 90–91 has equipment-specific vented preference and dimensions, including approximately 2 inches of margin. Its technique and a nonvented fallback require proper role and monitoring, and the exact dimension is not a general lay indication. |
| A7–A8 | scope | WHO Basic Emergency Care physical p. 165 connects the improvised dressing to close observation and prompt response if breathing worsens. A separately presented fallback and additional wound search can omit the governing observation and airway conditions. |
| A9 | scope | WHO Basic Emergency Care physical pp. 53 and 165 distinguishes breathing position, airway safety and suspected spinal injury. Unconscious positioning cannot be prescribed from wound side alone. |
| A10 | supported | WHO Basic Emergency Care physical pp. 53 and 165 and Army ATP 4-02.11 physical pp. 90–91 support monitoring frequently for breathing deterioration and urgent escalation. |
| A11 | scope | WHO Basic Emergency Care physical p. 165 covers response to respiratory deterioration in a monitored clinical/field setting. Different source scenarios cannot provide an undifferentiated pressure-release technique for a lay reader. |
| W1–W3 | supported | WHO Basic Emergency Care physical p. 165 and Army ATP 4-02.11 physical pp. 90–91 distinguish external covering and contamination precautions from packing or applying pressure into the defect, with ongoing monitoring of breathing. |
| W4 | supported | WHO Basic Emergency Care physical p. 165 conditions its improvised dressing on ongoing observation. The card explicitly preserves that limitation here. |
| C1 | scope | WHO Basic Emergency Care physical p. 165 and Army ATP 4-02.11 physical pp. 90–91 differ by role, equipment and ability to monitor. The described interventions should be traced to those source contexts. |

No independently verified recent installed civilian primary first-aid guideline was located for exact sealing alternatives. Conclusions establish context limits, with no universal prohibition inferred from another clinical setting.

### tinder-kindling-fuel

**Items.** 1 scope, 16 unresolved, 2 protected.
**Quote provenance.** 23 total, 23 source out of scope.

- Source out of scope at Q1–Q23.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1, A3–A8, A10–A15 | unresolved | The draft cites Army ATP 3-50.21 (2018) only. Its body is protected. No independently matched installed public comparator was found for this item. The claims about material, fuel, condition or quantity require source support at the specified use and weather setting. |
| A2, A9 | protected | Field ignition or improvised fuel procedure whose only reference is protected Army ATP 3-50.21 (2018). |
| W1 | scope | USFA Incendios forestales (Spanish), p. 1, places wildfire action under local emergency authority and evacuation instructions. It does not establish the ignition or extinguishment method claimed here. The numerical clearance and placement conditions were not independently matched. |
| W2–W4 | unresolved | The draft cites Army ATP 3-50.21 (2018) only. Its body is protected. No independently matched installed public comparator was found for this item. The fire, heat or flammable-material caution has no verified fuel- and context-matched replacement in the local comparison. |

The later public wildfire handout cannot validate individual fuels or dimensions.

### water-bleach-dose

**Items.** 2 mismatch, 2 scope, 12 supported.
**Quote provenance.** 15 total, 11 bounded source text, 3 cache only, 1 unresolved text.

- Cache only at Q5, Q7, Q12.
- Unresolved text at Q4.
- Sweep candidate location overlaps at Q8 (EPA-Emergency-Disinfection-of-Drinking-Water-2026.md l. 49).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | EPA Emergency Disinfection 2026 ll.42–44 and CDC Yellow Book 2024 Water Disinfection, Chlorine Compounds & Iodine, support clarification of turbid water without treating clarification as disinfection. |
| A2–A3 | supported | EPA Emergency Disinfection 2026 ll.26,30–32 supports the attributed small-volume and matching stock gallon rows in their exact stock/volume conditions. CDC Make Water Safe 2024 PDF p.1 corroborates the overlapping household gallon row. This finding is limited to those cited rows, not the defective larger-volume continuation. |
| A4 | mismatch | EPA Emergency Disinfection 2026 ll.26,32 and CDC Make Water Safe 2024 physical p.1 print different quantities for the overlapping stronger stock and same gallon condition. Preserve this as an attributed unresolved difference rather than a single validated instruction. |
| A5 | scope | EPA 2026 l.26 applies the adjustment to cloudy, colored or very cold water. CDC 2024 p.1 gives a separate cloudy tap-water condition. These conditions and any distinct stock-specific values should remain independently bound. |
| A6–A8 | supported | EPA 2026 ll.28–29 explicitly distinguishes initial contact time, conditional repeat/wait and later excessive-taste handling. CDC Make Water Safe 2024 p.1 corroborates the initial wait. The EPA sensory sentences do not validate unknown chemical contamination. |
| A9 | scope | Army TB MED 577 (2010) PDF p.39 provides an improvised drop delivery example in field water treatment. EPA 2026 ll.22–32 uses the amount as a stock- and volume-bound table, and no newer matched source validates an improvised drop volume. |
| W1–W2 | supported | EPA 2026 ll.22–24 explicitly limits stock selection to suitable plain product and gives the freshness/storage qualifier. |
| W3–W6 | supported | CDC Make Water Safe 2024 p.1, EPA 2026 ll.13–20,42–44, and CDC Yellow Book Water Disinfection, Chlorine Compounds & Iodine, cover the emergency fallback, chlorine organism limits, chemical-contaminant limits and source-water exclusions. Visual or odor cues alone do not rule out contamination. |
| C1 | mismatch | EPA 2026 ll.26,30–36 and CDC Make Water Safe 2024 p.1 differ under overlapping higher-strength household stock. The additional Army delay covers distinct field circumstances. Whole-kit unit 03 independently verified a separate EPA larger-volume arithmetic issue. No implied conversion or replacement amount established. |

The public household table was checked at the stated conditions, with unresolved same-stock disagreement recorded without the operational quantities.

### water-boil-time

**Items.** 2 mismatch, 7 supported.
**Quote provenance.** 8 total, 7 bounded source text, 1 cache only.

- Cache only at Q5.
- Sweep candidate location overlaps at Q2 (EPA-Emergency-Disinfection-of-Drinking-Water-2026.md l. 17).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A3 | supported | CDC Make Water Safe 2024 p.1, CDC Use Safe Water 2024 p.1, EPA Emergency Disinfection 2026 ll.17,44, and EPA Water Decontamination FAQ 2026 l.47 support clarification and the duration measured from sustained boiling. EPA l.16 has a garbled filtration phrase, with intact material at l.44. |
| A4 | mismatch | EPA Emergency Disinfection 2026 l.17 gives a feet/metres pair that does not convert. The installed CDC Make Water Safe 2024 p.1 and newer EPA Water Decontamination FAQ 2026 l.47 agree on the 6,500-ft threshold within their scopes. Merely reproducing both attributed numbers does not resolve which threshold governs. |
| A5–A6 | supported | CDC Make Water Safe 2024 p.1 and EPA Emergency Disinfection 2026 ll.17–18 support biological inactivation, cooling and protected clean storage under their emergency drinking-water conditions. |
| W1–W2 | supported | EPA Emergency Disinfection 2026 ll.13–14,42–44 and CDC Make Water Safe 2024 p.1 distinguish biological treatment from harmful chemicals and prefer safer sources. Apparent clarity or flow does not establish potability. |
| C1 | mismatch | EPA Emergency Disinfection 2026 l.17 has an inconsistent altitude conversion, while CDC 2024 p.1 and EPA advisory FAQ 2026 l.47 use a consistent higher elevation threshold. The older Army longer-boil entries concern separate field scopes. L.44 supplies intact filtration language. |

Threshold and conversion were independently checked in whole-kit sweep unit 03. No chemical remedy is implied.

### water-storage-emergency

**Items.** 6 scope, 10 supported.
**Quote provenance.** 14 total, 10 bounded source text, 1 cache only, 3 unresolved text.

- Cache only at Q7.
- Unresolved text at Q1, Q4–Q5.
- Sweep candidate location overlaps at Q2 (Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf p. 39).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1 | supported | FEMA Are You Ready (2020) PDF p.20 supports one gallon per person per day and variable household reserve duration options. CDC Use Safe Water (2024) PDF p.1 reinforces using a safe alternative during advisories. |
| A2 | scope | Army ATP 4-25.12 C2 (2025) PDF p.39 supports the hot/dry and cooler exertion ranges for duty settings. FEMA p.20 instead addresses household kit reserves. |
| A3 | supported | FEMA Are You Ready p.22 explicitly prefers commercially bottled kit water. EPA Emergency Disinfection 2026 l.13 and CDC Use Safe Water 2024 p.1 acknowledge water from another properly safe supply under their conditions. |
| A4–A5 | scope | Army TB MED 577 (2010) p.62 supports shaded physical storage and describes packaged bottled-water labeling in its logistics context. FDA/CDC sources installed here did not establish that shelf-life statement as an across-product guarantee. Packaging directions and water source remain material. |
| A6–A9 | supported | FEMA Are You Ready physical pp.17,20–21 supports household pet reserve, separate kit locations, six-month review of needs, and optional treatment equipment. The review interval is not presented as an expiry threshold. |
| A10–A11 | supported | EPA Emergency Disinfection 2026 ll.13,17–18,42–44 and CDC Use Safe Water 2024 p.1 support safe bottled/prepared water and cooling/covered clean storage. |
| A12–A13 | scope | EPA Emergency Disinfection 2026 ll.42–44 supplies a last-resort alternate-source context. CDC Use Safe Water 2024 p.1 and EPA Decontamination FAQ 2026 l.47 require attention to local advisory and contaminant. Safe bottled water is a separate branch. Further treatment is for uncertain alternate supplies, and not every contaminated source is safely treatable. |
| W1–W2 | supported | EPA Emergency Disinfection 2026 ll.42–44 supports avoidance of heavily suspect sources. FEMA Are You Ready p.14 supports the public fallout contamination precaution covering exposed liquids. |
| C1 | scope | FEMA Are You Ready pp.20,22, Army ATP 4-25.12 C2 p.39, and EPA Emergency Disinfection 2026 ll.13,42 distinguish household reserve, duty hydration and safe alternate-supply sourcing. The installed guidance does not support universal equivalence among supplies or planning figures. |

Stocking and drinking benchmarks are distinct. No unverified long-term treatment process supplied.

### wound-cleaning

**Items.** 12 scope, 8 supported.
**Quote provenance.** 21 total, 17 bounded source text, 1 cache only, 3 unresolved text.

- Cache only at Q5.
- Unresolved text at Q4, Q6, Q13.
- Sweep candidate location overlaps at Q7 (JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf p. 4).

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A4 | supported | MedlinePlus Cuts and Puncture Wounds 000043.htm (reviewed 2023), First Aid and When to Contact a Medical Professional, supports bleeding control, handwashing, minor wound cleansing, and escalation for large/deep or embedded-object cases. MedlinePlus Animal Bites 000734.htm (2024) supports medical assessment for bites that break skin. HHS Ships Medicine Chest p.60 supplies the original dressing caveat. |
| A5 | scope | WHO–ICRC BEC (2018) pp.69,196 describes cleaning in a clinical first-contact framework. MedlinePlus 000043.htm Do Not directs lay users not to pick debris, clean major wounds or remove deeply stuck objects. Distinguish loose superficial contamination, a clot needed for hemostasis, and lodged material. |
| A6 | scope | WHO–ICRC BEC (2018) p.196 supplies the fixed minimum in its wound-care skills section, while JTS Nursing PCC (2025) p.17 and MedlinePlus 000043.htm/000741.htm split smaller and larger wounds and do not specify that universal volume for a small lay wound. |
| A7 | scope | JTS Wound Management PFC (2017) PDF p.4 specifically gives its three-minute fallback for nonpotable water in an austere trauma setting. JTS Nursing PCC (2025) p.17 prefers potable water and cooling if boiled. CDC Use Safe Water (2024) p.1 addresses drinking water under a distinct condition. |
| A8–A9 | scope | JTS Wound Management PFC (2017) PDF pp.4–5 partitions contaminated traumatic wounds by size, pressure and resource tier. JTS Nursing PCC (2025) p.17 retains role and resource differences. MedlinePlus 000043.htm advises lay users against cleaning a major wound. The former volumes and methods are not a generic home-care standard. |
| A10–A11 | scope | JTS Nursing PCC (2025) p.17 supports clean gauze/cloth, limiting circulation compromise, specified periodic inspection and replacement in prolonged care. WHO–ICRC BEC p.196 and MedlinePlus 000043.htm support dressing under wound-type conditions. Care and inspection frequency depend on the wound and responsible clinician. |
| W1–W2 | supported | MedlinePlus 000043.htm Do Not supports leaving deeply stuck objects and obtaining care. JTS Wound Management PFC 2017 physical pp.7–11 and HHS Ships Medicine Chest pp.62–63 distinguish contaminated/infected or incompletely controlled wounds from appropriate closure cases. |
| W3 | scope | JTS Nursing PCC (2025) physical p.17 prints the keep-and-reinforce branch only when irrigation cannot be done because dressings are limited. It is a prolonged-care resource exception. |
| W4–W6 | scope | JTS Wound Management PFC (2017) pp.4–5 prints its additives and very-high-pressure observations for traumatic wound irrigation. JTS Nursing PCC 2025 p.17 and MedlinePlus 000043.htm/000741.htm distinguish cleaning, dressing and clinical topical options. Scope of the irrigation outcome is narrower than generic antiseptic use. |
| W7–W8 | supported | MedlinePlus 000043.htm and Animal Bites 000734.htm (2024), care and escalation sections, support clinician assessment of tetanus protection and evaluation of bites that break the skin, especially wildlife and infection concerns. |
| C1 | scope | Army ATP 4-02.11 (2026) p.163, MedlinePlus 000043.htm Do Not, WHO–ICRC BEC p.196, HHS Ships Medicine Chest pp.60–63, and JTS Wound PFC pp.4–5/JTS Nursing PCC p.17 separate deeply retained objects, minor cleaning, clinical debridement, irrigation additives, and wound antisepsis. Preserve these boundaries rather than selecting a universal lay procedure. |

The protected review retains contraindications, care settings and escalation. No mechanical irrigation, wound manipulation or active-ingredient method is reproduced.

### wound-infection-signs

**Items.** 4 scope, 4 supported.
**Quote provenance.** 8 total, 8 bounded source text.

| Draft items | Disposition | Evidence |
| --- | --- | --- |
| A1–A2 | supported | MedlinePlus Cuts and Puncture Wounds 000043.htm, escalation; MedlinePlus How Wounds Heal 000741.htm (2024), taking care of wounds. And JTS Wound Management PFC (2017) p.11 support worsening local signs and purulent drainage. HHS Ships Medicine Chest p.62 adds odor and movement findings in its medical context. |
| A3–A4 | scope | HHS Ships Medicine Chest (2003) physical p.62 grounds the stated oral measured temperature and early course after severe injury. MedlinePlus How Wounds Heal 000741.htm (2024) allows early swelling, tenderness or drainage and does not establish a fixed recovery timetable or single universal temperature gate. Any infection concern can warrant assessment irrespective of those exact cutoffs. |
| A5 | scope | JTS Nursing PCC (2025) p.17 gives at least daily inspection under its care tier and MedlinePlus 000741.htm supports care assessment for changes. HHS Ships Medicine Chest p.62 gives historical color/odor observations that cannot rule out infection. Inspecting at every dressing change and clinical warning signs are distinct from a guaranteed schedule. |
| A6 | scope | JTS Wound Management PFC (2017) p.11 supports treating infection under professional wound-care and antimicrobial practice. MedlinePlus 000741.htm directs clinical evaluation. The broad sentence risks implying independent antibiotic or elevation decisions for all infected injuries. |
| W1–W2 | supported | JTS Sepsis Management PFC (2020) physical p.3 and MedlinePlus Sepsis 000668.htm (2023) support rapid emergency escalation for systemic signs. HHS Ships Medicine Chest pp.62–63 and JTS Wound Management PFC p.11 support avoiding routine closure of contaminated/infected wounds within those clinical contexts. |

No conflict field in the draft. The historical one-to-two-day symptom rule and second-to-third-day healing description are contextual findings rather than independent diagnostic gates.
