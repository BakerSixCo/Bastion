# Kit coverage on the emulator

## Measurement scope

The test branch starts at `23963a1`. `KitRetrievalEvalTest` now accepts an optional `questions` basename under app media. Its default `kit-questions.json` retains the original row and corpus validation. Alternate sets use the same row validation and scoring with their own topic counts.

The emulator app APK came from the preceding `historic-enforce-1` work, source commit `15c9cad`, SHA-256 `06cca75fd566a19da572b709416ee3728191d223b8786e58bd110ae33aa9597f`. The APK contains the historic filename policy. Reinstalling that APK in place kept the deployed policy and the live index, including the refreshed canning guide, fixed across the two measurements. The test APK came from this branch.

The repository's tuning and frozen holdout JSON were retained byte for byte. I made runtime copies containing verbatim rows for the measured cases. Seven safety-sensitive cases were held out of the device run. The measured denominator is therefore 104 cases.

| Set | Repository rows | Measured answerable | Measured unanswerable | Held IDs |
|---|---:|---:|---:|---|
| Tuning | 67 | 56 | 8 | `kc001`, `kc051`, `kc151` |
| Frozen holdout | 44 | 35 | 5 | `kc011`, `kc143`, `kc154`, `kt05` |

The runs use the indexed device corpus from kit-3 measurement, including its documented transfer omissions and pending import. A search miss for a filename missing from that corpus measures this device setup.

## Classification

- **A, anchor/extraction.** The expected file appears in the first three distinct sources, but the anchor does not match a returned passage. Temporary instrumentation compared the selected passages, the on-device extracted document, and the indexed chunks. The report gives structural evidence without reproducing the answer text.
- **B, search miss.** The expected file is absent from the first three logged sources. This leaves positions four and five undetermined.

The unanswerable cases measure candidate exposure. The test did not generate answers. Holdout scoring was independent of tuning.

The two scoped files were pushed into app media under their respective basenames. Their SHA-256 digests after transfer were `820fc77359cee59329fd7877fcfa7c268053043862381b02764e2d022a4fabfc` (tuning) and `d3653c268105129ab7c9e413578bcc3186073c4d6552d8defd82aa0db2426cb3` (holdout). The default kit-3 file retained its verified hash.

## Default and regression tests

- **Install and run, tested on emulator-5554.** Both APKs were installed with `adb install -r`. The scoped sets and the default set were measured serially with `adb shell am instrument -w`.
- **Final test APK, tested on PC and emulator-5554.** Offline `:app:assembleDebugAndroidTest` succeeded after the temporary anchor diagnostics were removed. The rebuilt APK installed in place successfully.
- **Default argument behavior, tested on emulator-5554.** Invoking `KitRetrievalEvalTest` with no `questions` argument reproduced the preceding historic-policy run's `3/44` score and exact HIT IDs (`el03`, `at01`, and `hc03`). All eight default negative probes returned candidates.
- **Legacy retrieval baselines, tested on emulator-5554.** `RetrievalEvalTest` passed **13/13**. The combined suite skipped the exact-one-ZIM test with four references present. A dedicated WikiMed-only rerun repeated the established **13/14 failure**, with the same CPR compression-rate miss. The other three ZIM filenames were restored. The device finished with 2,441,936 KiB free. [Default and library baseline](../../android/build/kit-coverage-1/combined-logcat.txt) [WikiMed-only result](../../android/build/kit-coverage-1/wikimed-instrumentation.txt)

## Tuning results

**32/56 HIT (57.1%)**, 1 category-A and 23 category-B misses. All 8 measured negative probes returned passages. [Fresh tuning log](../../android/build/kit-coverage-1/tuning-logcat.txt) [Instrumentation output](../../android/build/kit-coverage-1/tuning-instrumentation.txt)

| Topic | HIT | MISS |
|---|---:|---:|
| navigation | 1 | 2 |
| trauma-care | 8 | 2 |
| cbrn | 4 | 3 |
| radio-comms | 0 | 7 |
| incident-response | 0 | 1 |
| environmental-injury | 6 | 0 |
| electronics | 2 | 4 |
| food-production | 1 | 4 |
| general-medicine | 7 | 0 |
| water-sanitation | 1 | 1 |
| hunting-fishing-regs | 1 | 0 |
| foraging | 1 | 0 |

### Every tuning miss

