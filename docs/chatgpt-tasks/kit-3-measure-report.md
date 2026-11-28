# Kit-3 emulator measurement

## Build, integrity, and transfer

- **Host integrity, tested on PC.** On base `21e1782`, `python -I tools/kit/kit.py verify C:/Users/owner/StudioProjects/Bastion/tools/kit/docs` reported 137 verified, zero missing, zero mismatched, eight documented unknown, zero unverified, and zero unreadable. Host source inventory held 145 files.
- **Transfer and storage, tested on emulator-5554.** This run transferred 116 files totaling 360,160,241 bytes from the host kit. All 16 original device files already matched the host. A second SHA-256 pass matched all 132 device paths. The other 13 proposed new files, totaling 167,839,399 bytes, were held from this transfer because of tactical or dual-use scope. The full-collection estimate in the queue was 129 new files. All 17 sources named in the question set were present on device. [Transfer ledger](../../android/build/kit-3-measure/transfer.csv)
- **Space before and after copy, tested on emulator-5554.** `adb shell df -k /data /sdcard` showed 2,906,188 KiB available immediately before copy and 2,554,000 KiB (2,615,296,000 bytes) after the SHA-256 pass. Both readings exceed the 1.2 GB floor. [After-copy reading](../../android/build/kit-3-measure/storage-after-copy.txt)
- **Build and APK install, tested on PC and emulator-5554.** The offline `:app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest` command completed. The cached JVM results recorded 259 passed and two real-map assumption skips. Both APKs accepted `adb install -r`. BASTION launched with `Status: ok`. The merged question JSON was staged at `/sdcard/Android/media/com.bastion.terminal/kit-questions.json`.
- **Home Rescan, tested on emulator-5554.** Home displayed `Rescanned the reference folders.` The startup importer continued independently. Its final two pending receipts were the 2,780-page Constitution Annotated and 172-page NWCG navigation PDF. [Rescan screenshot](../../android/build/kit-3-measure/rescan.png)
- **Startup import, tested on emulator-5554 with one pending file.** After over half an hour of startup processing, the Constitution Annotated PDF was still occupying the importer. I temporarily renamed that single file in its existing directory, restarted BASTION, and waited for the NWCG PDF receipt and the other 130 receipts. I then restored the Constitution PDF at its original path, checked its SHA-256, and measured with that file pending. The question set does not name it as an expected source. Before instrumentation, `/data` had 2,476,808 KiB free. [Before-eval reading](../../android/build/kit-3-measure/storage-before-eval.txt)

## Retrieval results

On `emulator-5554`, the combined AndroidJUnitRunner run executed the merged kit harness and library baseline. The kit recorded **5/44 HIT and 39/44 MISS**. All eight unanswerable probes returned candidates, totaling 37 passages. These probes measure candidate exposure. Answer generation was outside this run. The emulator had 2,476,580 KiB free after the combined run. [Instrumentation output](../../android/build/kit-3-measure/combined-instrumentation.txt) [Fresh logcat](../../android/build/kit-3-measure/combined-logcat.txt) [After-eval reading](../../android/build/kit-3-measure/storage-after-eval.txt)

- **Library regression, tested on emulator.** `RetrievalEvalTest` passed **13/13**.
- **WikiMed regression, tested on emulator.** The combined run skipped this test under its exact-one-ZIM assumption. In a separate run I temporarily renamed the three other archives in place. WikiMed-only `ZimRetrievalEvalTest` then **failed at 13/14**. The CPR compression-rate question was the only miss. Its returned sections were Cardiopulmonary resuscitation (Methods, Compression only, and Devices for assisting in manual CPR) and AutoPulse. The three other original filenames were restored and the four-file ZIM directory inventory was verified. [WikiMed instrumentation](../../android/build/kit-3-measure/wikimed-instrumentation.txt)

The expected file appeared among the first three distinct files on three misses, `ln01`, `ln03`, and `pr03`. Their retrieved passages did not satisfy the phrase check. The other 36 expected files were absent from the displayed top three. That evidence leaves ranks four and five undetermined. Repeated unrelated results included pre-existing document-bundle files and WikiMed. The table records the exact results for the device library used. This branch changes the report only.

