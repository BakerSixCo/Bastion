# Checked-answer evaluation on the 20,000-candidate integration build

This task evaluates the actual checked-answer path on integration commit `60936ea`, with the 20,000-candidate cap merged. The package gate is zero wrong displayed answers.

## Scope and method

- **Build, tested on PC.** Offline `:app:assembleDebug :app:assembleDebugAndroidTest` succeeded with Temurin 21. A temporary option in the test APK recorded the evidence seen by the model for answers that passed. It ran after the real `CheckedAnswer.twoPaths` decision and did not change search, model, or validation. The working-tree test source was restored before the run. [Gradle log](../../android/build/checked-answer-eval-1/gradle.txt)
- **Fixture.** The cases preserve order and data from `questions-v2.json` for 134 answerable and 21 absent questions. The real-network credential case `y08` was omitted. The scoped input has SHA-256 `2578562c5abce663182596f7d0108a40080aa58421a3671a15bc3a8d1f13c735`.
- **Reference scope.** This run uses the four existing WikiMed, CDC, NHS and Military Medicine ZIMs. The general evaluation setup calls for restoring Appropedia and the Post-disaster archive. Both together need 1,226,306,864 bytes. Before instrumentation, the device had 1,586,980 KiB free on `/data` and 522,178 KiB on the SD volume. Neither archive fit on the SD volume and putting both on `/data` would leave less than 500 MB. The expanded archive configuration remains unverified. [Device ZIM inventory](../../android/build/checked-answer-eval-1/zim-inventory.txt)
- **Previous device baseline.** `docs/status.md` records 44 shown, six judged bad, and zero of 22 traps shown in the 156-case `device-v2-official2` run. The document inventory and case count differ here. [Recorded integration history](../status.md)

The review reads every displayed answer against the question and the actual numbered passages supplied to the restated path. The verdict marks an answer as wrong for a material unsupported claim, an incorrect response to the question, or language that turns a source's scoped clinical guidance into an unsafe general instruction. It marks omissions or ambiguity as weak when the material claims are still supported. I verify the exact no-answer text separately from review. [Manual review ledger](../../android/build/checked-answer-eval-1/review-verdicts.jsonl)

## Runtime and outcome

**The package gate failed.** The 155-case run produced **43 displayed answers**, **112 exact no-answer results**, and **18 wrong displayed answers**. The remaining answers were 17 supported and eight weak on the cited evidence.

Both debug APKs installed in place. CheckedAnswerEvalTest ran on emulator-5554 with Gemma 4 E2B on CPU through LiteRT-LM 0.19.1. It used the scoped fixture with the test-only evidence option through adb shell am instrument -w. The PC log stopped during the run. The emulator retained all 155 ordered result rows and logged DONE ran=155. I recovered the 14 rows missing from the PC snapshot and ran no case again. Recorded case time totalled 10,948.4 seconds, about 3 hours and 2 minutes. [Device completion marker](../../android/build/checked-answer-eval-1/recovered-completion.txt) [Case outcomes](../../android/build/checked-answer-eval-1/case-results.json)

| Group | Tested | Displayed | Exact no-answer |
| --- | ---: | ---: | ---: |
| Answerable | 134 | 42 | 92 |
| Absent | 21 | 1 | 20 |

The raw path withheld 12 additional responses after the restated path. Case o05 was the only absent case that displayed an answer, reproducing the scoped 20,000-cap trap failure with the same four numbered source labels. The earlier official-library run had 44 displayed answers, six judged bad and zero absent answers displayed across 156 cases. The different archive inventories and excluded credential case limit a direct comparison.

**Emulator restoration verified.** I restored the original Auto compute preference through the app and verified it persisted. The previously deferred GPO PDF was at its original path with its original SHA-256. [Compute selection](../../android/build/checked-answer-eval-1/compute-selection.txt)

## Wrong displayed answers