| ID | Topic | Expected file | Source page | Classification | First three distinct files returned |
|---|---|---|---:|---|---|
| `kc003` | navigation | `ATAK-CIV-User-Guide-v5.5-2025.pdf` | 75 | B. Expected file is outside the logged top three. | `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf`, `WHO-ICRC-Basic-Emergency-Care-2018.pdf` |
| `kc035` | radio-comms | `CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf` | 67 | B. Expected file is absent from the device index. | `Idaho-Big-Game-Seasons-Rules-2026.pdf`, `Idaho-Moose-Sheep-Goat-2025-2026.pdf`, `Idaho-Migratory-Game-Bird-2026-2027.pdf` |
| `kc042` | radio-comms | `FCC-Personal-Radio-Services-Channels-2026.md` | 5 | B. Expected file is outside the logged top three. | `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `Idaho-Big-Game-Seasons-Rules-2026.pdf` |
| `kc045` | incident-response | `FEMA-Are-You-Ready-P-2064-2020.pdf` | 12 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc061` | trauma-care | `JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf` | 27 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim`, `JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf`, `wwwnc.cdc.gov_en_all_2024-11.zim` |
| `kc091` | radio-comms | `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | 1 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc108` | electronics | `Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf` | 250 | B. Expected file is outside the logged top three. | `Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc116` | radio-comms | `Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf` | 50 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim`, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `WHO-ICRC-Basic-Emergency-Care-2018.pdf` |
| `kc119` | food-production | `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` | 65 | B. Expected file is outside the logged top three. | `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf`, `Army-TB-MED-507-Heat-Stress-Control-2022.pdf`, `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf` |
| `kc173` | water-sanitation | `Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf` | 8 | A. Exact anchor occurs in extracted text and an indexed chunk outside the selected passage. | `Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf` |
| `kc176` | radio-comms | `CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf` | 16 | B. Expected file is absent from the device index. | `Idaho-Migratory-Game-Bird-2026-2027.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc181` | cbrn | `FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf` | 43 | B. Expected file is outside the logged top three. | `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc185` | cbrn | `FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf` | 238 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf`, `AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf` |
| `kc186` | cbrn | `FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf` | 144 | B. Expected file is outside the logged top three. | `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf` |
| `kc219` | navigation | `NWCG-Basic-Land-Navigation-PMS-475-2016.pdf` | 19 | B. Expected file is outside the logged top three. | `files/Emergency Preparedness (14).pdf`, `files/Emergency Preparedness (15).pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc229` | electronics | `Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf` | 33 | B. Expected file is outside the logged top three. | `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-TB-MED-507-Heat-Stress-Control-2022.pdf` |
| `kc234` | electronics | `Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf` | 159 | B. Expected file is outside the logged top three. | `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc237` | electronics | `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf` | 13 | B. Expected file is outside the logged top three. | `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `Army-TB-MED-577-Field-Water-Supplies-2010.pdf` |
| `kc242` | radio-comms | `Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf` | 186 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `kc246` | radio-comms | `Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf` | 70 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/warpsychiatry.pdf`, `Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc249` | food-production | `PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf` | 39 | B. Expected file is outside the logged top three. | `WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf`, `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf` |
| `kc259` | food-production | `USDA-Complete-Guide-to-Home-Canning-2015.pdf` | 39 | B. Expected file is outside the logged top three. | `files/Food Preparation (10).pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `files/Food Preparation (12).pdf` |
| `kc260` | food-production | `USDA-FSIS-Meat-Food-Safety-2026.md` | 6 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/ships.pdf`, `files/Food Preparation (14).pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc264` | trauma-care | `WHO-ICRC-Basic-Emergency-Care-2018.pdf` | 56 | B. Expected file is outside the logged top three. | `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |

### Tuning unanswerable cases

| ID | Passages | Distinct files returned |
|---|---:|---|
| `kt01` | 5 | `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`, `irp.fas.org/doddir/milmed/corpsman-pt2.pdf`, `Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf`, `nhs.uk_en_medicines_2026-09b.zim`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `kt06` | 4 | `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `irp.fas.org/doddir/milmed/corpsman-pt2.pdf`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `kt07` | 4 | `JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf`, `army-tm-3-34-46-electrical-systems.pdf`, `NOAA-Weather-Radio-Stations-US.md` |
| `kt08` | 5 | `NOAA-Weather-Radio-Stations-US.md`, `Meshtastic-User-Guide-2026-11.md`, `irp.fas.org/doddir/milmed/dosimetry.pdf` |
| `kt09` | 5 | `FEMA-Are-You-Ready-P-2064-2020.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kt12` | 5 | `WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf`, `JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `kt13` | 4 | `irp.fas.org/doddir/milmed/surghand.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kt14` | 3 | `Meshtastic-User-Guide-2026-11.md` |

For `kc173`, one selected passage came from the expected file. Both full-text and indexed-chunk exact checks were true. No tested Unicode or wrap transform recovered the anchor in the selected passage. The evidence points to passage selection within that file.

## Frozen holdout results