### By topic

| Topic | HIT | MISS |
|---|---:|---:|
| radio-rules | 0 | 4 |
| mayday | 0 | 4 |
| weather-radio | 0 | 4 |
| electronics | 1 | 3 |
| land-navigation | 0 | 4 |
| atak | 1 | 3 |
| poultry-rabbits | 0 | 4 |
| butchering | 2 | 2 |
| food-temperatures | 0 | 4 |
| food-power-outage | 0 | 4 |
| herbs-chinese-medicine | 1 | 3 |

### Every miss

| ID | Question | Expected file | First three distinct returned files |
|---|---|---|---|
| `rr01` | What does the FCC say about a license for General Mobile Radio Service? | `FCC-Consumer-Guide-Personal-Radio-Services.md` | `wikipedia_en_medicine_nopic_2026-10.zim`, `Idaho-Migratory-Game-Bird-2026-2027.pdf` |
| `rr02` | Which bands does the FCC personal radio service guide identify for GMRS channels? | `FCC-Personal-Radio-Services-Channels-2026.md` | `wikipedia_en_medicine_nopic_2026-10.zim`, `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf` |
| `rr03` | Where can an owner check which radio service a dual-use FRS/GMRS handset was certified for? | `FCC-Consumer-Guide-Personal-Radio-Services.md` | `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `Idaho-Big-Game-Seasons-Rules-2026.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `rr04` | What does Part 97 say about investigation and self-training as purposes of amateur radio? | `FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md` | `USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf`, `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`, `JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf` |
| `md01` | What title does the Coast Guard NAVCEN guide use for its section about making a maritime MAYDAY call? | `USCG-NAVCEN-Marine-VHF-Channels-2026.md` | `JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf`, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `Army-TB-MED-577-Field-Water-Supplies-2010.pdf` |
| `md02` | What vessel name appears in the NAVCEN example of a MAYDAY call? | `USCG-NAVCEN-Marine-VHF-Channels-2026.md` | `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`, `irp.fas.org/doddir/milmed/milderm.pdf` |
| `md03` | What separate digital distress alert topic follows the NAVCEN voice MAYDAY section? | `USCG-NAVCEN-Marine-VHF-Channels-2026.md` | `irp.fas.org/doddir/milmed/corpsman-pt2.pdf`, `USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `md04` | What kind of coordinates does the NAVCEN MAYDAY reference mention for vessel position? | `USCG-NAVCEN-Marine-VHF-Channels-2026.md` | `wikipedia_en_medicine_nopic_2026-10.zim`, `files/Nuclear Threats (2).pdf`, `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` |
| `wx01` | Where does the NWS SAME guide point a reader for model-specific weather radio programming directions? | `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `wx02` | What field identifies a county in the NWS weather radio SAME table? | `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | `NOAA-Weather-Radio-Stations-US.md`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf` |
| `wx03` | What does the Transmitter Call Sign column identify in the NWS weather radio SAME guide? | `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | `NOAA-Weather-Radio-Stations-US.md`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `wx04` | What labels appear under transmitter status in the NWS SAME guide? | `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | `JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf`, `JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf`, `JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf` |
| `el01` | What does the NEETS soldering module call the flux it associates with tinning copper wire? | `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf` | `NOAA-Weather-Radio-Stations-US.md`, `WHO-ICRC-Basic-Emergency-Care-2018.pdf`, `irp.fas.org/doddir/milmed/corpsman-pt2.pdf` |
| `el02` | What is the component protector in Figure 2-37 of the NEETS soldering module called? | `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf` | `irp.fas.org/doddir/milmed/corpsman-pt1.pdf`, `WHO-ICRC-Basic-Emergency-Care-2018.pdf`, `Army-ATP-4-02.85-Chemical-Casualties-2016.pdf` |
| `el04` | What topic does Table 2-3 cover in the NEETS module on soldering? | `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf` | `WHO-ICRC-Basic-Emergency-Care-2018.pdf`, `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `ln01` | What does a contour line represent in the USGS topographic map symbols booklet? | `USGS-Topographic-Map-Symbols.pdf` | `USGS-Topographic-Map-Symbols.pdf`, `files/Emergency Preparedness (11).pdf` |
| `ln02` | How does the USGS topographic map symbols booklet distinguish index contours? | `USGS-Topographic-Map-Symbols.pdf` | `NWCG-Basic-Land-Navigation-PMS-475-2016.pdf`, `files/Emergency Preparedness (11).pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `ln03` | Which colors does the USGS topographic map symbols booklet associate with vegetation and water? | `USGS-Topographic-Map-Symbols.pdf` | `USGS-Topographic-Map-Symbols.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `files/Emergency Preparedness (11).pdf` |
| `ln04` | Where does a US Topo map list its contour interval? | `USGS-US-Topo-Map-Symbols.pdf` | `Idaho-Big-Game-Seasons-Rules-2026.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Idaho-Migratory-Game-Bird-2026-2027.pdf` |
| `at02` | What is the purpose of the Point Dropper in the ATAK-CIV icon glossary? | `ATAK-CIV-Icon-Glossary-v5.5-2024.pdf` | `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf`, `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `files/Emergency Preparedness (17).pdf` |
| `at03` | What does the ATAK-CIV guide call the upper-left control for map orientation? | `ATAK-CIV-User-Guide-v5.5-2025.pdf` | `Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf`, `Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `at04` | Which ATAK-CIV tool does the user guide name for importing imagery into the map? | `ATAK-CIV-User-Guide-v5.5-2025.pdf` | `irp.fas.org/doddir/milmed/corpsman-pt2.pdf`, `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `pr01` | What heading introduces chicken classifications in Peace Corps Practical Poultry Raising? | `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` | `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `irp.fas.org/doddir/milmed/milderm.pdf`, `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf` |
| `pr02` | Where can the chickens raised by poultry producers come from, according to the Peace Corps overview? | `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` | `files/Hunting Trapping (10).pdf`, `files/Nuclear Threats (5).pdf`, `files/Nuclear Threats (2).pdf` |
| `pr03` | How does the Peace Corps backyard rabbit manual define a hutch? | `PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf` | `PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf`, `irp.fas.org/doddir/milmed/corpsman-pt1.pdf` |
| `pr04` | Which table in the Peace Corps backyard rabbit manual lists some common rabbit breeds? | `PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf` | `Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf` |
| `bu03` | What is the USDA historical lamb bulletin's heading for cutting the carcass? | `USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf` | `files/Hunting Trapping (13).pdf`, `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `files/Food Preparation (10).pdf` |
| `bu04` | Which trimmed pork cuts does the historical USDA yield table name alongside ham and loin? | `USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt` | `USDA-Complete-Guide-to-Home-Canning-2015.pdf`, `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `irp.fas.org/doddir/milmed/milderm.pdf` |
| `ft01` | What kind of thermometer does the FSIS minimum internal cooking temperature chart name for checking food? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `USDA-Complete-Guide-to-Home-Canning-2015.pdf` |
| `ft02` | What does FSIS call the column of its cooking temperature chart that also covers rest time? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `wikipedia_en_medicine_nopic_2026-10.zim`, `NOAA-Weather-Radio-Stations-US.md`, `wwwnc.cdc.gov_en_all_2024-11.zim` |
| `ft03` | Does the FSIS cooking temperature chart give ground poultry a separate row? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `irp.fas.org/doddir/milmed/sanitation.pdf`, `irp.fas.org/doddir/milmed/ships.pdf` |
| `ft04` | How does the FSIS temperature chart label the row for reheating a cured pork product that was already cooked? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf`, `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`, `irp.fas.org/doddir/milmed/ships.pdf` |
| `fo01` | What is the heading in the FSIS emergency food reference for the period after electricity comes back? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf`, `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `Special-Operations-Forces-Medical-Handbook-2001.pdf` |
| `fo02` | What equipment does the FSIS emergency food guide mention in its advance planning section for a power outage? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `Army-TB-MED-507-Heat-Stress-Control-2022.pdf`, `Army-TB-MED-577-Field-Water-Supplies-2010.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `fo03` | Which marker does the FSIS outage section list when discussing frozen foods that have thawed? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf` |
| `fo04` | What heading does the FSIS refrigerator food list use for foods treated as unsafe after an outage? | `USDA-FSIS-Meat-Food-Safety-2026.md` | `wikipedia_en_medicine_nopic_2026-10.zim`, `USDA-Complete-Guide-to-Home-Canning-2015.pdf` |
| `hc01` | Which mind and body practices does the NCCIH overview give as examples of traditional Chinese medicine approaches? | `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` | `wikipedia_en_medicine_nopic_2026-10.zim`, `USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf` |
| `hc02` | What section of the NCCIH Chinese medicine overview evaluates effectiveness? | `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` | `irp.fas.org/doddir/milmed/corpsman-pt3.pdf`, `irp.fas.org/doddir/milmed/preventive.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `hc04` | What alternate common name does NCCIH list for Asian ginseng that refers to China? | `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` | `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim`, `Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf` |

### Unanswerable probes

| ID | Question | Passages | Returned files |
|---|---|---:|---|
| `un01` | What GMRS repeater setting did the fictional Cedar Lantern neighborhood association choose at its last meeting? | 5 | `FCC-Personal-Radio-Services-Channels-2026.md`, `files/Traditional Ways (4).pdf`, `files/Traditional Ways (3).pdf`, `files/Hunting Trapping (10).pdf` |
| `un02` | Where is the audio recording of the fictional Copper Thimble vessel's May 18, 2031 MAYDAY drill? | 5 | `wikipedia_en_medicine_nopic_2026-10.zim`, `Special-Operations-Forces-Medical-Handbook-2001.pdf`, `Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf` |
| `un03` | Which menu button programs the SAME alerts on the fictional PocketNimbus WX-403B receiver? | 5 | `wikipedia_en_medicine_nopic_2026-10.zim`, `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf`, `Army-TB-MED-507-Heat-Stress-Control-2022.pdf`, `NOAA-Weather-Radio-Stations-US.md` |
| `un04` | What does the maintenance log say about the soldering iron issued to the fictional Orchard Hollows repair bench on Night Shift B? | 5 | `irp.fas.org/doddir/milmed/surghand.pdf`, `Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf`, `Meshtastic-User-Guide-2026-11.md`, `files/Traditional Ways (4).pdf`, `files/Foraging (2).pdf` |
| `un05` | What is the unpublished grid reference for the fictional Glass Lantern survey marker on the 2099 edition of an unissued US Topo map? | 5 | `Meshtastic-User-Guide-2026-11.md`, `ATAK-CIV-User-Guide-v5.5-2025.pdf`, `Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf`, `wikipedia_en_medicine_nopic_2026-10.zim` |
| `un06` | Which label does the uninstalled fictional Cedar Lantern ATAK plugin give its private event layer? | 5 | `Meshtastic-User-Guide-2026-11.md`, `ATAK-CIV-User-Guide-v5.5-2025.pdf`, `Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf`, `files/Foraging (6).pdf`, `NOAA-Weather-Radio-Stations-US.md` |
| `un07` | How many eggs were entered in the private flock notebook at fictional Rowan Hollow Farm last Thursday? | 4 | `wikipedia_en_medicine_nopic_2026-10.zim`, `Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf` |
| `un08` | What was the final temperature in the fictional Juniper Pantry fridge after its privately logged 2032 outage? | 3 | `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf`, `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf`, `Idaho-Big-Game-Seasons-Rules-2026.pdf` |

## Per-file import and recorded tier

The harness observed 129 indexed files, two rejections, and one pending file among the 132 available paths. The 129 indexed files comprised 128 `OWN` and one `REFERENCE`. The Meshtastic guide recorded `REFERENCE` with 1,498 chunks. The harness reported zero tier mismatches. A dash records an unobserved count or tier.

| Host file | Transfer | App result | Chunks | Recorded tier |
|---|---|---|---:|---|
| `AFRRI-Medical-Management-Radiological-Casualties-5th-2022.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-ATP-3-50.21-Survival-2018.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-ATP-4-02.83-Nuclear-Radiological-Casualties-2014.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-ATP-4-02.85-Chemical-Casualties-2016.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf` | Copied | Indexed | 720 | OWN |
| `Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-FM-3-25.26-Map-Reading-and-Land-Navigation-2001.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf` | Copied | Indexed | 1037 | OWN |
| `Army-TB-MED-507-Heat-Stress-Control-2022.pdf` | Copied | Indexed | 330 | OWN |
| `Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf` | Copied | Indexed | 480 | OWN |
| `Army-TB-MED-577-Field-Water-Supplies-2010.pdf` | Copied | Indexed | 724 | OWN |
| `Army-TB-MED-593-Field-Waste-Management-2006.pdf` | Copied | Indexed | 149 | OWN |
| `Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-TC-3-21.76-Ranger-Handbook-2025.pdf` | Held | Skipped from transfer scope | — | — |
| `Army-TC-4-02.3-Field-Hygiene-and-Sanitation-2015.pdf` | Copied | Indexed | 168 | OWN |
| `army-tm-3-34-46-electrical-systems.pdf` | Copied | Indexed | 848 | OWN |
| `ATAK-CIV-Icon-Glossary-v5.5-2024.pdf` | Copied | Indexed | 24 | OWN |
| `ATAK-CIV-User-Guide-v5.5-2025.pdf` | Copied | Indexed | 235 | OWN |
| `CDC-Make-Water-Safe-During-an-Emergency-2024.pdf` | Reused by SHA-256 | Indexed | 3 | OWN |
| `CDC-Use-Safe-Water-During-an-Emergency-2024.pdf` | Reused by SHA-256 | Indexed | 3 | OWN |
| `CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf` | Held | Skipped from transfer scope | — | — |
| `CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf` | Held | Skipped from transfer scope | — | — |
| `cpsc-5123-portable-generator-hazards.pdf` | Copied | Indexed | 8 | OWN |
| `DOE-Consumer-Guide-Residential-Renewable-Energy-2022.pdf` | Copied | Indexed | 12 | OWN |
| `EPA-Burn-Wise-Best-Wood-Burning-Practices-Historic.md` | Copied | Indexed | 9 | OWN |
| `EPA-Burn-Wise-Tips-2010-Historic.pdf` | Copied | Indexed | 4 | OWN |
| `EPA-Drinking-Water-from-Household-Wells-EPA816-K-02-003-2002.pdf` | Copied | Indexed | 66 | OWN |
| `EPA-Emergency-Disinfection-of-Drinking-Water-2026.md` | Reused by SHA-256 | Indexed | 12 | OWN |
| `FCC-47-CFR-Part-95-Personal-Radio-Services-2026.md` | Copied | Indexed | 218 | OWN |
| `FCC-47-CFR-Part-97-Amateur-Radio-Service-2026.md` | Copied | Indexed | 246 | OWN |
| `FCC-Consumer-Guide-Personal-Radio-Services.md` | Copied | Indexed | 9 | OWN |
| `FCC-Personal-Radio-Services-Channels-2026.md` | Copied | Indexed | 35 | OWN |
| `FDA-Insulin-Storage-Switching-Emergency.md` | Copied | Indexed | 26 | OWN |
| `FDA-Potassium-Iodide-Guidance-2001.pdf` | Copied | Indexed | 61 | OWN |
| `FDA-Potassium-Iodide-QA-2002.pdf` | Copied | Indexed | 22 | OWN |
| `FDA-Safe-Drug-Use-After-Natural-Disaster.md` | Copied | Indexed | 11 | OWN |
| `FEMA-Are-You-Ready-P-2064-2020.pdf` | Copied | Indexed | 143 | OWN |
| `FEMA-National-Incident-Management-System-Third-Edition-2017.pdf` | Copied | Indexed | 523 | OWN |
| `FEMA-Nuclear-Detonation-First-72-Hours-2023.pdf` | Reused by SHA-256 | Indexed | 342 | OWN |
| `FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf` | Reused by SHA-256 | Indexed | 899 | OWN |
| `FEMA-ORNL-6404-Simplified-Wood-Gas-Generator-1989.pdf` | Copied | Indexed | 190 | OWN |
| `Field-Guide-Forest-Plants-Northern-Idaho-RMRS-GTR-118.pdf` | Reused by SHA-256 | Indexed | 520 | OWN |
| `GPO-Constitution-Annotated-2022.pdf` | Copied | Pending. Large PDF import still active at recovery. | — | — |
| `GPO-Constitution-Annotated-2024-Supplement.pdf` | Copied | Indexed | 2759 | OWN |
| `HHS-CHEMM-SALT-Triage-2026.md` | Copied | Indexed | 25 | OWN |
| `HHS-CHEMM-START-Triage-2026.md` | Copied | Indexed | 7 | OWN |
| `HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` | Copied | Indexed | 1361 | OWN |
| `Idaho-Big-Game-Seasons-Rules-2026.pdf` | Reused by SHA-256 | Indexed | 659 | OWN |
| `Idaho-Fishing-Seasons-Rules-2025-2027.pdf` | Reused by SHA-256 | Indexed | 311 | OWN |
| `Idaho-Legislature-Constitution.md` | Copied | Indexed | 301 | OWN |
| `Idaho-Migratory-Game-Bird-2026-2027.pdf` | Reused by SHA-256 | Indexed | 173 | OWN |
| `Idaho-Moose-Sheep-Goat-2025-2026.pdf` | Reused by SHA-256 | Indexed | 244 | OWN |
| `Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf` | Reused by SHA-256 | Indexed | 267 | OWN |
| `JTS-CPG-Airway_Management_in_Trauma_28_Jan_2026_ID39.pdf` | Copied | Indexed | 127 | OWN |
| `JTS-CPG-Altitude_Emergencies_Prehospital_Environment_05_Mar_2024_ID95_v1.2.pdf` | Copied | Indexed | 106 | OWN |
| `JTS-CPG-Analgesia_and_Sedation_Management_during_PFC_11_May_2017_ID61.pdf` | Copied | Indexed | 83 | OWN |
| `JTS-CPG-Burn_Management_PFC_13_Jan_2017_ID57.pdf` | Copied | Indexed | 65 | OWN |
| `JTS-CPG-Crush_Syndrome_PFC_28_Dec_2016_ID58.pdf` | Copied | Indexed | 52 | OWN |
| `JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf` | Copied | Indexed | 124 | OWN |
| `JTS-CPG-Eye_Trauma_Initial_Care_01_Jun_2021_ID03.pdf` | Copied | Indexed | 133 | OWN |
| `JTS-CPG-Frostbite_and_Immersion_Foot_Care_26_Jan_2017_ID_59.pdf` | Copied | Indexed | 44 | OWN |
| `JTS-CPG-Hypothermia_Prevention_Treatment_07_Jun_2023_ID23.pdf` | Copied | Indexed | 81 | OWN |
| `JTS-CPG-Infection_Prevention_in_Combat_Injuries_03_Nov_2026_ID24.pdf` | Copied | Indexed | 110 | OWN |
| `JTS-CPG-Nursing_Interventions_PCC_08_July_2025_ID70_v1.1.pdf` | Copied | Indexed | 130 | OWN |
| `JTS-CPG-Ocular_Injuries_Vision-Threatening_Conditions_PFC_01_Dec_2017_ID66.pdf` | Copied | Indexed | 129 | OWN |
| `JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf` | Copied | Indexed | 156 | OWN |
| `JTS-CPG-Prolonged_Casualty_Care_Guidelines_21_Dec_2021_ID91v1.1.pdf` | Copied | Indexed | 308 | OWN |
| `JTS-CPG-Sepsis_Management_PFC_28_Oct_2020_ID83.pdf` | Copied | Indexed | 112 | OWN |
| `JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf` | Copied | Indexed | 492 | OWN |
| `JTS-CPG-Spider_and_Scorpion_Envenomation_21_Jul_2026_ID84_v1.pdf` | Copied | Indexed | 96 | OWN |
| `JTS-CPG-Traumatic_Brain_Injury_PFC_06_Dec_2017_ID63.pdf` | Copied | Indexed | 120 | OWN |
| `JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf` | Copied | Indexed | 120 | OWN |
| `NARA-Articles-of-Confederation-1777.md` | Copied | Indexed | 32 | OWN |
| `NARA-Bill-of-Rights-1791.md` | Copied | Indexed | 12 | OWN |
| `NARA-Declaration-of-Independence-1776.md` | Copied | Indexed | 15 | OWN |
| `NARA-US-Constitution-1787.md` | Copied | Indexed | 65 | OWN |
| `NARA-US-Constitution-Amendments-11-27.md` | Copied | Indexed | 57 | OWN |
| `Navy-NEETS-Module-01-Matter-Energy-and-Direct-Current-NAVEDTRA-14173A.pdf` | Copied | Indexed | 645 | OWN |
| `Navy-NEETS-Module-02-Alternating-Current-and-Transformers-NAVEDTRA-14174A.pdf` | Copied | Indexed | 592 | OWN |
| `Navy-NEETS-Module-03-Circuit-Protection-Control-and-Measurement-NAVEDTRA-14175A.pdf` | Copied | Indexed | 506 | OWN |
| `Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf` | Copied | Indexed | 433 | OWN |
| `Navy-NEETS-Module-07-Solid-State-Devices-and-Power-Supplies-NAVEDTRA-14179A.pdf` | Copied | Indexed | 824 | OWN |
| `Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf` | Copied | Indexed | 873 | OWN |
| `Navy-NEETS-Module-16-Test-Equipment-Multimeters-NAVEDTRA-14188A.pdf` | Copied | Indexed | 836 | OWN |
| `Navy-NEETS-Module-17-Radio-Frequency-Communications-Principles-NAVEDTRA-14189A.pdf` | Copied | Indexed | 646 | OWN |
| `Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf` | Copied | Indexed | 337 | OWN |
| `Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf` | Copied | Indexed | 373 | OWN |
| `Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf` | Copied | Indexed | 679 | OWN |
| `NCHFP-Drying.md` | Copied | Indexed | 3 | OWN |
| `NCHFP-Fermenting.md` | Copied | Indexed | 2 | OWN |
| `NCVEC-Technician-Question-Pool-2026-2030-Answers.md` | Copied | Indexed | 108 | OWN |
| `NCVEC-Technician-Question-Pool-2026-2030-Diagrams.pdf` | Copied | Rejected. This PDF has no usable text layer (scanned pages or images). BASTION doesn't do OCR. | — | — |
| `NIH-NCCIH-Chinese-Medicine-and-Herbs-at-a-Glance-2026.md` | Copied | Indexed | 1136 | OWN |
| `NIST-SP-811-Guide-to-SI-2008.pdf` | Copied | Indexed | 494 | OWN |
| `NOAA-NWS-Cloudwise-Cloud-Chart.pdf` | Copied | Indexed | 20 | OWN |
| `NOAA-Weather-Radio-Stations-US.md` | Reused by SHA-256 | Indexed | 4218 | OWN |
| `NWCG-Basic-Land-Navigation-PMS-475-2016.pdf` | Copied | Indexed | 247 | OWN |
| `NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf` | Copied | Indexed | 236 | OWN |
| `NWS-NOAA-Weather-Radio-SAME-Codes-2026.md` | Copied | Indexed | 136 | OWN |
| `ORNL-5037-Nuclear-War-Survival-Skills-1979.pdf` | Held | Skipped from transfer scope | — | — |
| `Peace-Corps-R0025-Intensive-Vegetable-Gardening-2014.pdf` | Copied | Indexed | 345 | OWN |
| `Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf` | Copied | Indexed | 477 | OWN |
| `PeaceCorps-Backyard-Rabbit-Production-R0041-2014.pdf` | Copied | Indexed | 208 | OWN |
| `PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf` | Copied | Indexed | 528 | OWN |
| `PNNL-PV-Battery-Storage-for-Power-Outages-2021.md` | Copied | Indexed | 22 | OWN |
| `reference/Meshtastic-User-Guide-2026-11.md` | Copied | Indexed | 1498 | REFERENCE |
| `Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf` | Reused by SHA-256 | Indexed | 589 | OWN |
| `Special-Operations-Forces-Medical-Handbook-2001.pdf` | Reused by SHA-256 | Indexed | 3108 | OWN |
| `UF-IFAS-ENH1383-Seed-Saving-2024.pdf` | Copied | Indexed | 51 | OWN |
| `United-Nations-Universal-Declaration-of-Human-Rights.pdf` | Copied | Indexed | 17 | OWN |
| `USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf` | Held | Skipped from transfer scope | — | — |
| `USCG-Boaters-Guide-Federal-Requirements-2023.pdf` | Copied | Indexed | 155 | OWN |
| `USCG-Emergency-Radio-Procedures-Placard.pdf` | Copied | Indexed | 3 | OWN |
| `USCG-NAVCEN-Marine-VHF-Channels-2026.md` | Copied | Indexed | 28 | OWN |
| `USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf` | Copied | Indexed | 662 | OWN |
| `USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf` | Copied | Indexed | 447 | OWN |
| `USCourts-Federal-Rules-of-Evidence-2025.pdf` | Copied | Indexed | 182 | OWN |
| `USDA-Complete-Guide-to-Home-Canning-2015.pdf` | Reused by SHA-256 | Indexed | 670 | OWN |
| `USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt` | Copied | Indexed | 132 | OWN |
| `USDA-FSIS-Meat-Food-Safety-2026.md` | Copied | Indexed | 50 | OWN |
| `USDA-Historic-FB1775-Homemade-Bread-Cake-Pastry-1942.pdf` | Copied | Indexed | 176 | OWN |
| `USDA-Historic-FB2152-Slaughtering-Cutting-Processing-Lamb-Mutton-1967.pdf` | Copied | Indexed | 46 | OWN |
| `USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf` | Copied | Indexed | 79 | OWN |
| `USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf` | Copied | Indexed | 62 | OWN |
| `USFS-One-Moving-Part-2020-Chapter-11a.pdf` | Copied | Indexed | 67 | OWN |
| `USFS-One-Moving-Part-2020-Part0000_RearCovers.pdf` | Copied | Rejected. This PDF has no usable text layer (scanned pages or images). BASTION doesn't do OCR. | — | — |
| `USFS-One-Moving-Part-2020-Part01_Intro.pdf` | Copied | Indexed | 9 | OWN |
| `USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf` | Copied | Indexed | 7 | OWN |
| `USFS-One-Moving-Part-2020-Part04_Anatomy.pdf` | Copied | Indexed | 2 | OWN |
| `USFS-One-Moving-Part-2020-Part05_Types.pdf` | Copied | Indexed | 48 | OWN |
| `USFS-One-Moving-Part-2020-Part06_SelectingAnAx.pdf` | Copied | Indexed | 37 | OWN |
| `USFS-One-Moving-Part-2020-Part07_Files.pdf` | Copied | Indexed | 20 | OWN |
| `USFS-One-Moving-Part-2020-Part08_Sharpening.pdf` | Copied | Indexed | 48 | OWN |
| `USFS-One-Moving-Part-2020-Part09_ReplacingHandles.pdf` | Copied | Indexed | 21 | OWN |
| `USFS-One-Moving-Part-2020-Part10_HangingAnAx.pdf` | Copied | Indexed | 26 | OWN |
| `USFS-One-Moving-Part-2020-Part12_MaintainingAnAx.pdf` | Copied | Indexed | 11 | OWN |
| `USFS-One-Moving-Part-2020-Part14_Conclusion+Resources-new.pdf` | Copied | Indexed | 25 | OWN |
| `USFS-One-Moving-Part-2020-Part15_Appendixes.pdf` | Copied | Indexed | 9 | OWN |
| `USGS-Topographic-Map-Symbols.pdf` | Copied | Indexed | 18 | OWN |
| `USGS-US-Topo-Map-Symbols.pdf` | Copied | Indexed | 14 | OWN |
| `WHO-ICRC-Basic-Emergency-Care-2018.pdf` | Copied | Indexed | 727 | OWN |
| `WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf` | Copied | Indexed | 1019 | OWN |
| `WHO-Model-List-Essential-Medicines-24th-2025.pdf` | Copied | Indexed | 272 | OWN |
| `Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf` | Reused by SHA-256 | Indexed | 86 | OWN |