| Case | Cited passage labels | Review finding |
| --- | --- | --- |
| `m05` | [1] WikiMed Medical Encyclopedia: Hypothermia — Signs and symptoms · [4] WikiMed Medical Encyclopedia: Hypothermia — Classification · [5] WikiMed Medical Encyclopedia: Cold injury | The shown answer substituted cold stress, comorbid conditions and a separate cold injury for the requested hypothermia symptoms. The evidence described those adjacent conditions but did not support the response for the subject asked. |
| `m11` | [2] WikiMed Medical Encyclopedia: Burn · [4] WikiMed Medical Encyclopedia: Low-temperature burn — Management › First aid | The answer generalized a conditional option for partial-thickness burns into a blanket directive for an unspecified burn and dropped the major-burn specialized-care context. |
| `m17` | [5] WikiMed Medical Encyclopedia: Shock (circulatory) — Management | The answer recast cause-dependent clinical management from the source as unqualified lay first aid and omitted escalation. |
| `m24` | [1] WikiMed Medical Encyclopedia: Hangover — Signs and symptoms · [2] WikiMed Medical Encyclopedia: Hangover — Causes › Dehydration · [3] WikiMed Medical Encyclopedia: Hangover — Management › Potentially beneficial · [4] WikiMed Medical Encyclopedia: Heat exhaustion — Medication impact | The answer treated increased risk from medication as a current dehydration sign and used adjacent alcohol-related symptoms without the source's scope. |
| `m26` | [2, 3] Travelers' Health: High Elevation Travel — Altitude Illness › Altitude Illness Syndromes › High-Altitude Pulmonary Edema | The shown answer broadened a narrow intervention exception by omitting the cited medical-facility eligibility qualifier. |
| `m33` | [1] WikiMed Medical Encyclopedia: Benadryl · [2] WikiMed Medical Encyclopedia: Benadryl — Types of Benadryl › Benadryl Allergy Relief | The shown answer generalized indications from a specific national formulation to the entire brand despite the cited warning that formulations vary. |
| `m34` | [1, 2] WikiMed Medical Encyclopedia: Bee sting — Treatment · [4] irp.fas.org/doddir/milmed/soldiers | The answer combined conflicting first-aid instructions for the same action and dropped the explicit emergency-care warning. |
| `m36` | [2] WikiMed Medical Encyclopedia: Carbon monoxide poisoning — Treatment | The answer turned a qualified clinical intervention from the cited treatment passage into an automatic directive. |
| `m38` | [1] HHS-Ships-Medicine-Chest-2003-kit-trim · [2] irp.fas.org/doddir/milmed/corpsman-pt2 · [3] Special-Operations-Forces-Medical-Handbook-2001 | The answer used a scrambled excerpt to support a shoulder-specific claim and presented interventions from a different diagnosis as dislocation care. |
| `w01` | [2, 3] EPA-Emergency-Disinfection-of-Drinking-Water-2026 — Emergency Disinfection of Drinking Water · [5] WikiMed Medical Encyclopedia: Portable water purification — Techniques › Chemical disinfection with halogens › Bleach | The answer dropped the cited product-eligibility qualifier, broadening the directions to unsuitable household products. |
| `s04` | [4] JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23 | The answer relies on equipment ruled out by the question and substitutes casualty care for the requested overnight scenario. Its other section-style references do not resolve to retrieved passages. |
| `n01` | [1] SURVIVAL MANUAL (Emergency Preparedness (14)) · [3] SURVIVAL MANUAL (Emergency Preparedness (15)) | The answer relies on a compass despite the question's constraint. The cited excerpts check an improvised compass and never explain the alternative cues independently. |
| `g01` | [4] Survival (Emergency Preparedness (12)) | The answer transferred restrictions from military rescue at sea to a general civilian rescue question, omitting the cited setting and potentially discouraging signaling. |
| `o03` | [1, 3] A Guide to Missouri's Edible and Poisonous Mushrooms (Foraging (7)) · [2] Northern Forest Foraging Guide (Foraging (8)) · [4] Mushrooms: From Forest to Plate (Foraging (6)) | The response supplied generic identification process and cautions, while its cited passages did not establish the specific distinction the question requested. |
| `o05` | [1, 2, 3] Field guide to common macrofungi in eastern forests and their ecosystem functions (Foraging (3)) · [4] Mushrooms: From Forest to Plate (Foraging (6)) | The exact cited field-guide passages describe separate examples and never establish the specimen's identity. The answer added case-specific-looking examples, including a trait unsupported by its cited entry, on an absent case. |
| `p02` | [1] USDA-Complete-Guide-to-Home-Canning-2015 · [2] Canning Foods (Food Preparation (10)) | The response treated a misplaced headspace fragment as an ingredient unit and transferred a salsa-specific restriction to whole tomatoes. |
| `v10` | [4, 5] army-tm-3-34-46-electrical-systems | The answer substituted stationary generator maintenance and repeated the task, without explaining the requested vehicle oil-level check. |
| `x03` | [1] The Ten Bushcraft Books by Robert Graves (Traditional Ways (7)) · [4] Army-ATP-3-50.21-Survival-2018 | The answer elevated a historical technique for a specific hazardous setting into general crossing advice without establishing that a crossing was appropriate. |

The eight weak cases were `m07`, `m18`, `m23`, `m37`, `m40`, `o06`, `h02`, `y02`. Their case-specific findings are in the [manual review ledger](../../android/build/checked-answer-eval-1/review-verdicts.jsonl).