**16/35 HIT (45.7%)**, 0 category-A and 19 category-B misses. All 5 measured negative probes returned passages. [Fresh holdout log](../../android/build/kit-coverage-1/holdout-logcat.txt) [Instrumentation output](../../android/build/kit-coverage-1/holdout-instrumentation.txt)

| Topic | HIT | MISS |
|---|---:|---:|
| navigation | 0 | 2 |
| cbrn | 3 | 0 |
| general-medicine | 3 | 2 |
| environmental-injury | 3 | 1 |
| trauma-care | 4 | 3 |
| electronics | 0 | 4 |
| food-production | 1 | 3 |
| radio-comms | 1 | 3 |
| water-sanitation | 1 | 0 |
| incident-response | 0 | 1 |

### Every holdout miss

| ID | Topic | Expected file | Source page | Classification | First three distinct files returned |
|---|---|---|---:|---|---|
| `kc004` | navigation | `ATAK-CIV-User-Guide-v5.5-2025.pdf` | 9 | B. Expected file is outside the logged top three. | `Idaho-Fishing-Seasons-Rules-2025-2027.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-ATP-4-02.85-Chemical-Casualties-2016.pdf` |
| `kc083` | general-medicine | `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` | 124 | B. Expected file is outside the logged top three. | `Army-ATP-4-02.85-Chemical-Casualties-2016.pdf`, `Army-TB-MED-507-Heat-Stress-Control-2022.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc087` | navigation | `NWCG-Basic-Land-Navigation-PMS-475-2016.pdf` | 75 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, `irp.fas.org/doddir/milmed/corpsman-pt1.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc105` | electronics | `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf` | 108 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim`, `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf` |
| `kc120` | food-production | `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` | 84 | B. Expected file is outside the logged top three. | `Army-ATP-3-50.21-Survival-2018.pdf`, `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf` |
| `kc126` | radio-comms | `USCG-NAVCEN-Marine-VHF-Channels-2026.md` | 5 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, `Army-TB-MED-507-Heat-Stress-Control-2022.pdf`, `irp.fas.org/doddir/milmed/corpsman-pt1.pdf` |
| `kc147` | trauma-care | `Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf` | 129 | B. Expected file is outside the logged top three. | `JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf`, `JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf` |
| `kc165` | environmental-injury | `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf` | 58 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf`, `JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf` |
| `kc189` | general-medicine | `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` | 116 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc196` | trauma-care | `JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf` | 21 | B. Expected file is outside the logged top three. | `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf`, `WHO-ICRC-Basic-Emergency-Care-2018.pdf` |
| `kc198` | trauma-care | `JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf` | 14 | B. Expected file is outside the logged top three. | `nhs.uk_en_medicines_2026-09b.zim`, `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `Idaho-Migratory-Game-Bird-2026-2027.pdf` |
| `kc220` | incident-response | `NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf` | 101 | B. Expected file is outside the logged top three. | `Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf`, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf` |
| `kc231` | electronics | `Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf` | 135 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc233` | electronics | `Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf` | 170 | B. Expected file is outside the logged top three. | `Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf`, `files/Emergency Preparedness (7).pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc238` | electronics | `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf` | 75 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/malaria.pdf`, `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf`, `irp.fas.org/doddir/milmed/milderm.pdf` |
| `kc243` | radio-comms | `Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf` | 225 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, `irp.fas.org/doddir/milmed/dosimetry.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `kc250` | food-production | `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` | 69 | B. Expected file is outside the logged top three. | `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf`, `Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf` |
| `kc256` | radio-comms | `USCG-NAVCEN-Marine-VHF-Channels-2026.md` | 3 | B. Expected file is outside the logged top three. | `irp.fas.org/doddir/milmed/corpsman-pt1.pdf`, `irp.fas.org/doddir/milmed/preventive.pdf`, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` |
| `kc257` | food-production | `USDA-Complete-Guide-to-Home-Canning-2015.pdf` | 120 | B. Expected file is outside the logged top three. | `Army-TB-MED-507-Heat-Stress-Control-2022.pdf`, `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |

### Frozen holdout unanswerable cases

| ID | Passages | Distinct files returned |
|---|---:|---|
| `kt02` | 5 | `irp.fas.org/doddir/milmed/corpsman-pt2.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `files/Hunting Trapping (3).pdf` |
| `kt03` | 5 | `NOAA-Weather-Radio-Stations-US.md`, `irp.fas.org/doddir/milmed/preventive.pdf`, `FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf` |
| `kt04` | 4 | `wikipedia_en_medicine_nopic_2026-10.zim`, `files/Emergency Preparedness (16).pdf` |
| `kt10` | 2 | `files/Emergency Preparedness (16).pdf`, `Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf` |
| `kt11` | 5 | `wikipedia_en_medicine_nopic_2026-10.zim`, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` |
