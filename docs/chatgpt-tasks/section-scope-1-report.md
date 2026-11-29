# Qualifier loss at PDF chunk boundaries

The host replay found **64 source-verified chunks in 15 PDFs** whose opening loses a governing condition. One splits the words “Do not—” from the list they govern. Another leaves a second-degree burn condition in the previous chunk. A separate screen flagged **238 of 18,828 chunks across 41 PDFs** for review. It misses known cases and includes incidental matches, so the source-verified counts are lower bounds.

The two answers cited as motivation for this task already had their qualifying text in the cited passages. Lane A’s **m11** cited both *Burn* and *Low-temperature burn* from WikiMed. The *Burn* evidence included the partial-thickness qualifier and the specialized-care context for major burns. **m26** cited the CDC Yellow Book’s high-altitude illness article, including mild illness, oxygen access, and the hospital or high-elevation clinic setting. The carry experiment below measures PDF context loss. Those two answers show why retrieval context alone does not guarantee that an answer will preserve it. [Lane A device evaluation](https://github.com/BakerSixCo/Bastion/blob/8caf49d/docs/chatgpt-tasks/checked-answer-eval-1-report.md)

## Corpus and replay

I selected 41 direct kit PDFs with medical, first-aid, or field health content. The set includes all 19 JTS guidelines, military first-aid, cold, heat, survival and sanitation manuals, FDA fact sheets, the HHS and SOF handbooks, three WHO references, and safety manuals with first-aid sections. The HHS denominator is the 410-page source master. The two HHS cases are before the first omitted page, with unchanged page numbering and identical retained page text in the derivative. ZIM articles and Markdown are outside this denominator. See [the trim audit](trim-text-check-1-report.md) for the HHS page map.

I extracted the same positional PdfBox-Android stream as the importer with the local 2.0.27.0 AAR, using blank paragraph and page endings. The host probe retained raw page lengths while writing the existing normalized per-page format. Each of the 41 per-page files matched the shared phone-faithful cache byte for byte. For chunking I joined the **raw** pages before applying the origin normalization at `8caf49d`, including U+FFFD replacement. This preserves normalization across page joins. I then ran the existing UTF-16 device chunker port at its defaults of 700 target and 1,000 maximum units. Page and chunk numbers below are one-based. Offsets are zero-based, half-open UTF-16 spans into the normalized whole PDF before body trimming. See [extract.py](../../tools/pdftext/extract.py), [md_chunker.py](../../tools/pdftext/md_chunker.py), [DocExtract.kt](../../android/app/src/main/java/com/bastion/terminal/data/DocExtract.kt), [Retrieval.kt](../../android/app/src/main/java/com/bastion/terminal/data/Retrieval.kt), and [LibraryStore.kt](../../android/app/src/main/java/com/bastion/terminal/data/LibraryStore.kt).

The screen looked for short title-case, upper-case or conditional heading-like lines, and for explicit conditional lines near the end of the preceding chunk. It flagged a candidate when an action-bearing continuation lacked a qualifier category present in a cue. Categories included burn depth, age group, pregnancy, facility or care role, consciousness, severity, treatment phase, and injury status. The heading screen used the nearest such line within 3,600 units and excluded labels repeated at least four times. The predecessor screen looked back up to 420 units and kept a cue ending no more than 250 units before the boundary. The screen also checked stored heading metadata. Only 21 PDF chunks had any stored path and none matched its scoped-path criterion. All reviewed cases had a null stored heading.

I counted a verified case when the source cue precedes the chunk, the opening depends on it, and the on-topic opening does not restate it. This includes nested conditions and list polarity. A different condition introduced later in the same chunk does not qualify the opening. I checked the selected cases against the source text and layout and resolved their cited positions against the exact raw-page replay. The heuristic misses implicit and multi-line qualifiers, conditions absent from its vocabulary, and sections obscured by repeated headings. It can also mistake a table row or unrelated subtitle for a governing heading. This review confirmed 38 of the screened boundaries and 26 it found through focused reading. A zero in the verified column records the review outcome, including documents with no focused positive review.

## Counts by original PDF

“Heading” and “prior” are screen counts. “Union” counts each flagged chunk once. “Verified” includes focused source reading beyond the screen.

| ID | PDF basename without extension | Pages | Chunks | Heading | Prior | Union | Verified |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | AFRRI-Medical-Management-Radiological-Casualties-5th-2022 | 64 | 191 | 2 | 0 | 2 | 0 |
| 2 | Army-ATP-3-50.21-Survival-2018 | 228 | 859 | 5 | 0 | 5 | 3 |
| 3 | Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026 | 254 | 1028 | 10 | 14 | 24 | 9 |
| 4 | Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014 | 142 | 715 | 7 | 1 | 8 | 0 |
| 5 | Army-ATP-4-02.85-Chemical-Casualties-2016 | 182 | 878 | 2 | 4 | 6 | 0 |
| 6 | Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025 | 174 | 720 | 1 | 1 | 1 | 0 |
| 7 | Army-FM-7-22-Holistic-Health-and-Fitness-2020 | 240 | 1037 | 1 | 0 | 1 | 0 |
| 8 | Army-TB-MED-507-Heat-Stress-Control-2022 | 81 | 330 | 0 | 0 | 0 | 0 |
| 9 | Army-TB-MED-508-Cold-Weather-Injuries-2026 | 144 | 480 | 1 | 0 | 1 | 0 |
| 10 | Army-TC-21-3-Cold-Weather-Operations-Survival-2025 | 136 | 421 | 2 | 1 | 2 | 1 |
| 11 | Army-TC-3-21.76-Ranger-Handbook-2025 | 380 | 1057 | 0 | 1 | 1 | 0 |
| 12 | Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015 | 48 | 168 | 0 | 0 | 0 | 0 |
| 13 | FDA-Potassium-Iodide-Guidance-2001 | 15 | 61 | 0 | 0 | 0 | 0 |
| 14 | FDA-Potassium-Iodide-QA-2002 | 9 | 22 | 0 | 0 | 0 | 0 |
| 15 | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003 | 410 | 1361 | 0 | 0 | 0 | 2 |
| 16 | JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39 | 32 | 127 | 1 | 2 | 3 | 0 |
| 17 | JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2 | 24 | 106 | 0 | 0 | 0 | 0 |
| 18 | JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61 | 19 | 83 | 2 | 0 | 2 | 0 |
| 19 | JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57 | 20 | 65 | 2 | 1 | 3 | 1 |
| 20 | JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58 | 13 | 52 | 0 | 0 | 0 | 0 |
| 21 | JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1 | 29 | 124 | 2 | 2 | 4 | 3 |
| 22 | JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03 | 41 | 133 | 0 | 2 | 2 | 1 |
| 23 | JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59 | 9 | 44 | 0 | 0 | 0 | 0 |
| 24 | JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23 | 20 | 81 | 2 | 0 | 2 | 1 |
| 25 | JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24 | 29 | 110 | 1 | 0 | 1 | 0 |
| 26 | JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1 | 33 | 130 | 3 | 0 | 3 | 1 |
| 27 | JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66 | 29 | 129 | 0 | 1 | 1 | 0 |
| 28 | JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026 | 41 | 156 | 4 | 0 | 4 | 1 |
| 29 | JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1 | 75 | 308 | 12 | 2 | 14 | 4 |
| 30 | JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83 | 26 | 112 | 0 | 1 | 1 | 0 |
| 31 | JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1 | 136 | 492 | 1 | 1 | 2 | 0 |
| 32 | JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1 | 21 | 96 | 0 | 0 | 0 | 0 |
| 33 | JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63 | 23 | 120 | 0 | 1 | 1 | 0 |
| 34 | JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62 | 25 | 120 | 10 | 0 | 10 | 7 |
| 35 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191 | 154 | 337 | 0 | 1 | 1 | 0 |
| 36 | NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025 | 140 | 236 | 0 | 1 | 1 | 0 |
| 37 | Special-Operations-Forces-Medical-Handbook-2001 | 723 | 3108 | 19 | 5 | 24 | 2 |
| 38 | USAMRIID-Medical-Management-Biological-Casualties-10th-2025 | 268 | 1214 | 2 | 1 | 3 | 0 |
| 39 | WHO-ICRC-Basic-Emergency-Care-2018 | 240 | 726 | 44 | 9 | 52 | 7 |
| 40 | WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017 | 492 | 1019 | 44 | 13 | 52 | 21 |
| 41 | WHO-Model-List-Essential-Medicines-24th-2025 | 74 | 272 | 0 | 1 | 1 | 0 |
| | **Total** | **5,243** | **18,828** | **180** | **66** | **238** | **64** |

## Twenty high-impact boundaries

The ranking weighs the likely change of meaning, especially polarity, eligibility, setting, and treatment population. These are audit locators and summaries of source scope.

| Rank | PDF ID | Body page(s) | Chunk and UTF-16 span | Governing scope | Evidence at the boundary |
| ---: | ---: | --- | --- | --- | --- |
| 1 | 2 | 48 | 226 [134,964, 135,406) | Negation remains in the preceding chunk. | The next list item starts without the “Do not—” that governs it. |
| 2 | 2 | 28 | 123 [74,470, 75,010) | Suspected second-degree burn. | The second-degree condition is in the preceding lead. The new chunk starts with the first list item. |
| 3 | 40 | 208 | 466 [284,289, 284,935) | 24–34 weeks, imminent birth, no clinical evidence of maternal infection, and care availability. | The opening resumes the last eligibility bullet before an intervention section. Earlier conditions stay on p207. |
| 4 | 40 | 306–307 | 682 [419,827, 420,517) | Pregnancy at least 37 weeks and confirmed group B streptococcus colonization. | The first displayed intervention loses both nested conditions. |
| 5 | 40 | 385 | 842 [518,366, 519,008) | Other anaesthesia options or trained staff unavailable. | The opening says local anaesthesia. The availability condition applies before the later heart-failure branch. |
| 6 | 3 | 83 | 393 [260,243, 260,915) | A person initially conscious while choking then becomes unconscious. | The first response sequence starts without the change of state. The analogous found-unresponsive branch is separate. |
| 7 | 3 | 83 | 394 [260,917, 261,604) | The casualty is found already unresponsive. | The second assessment sequence begins after its case lead. |
| 8 | 3 | 150–151 | 635 [418,982, 419,673) | Transport waits for medical personnel, with a face-up subcase. | The opening continues that subcase. It then switches to face-down, so the nested qualifier must stop. |
| 9 | 3 | 151–152 | 636 [419,675, 420,293) | Transport to safety before medical personnel arrive, with a face-up subcase. | The opening is a sentence fragment. A later figure caption is insufficient to identify what governs the fragment. |
| 10 | 3 | 73 | 362 [240,136, 240,787) | Breathing spontaneously, reduced consciousness, and no airway obstruction. | The response sequence lacks the combined predicate. A later complication mentions consciousness separately. |
| 11 | 19 | 9 | 33 [20,549, 21,211) | Delayed evacuation and appropriate time, medicines, and staffing. | The preferred wound care option begins after the resource-dependent lead. |
| 12 | 24 | 9 | 33 [19,012, 19,498) | Arrival at a Role 2 or Role 3 facility. | The monitoring guidance starts without the role number or arrival context. The following en-route heading ends that section. |
| 13 | 10 | 61 | 191 [109,777, 110,228) | Moderate hypothermia. | The first item of a wrap sequence starts after the severity-specific lead. |
| 14 | 39 | 192 | 568 [345,503, 346,125) | Limb amputation with uncontrolled bleeding. | The first intervention is mid-branch. The later mention of amputation belongs to another bullet. |
| 15 | 40 | 311 | 691 [425,071, 425,724) | A newborn is gasping or not breathing, and the preceding paragraph supplies a narrower suction indication. | The opening includes equipment availability alone. The next sibling requires fresh scope. |
| 16 | 40 | 201–202 | 445 [272,549, 273,190) | Severe pre-eclampsia and eclampsia. | The interventions start with neither the condition nor its severity. The printed heading sits before the boundary. |
| 17 | 15 | 248 | 883 [522,937, 523,470) | Training mannequin representing an unconscious adult with foreign-body obstruction. | The checklist continues with no mannequin, age, or obstruction cue. This is a historical training source. |
| 18 | 37 | 526 | 2336 [1,435,255, 1,436,252) | Invasive gram-negative burn-wound infection with systemic signs of sepsis. | The opening calls the problem life-threatening without retaining the antecedent. |
| 19 | 29 | 52 | 236 [141,369, 141,980) | Pediatric burn injuries. | The calculation body mentions children. The burn-specific restriction lives in the printed scope heading. |
| 20 | 39 | 173 | 506 [308,512, 309,205) | Adult IV cannulation. | The preparation sequence carries shock context forward but omits the adult population. |

The other 44 verified boundaries are indexed below as physical page/chunk pairs, grouped by PDF ID. The checked boundaries are the result for the source review. Neither the screen nor this review establishes a complete document-level prevalence estimate.

| PDF ID | Additional verified page/chunk pairs |
| ---: | --- |
| 2 | 36/162 |
| 3 | 84/396, 111/509, 119/537, 153/643 |
| 15 | 245/876 |
| 21 | 12/59, 19/92, 19/93 |
| 22 | 26/88 |
| 26 | 10/46 |
| 28 | 9/53 |
| 29 | 28/134, 29/139, 30/145 |
| 34 | 2/14, 8/46, 9/49, 9/50, 9/51, 9/52, 10/54 |
| 37 | 525/2329 |
| 39 | 142/412, 176/518, 178/529, 188/557, 197/582 |
| 40 | 43/93, 43/94, 190/415, 248/550, 257/567, 295/659, 323/724, 324/726, 328/740, 352/787, 433/914, 433/915, 434/917, 436/920, 437/921, 453/956 |

## Carry experiment

The experiment supplied exact source cue fragments for 29 of the verified openings, including all 26 located outside the automated screen. It checked that the fragments were present in the augmented excerpt and that the original chunk body and offsets still matched. A separate prefix representation cost a median of **75** UTF-16 units and up to **155**, including its display label and separator. Prepending those fragments directly would take **two** bodies above the existing 1,000-unit chunk limit. The maximum would be **1,076**. A multi-line case needed four separate fragments covering eligibility and care availability. A fixed one-line overlap would leave some of those qualifiers behind.

In four reviewed cases the prototype also cut off carry at the next source branch within the same chunk. Those cases involve the alternate choking history, two face-down branches, and a distinct heart-failure branch. The later span received no earlier qualifier. The first branch can start or end within a paragraph and a table qualifier may be tied to a row. At retrieval time, a scope span would need the original page and offsets and the range of body text it governs. Include the scope with that body span in the model’s cited excerpt. A stored heading or previous sentence on its own would miss the linked eligibility clauses in WHO obstetrics. Applying one qualifier to the whole chunk would incorrectly extend it to a later branch.

## Verification

| Check | Result |
| --- | --- |
| Host Java compile | Tested using pinned local PdfBox-Android 2.0.27.0 and Android SDK JAR. Existing probe compiled with `javac -J-Xmx1g`. |
| Host Java run | Tested with one `java -Xmx1g` invocation at a time. All 41 text layers passed the importer gate. |
| Python normalization and page mapping | Tested with four scratch checks for joins, offset order, and scoped heading handling. Whole-stream normalization matched the baseline port plus the origin U+FFFD change, and 41 per-page cache comparisons passed. |
| Source and scope correctness | Tested with exact occurrence and prior-span assertions for the verified cases. The four internal branch cutoffs were verified separately. |
| Android compile, run, and answer correctness | Untested. The audit used host extraction and a chunker port. The carry experiment used manually resolved governing cues for its 29 selected cases. Automatic cue detection and its effect on retrieval or answers remain unmeasured. |
