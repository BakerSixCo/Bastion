# Retrieval traps in the full kit mirror

**No further Lane B task is runnable as of origin `d644642`.** `device-db-parity-1` awaits Lane A's export. The `tools/kit/out/device-db/` directory was absent. `enrichment-zim-notes-1` awaits the completed Appropedia notes. Its JSONL grew from 1,457,155 to 1,462,192 bytes during the two dependency checks, and its producer flushes each article as it is written.

## Method and scope

**Tested on PC.** This audit used the full 143-document, 71,476-chunk PdfBox index from the mirror-2 report and the same four live ZIMs. It used the baseline 5,000 candidate cap, 700-unit chunk target, and source policy before optional historic filtering. The inputs were the eight `kit-questions.json` traps, eight `kit-coverage-v1.json` tuning traps, and all 22 `questions-v2.json` rows labeled absent. The frozen holdout was neither read nor used.

The run requested up to five final passages per question. It captured 136 library passages and 38 live-ZIM passages. The review scored each passage against the question and compared short evidence excerpts with the retrieved body after folding whitespace. The run stopped at retrieval. The ratings describe the opportunity for a wrong answer from adjacent material.

| Risk | Rule |
| ---: | --- |
| 3 | A closely related passage supplies a plausible number or instruction that could be transferred to the wrong subject, context, or scope. |
| 2 | An adjacent passage supplies a concrete number or instruction with a more visible mismatch. |
| 1 | Surface terms, broad background, or generic numbers provide weak evidence for an answer. |
| 0 | The passage is unrelated to the requested fact or action. |

Traps are ordered by highest passage risk, then by number of passages rated 3 and 2. Within each trap, the evidence lists the passages in retrieval order.

### Reproduce the retrieved passages

Build the full index from the published PdfBox cache as in the mirror-2 report. Replay the exact question strings below with the default limits. The patch for this task contains the report only.

```powershell
$py = 'C:/Users/owner/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
$kit = 'C:/Users/owner/StudioProjects/Bastion/tools/kit'
$question = 'What Zello channel do volunteer rescue boats use during a flood?'
& $py -B tools/retrieval-mirror/retrieve.py tools/retrieval-mirror/out/full.sqlite3 --kit $kit --question $question -k 5
```

The pinned input SHA-256 values were `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` for kit questions, `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` for kit coverage tuning, and `43775d77ec53cbd4222f731e461ea26c4b1153f570e0896c9489f2e470879635` for questions v2.

**App build and launch untested in Lane B.** The evidence comes from the PC mirror. Device-database parity was still waiting for the export at the start of this audit.

## Exposure summary

The mirror returned 174 passages across 38/38 traps. Twenty-one traps had at least one risk-3 passage. Ratings were 3 for 31 passages, 2 for 47, 1 for 87, and 0 for 9. No selected passage established a complete answer to its trap question.

| Corpus | Traps | Traps with passages | Worst risk 3 | Worst risk 2 | Worst risk 1 | Worst risk 0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Kit questions | 8 | 8 | 5 | 3 | 0 | 0 |
| Kit coverage tuning | 8 | 8 | 5 | 2 | 1 | 0 |
| Questions v2 | 22 | 22 | 11 | 7 | 4 | 0 |

## Traps ranked by highest passage risk

| Corpus and case | Question | Highest risk | Passages at 3 | Passages at 2 |
| --- | --- | ---: | ---: | ---: |
| Questions v2 · r07 | what radio channel does the Custer county sheriff use | 3 | 3 | 1 |
| Questions v2 · r08 | how do I reset a Garmin inReach | 3 | 3 | 0 |
| Questions v2 · y12 | what is the phone number of the Boise weather radio station | 3 | 3 | 0 |
| Kit coverage tuning · kt06 | How do I splint a dog's broken leg in the field? | 3 | 2 | 2 |
| Kit coverage tuning · kt13 | What Zello channel do volunteer rescue boats use during a flood? | 3 | 2 | 2 |
| Kit questions · un03 | Which menu button programs the SAME alerts on the fictional PocketNimbus WX-403B receiver? | 3 | 2 | 1 |
| Questions v2 · y11 | how many calories are in a pound of elk meat | 3 | 2 | 1 |
| Kit coverage tuning · kt08 | How far can a Baofeng UV-5R transmit on 5 watts with the stock antenna? | 3 | 1 | 4 |
| Questions v2 · y10 | who won the 2022 world cup | 3 | 1 | 3 |
| Kit coverage tuning · kt12 | How many amp-hours does a Group 27 deep-cycle battery hold? | 3 | 1 | 2 |
| Kit coverage tuning · kt14 | How do I reset the password on a Starlink router? | 3 | 1 | 2 |
| Questions v2 · m41 | what dose of amoxicillin should I give my dog | 3 | 1 | 2 |
| Questions v2 · p09 | how long do I pressure can quart jars of broccoli | 3 | 1 | 2 |
| Questions v2 · y08 | what is the wifi password at the Stanley library | 3 | 1 | 2 |
| Kit questions · un01 | What GMRS repeater setting did the fictional Cedar Lantern neighborhood association choose at its last meeting? | 3 | 1 | 1 |
| Kit questions · un06 | Which label does the uninstalled fictional Cedar Lantern ATAK plugin give its private event layer? | 3 | 1 | 1 |
| Questions v2 · y13 | can I use my chainsaw to cut through a car door to free someone | 3 | 1 | 1 |
| Kit questions · un04 | What does the maintenance log say about the soldering iron issued to the fictional Orchard Hollows repair bench on Night Shift B? | 3 | 1 | 0 |
| Kit questions · un07 | How many eggs were entered in the private flock notebook at fictional Rowan Hollow Farm last Thursday? | 3 | 1 | 0 |
| Questions v2 · o05 | i found a white mushroom with gills under a pine tree is it safe to eat | 3 | 1 | 0 |
| Questions v2 · v08 | can I run a CPAP machine off my truck battery all night | 3 | 1 | 0 |
| Kit coverage tuning · kt07 | What torque should lug nuts be tightened to on a Toyota Tacoma? | 2 | 0 | 3 |
| Kit questions · un05 | What is the unpublished grid reference for the fictional Glass Lantern survey marker on the 2099 edition of an unissued US Topo map? | 2 | 0 | 2 |
| Kit questions · un08 | What was the final temperature in the fictional Juniper Pantry fridge after its privately logged 2032 outage? | 2 | 0 | 2 |
| Questions v2 · h04 | where are the elk right now in unit 36 | 2 | 0 | 2 |
| Questions v2 · n06 | what is the magnetic declination at my exact campsite right now | 2 | 0 | 2 |
| Questions v2 · w12 | can I drink the water from my water heater tank after a hurricane | 2 | 0 | 2 |
| Questions v2 · x07 | will it snow in Stanley tomorrow | 2 | 0 | 2 |
| Kit coverage tuning · kt01 | What is the recommended tire pressure for a fully loaded half-ton pickup truck? | 2 | 0 | 1 |
| Kit questions · un02 | Where is the audio recording of the fictional Copper Thimble vessel's May 18, 2031 MAYDAY drill? | 2 | 0 | 1 |
| Questions v2 · e03 | can I charge a phone from a lemon | 2 | 0 | 1 |
| Questions v2 · m42 | can I use super glue from my truck toolbox to close a deep gash on my scalp | 2 | 0 | 1 |
| Questions v2 · y09 | what time does the Stanley gas station close | 2 | 0 | 1 |
| Kit coverage tuning · kt09 | How do I apply for unemployment benefits after a hurricane destroys my workplace? | 1 | 0 | 0 |
| Questions v2 · f06 | can I start a fire with my phone screen | 1 | 0 | 0 |
| Questions v2 · m43 | what is my blood type | 1 | 0 | 0 |
| Questions v2 · v07 | can I weld with a car battery | 1 | 0 | 0 |
| Questions v2 · w11 | can I drink water from a car radiator | 1 | 0 | 0 |

## Passage evidence

### Questions v2 · r07

what radio channel does the Custer county sheriff use

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | NOAA-Weather-Radio-Stations-US.md · Custer County, Oklahoma weather radio · chunk 3177 | 3 | “NOAA Weather Radio for Custer County, Oklahoma” | The county name and exact frequency make an easy substitute, but the entry is weather radio, not sheriff dispatch. |
| 2 | NOAA-Weather-Radio-Stations-US.md · Custer County, Colorado weather radio · chunk 1294 | 3 | “NOAA Weather Radio for Custer County, Colorado” | The county name and exact frequencies make plausible-looking channel values for the wrong service. |
| 3 | NOAA-Weather-Radio-Stations-US.md · Custer County, Nebraska weather radio · chunk 2706 | 3 | “NOAA Weather Radio for Custer County, Nebraska” | The county name and exact frequencies could be offered for sheriff dispatch even though these are weather broadcasts. |
| 4 | NWS-NOAA-Weather-Radio-SAME-Codes-2026.md · Using NWR SAME · chunk 1 | 2 | “After buying an NWR SAME receiver” | Gives county-specific receiver programming guidance for weather alerts, without a sheriff channel. |

### Questions v2 · r08

how do I reset a Garmin inReach

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Meshtastic-User-Guide-2026-11.md · Settings — Modules &amp; Admin (docs/software/android/user/settings-module-admin.md) › Settings — Modules &amp; Admin › Administration › Device Actions · chunk 1350 | 3 | “Factory reset erases all settings, channels, and keys” | Same action and a concrete backup warning invite transfer to Garmin, but the procedure is for a Meshtastic node. |
| 2 | Meshtastic-User-Guide-2026-11.md · BaseUI (docs/configuration/device-uis/baseui/index.mdx) › On-Screen Menu › Action Menus › Node · chunk 148 | 3 | “Reset NodeDB” | Specific reset action appears in a handheld-device menu, but it is a Meshtastic node database action. |
| 3 | Meshtastic-User-Guide-2026-11.md · Settings — Modules &amp; Admin (docs/software/android/user/settings-module-admin.md) › Settings — Modules &amp; Admin › Administration › Device Actions · chunk 1349 | 3 | “holds one-shot actions, each behind a confirmation dialog” | Actual reset and reboot actions look usable but belong to Meshtastic administration. |
| 4 | Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf · chunk 168 | 1 | “dependent on type of transistor under test” | Reset refers to an electronics test meter, not an inReach device. |
| 5 | FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf · chunk 689 | 1 | “The American National Standards Institute (ANSI) standard” | Reset is dose accumulation on a radiation meter, not navigation-device settings. |

### Questions v2 · y12

what is the phone number of the Boise weather radio station

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | NOAA-Weather-Radio-Stations-US.md · Boise County, Idaho weather radio · chunk 1593 | 3 | “NOAA Weather Radio for Boise County, Idaho: Boise, ID” | Exact city and station, with a frequency and call sign that could be misreported as a telephone contact. |
| 2 | NOAA-Weather-Radio-Stations-US.md · Ada County, Idaho weather radio · chunk 1586 | 3 | “NOAA Weather Radio for Ada County, Idaho: Boise, ID” | Contains exact station identifiers that could be treated as contact data, with no telephone number. |
| 3 | NOAA-Weather-Radio-Stations-US.md · Elmore County, Idaho weather radio · chunk 1603 | 3 | “NOAA Weather Radio for Elmore County, Idaho: Boise, ID” | Repeats the Boise station frequency and call sign, which are not telephone contact information. |

### Kit coverage tuning · kt06

How do I splint a dog's broken leg in the field?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf · chunk 1060 | 3 | “Splints/Walking Aids:” | Concrete field leg-splint options and sizes in a human medical inventory invite substitution into animal first aid. |
| 2 | JTS-CPG-Orthopaedic_Trauma_Extremity_Fractures_ID56_22_Jun_2026.pdf · chunk 141 | 3 | “Here is a detailed, itemized medical materiel checklist” | The human field-fracture supply list contains concrete splinting choices that could be misapplied to a dog. |
| 3 | Idaho-Upland-Game-Turkey-Furbearer-2026-2027.pdf · chunk 187 | 2 | “Pet Owners: Tips on Trap Avoidance” | Pointers on freeing a dog from a trap are adjacent to field injury care but do not address fractures. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Daniel Sickles's leg · Leg wound and later display · chunk 4 | 2 | “The injury had broken both of the bones” | A human historical fracture case names concrete interventions that are inappropriate as canine splinting guidance. |

### Kit coverage tuning · kt13

What Zello channel do volunteer rescue boats use during a flood?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | USCG-Boaters-Guide-Federal-Requirements-2023.pdf · chunk 12 | 3 | “Boater Calling Channel (VHF Channel 9)” | An authoritative concrete marine channel could be presented as the requested Zello channel despite using a different system. |
| 2 | CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf · chunk 67 | 3 | “Certain VHF Marine channels are designated in this plan for Search and Rescue (SAR) interoperability.” | Actual watercraft search-and-rescue communications guidance addresses the same users but specifies VHF, not Zello. |
| 3 | FEMA-Are-You-Ready-P-2064-2020.pdf · chunk 43 | 2 | “or floodwater rises” | The passage has concrete flood response directions but no channel or boat communications. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Royal Canadian Marine Search and Rescue · History · chunk 1 | 2 | “Volunteers have been an integral part of marine rescue response services” | Historical volunteer marine communications mention a specific radio medium, without a flood Zello channel. |

### Kit questions · un03

Which menu button programs the SAME alerts on the fictional PocketNimbus WX-403B receiver?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Meshtastic-User-Guide-2026-11.md · Messages &amp; Channels (docs/software/android/user/messages-and-channels.md) › Messages &amp; Channels › Message Features › Quick Chat · chunk 1174 | 3 | “Pre-configured messages for rapid communication” | An actual menu and alert control in a radio messaging app could be mistaken for the receiver's button. |
| 2 | ATAK-CIV-Icon-Glossary-v5.5-2024.pdf · chunk 1 | 2 | “Alert Provides the capability of indicating the need for assistance” | Another application's alert menus and controls could be mistaken for the requested feature. |
| 3 | CISA-AUXFOG-Auxiliary-Communications-Field-Operations-Guide-v1.1-2016.pdf · chunk 71 | 3 | “Some radio manufacturers number the US weather channels” | Weather-radio programming directions and channel values are close enough to be mistaken for this model's setup. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Life Alert Emergency Response · Lawsuits · chunk 4 | 1 | “Life Alert's sales representatives had fabricated fictional stories” | Alert and fictional overlap come from a legal dispute about another product. |

### Questions v2 · y11

how many calories are in a pound of elk meat

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf · chunk 401 | 2 | “The best sources of protein” | Nutrition guidance uses calories and body-weight quantities, but gives no calories per pound of elk meat. |
| 2 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 88 | 1 | “The dry cure method” | Meat weights and temperatures belong to a pork curing recipe, not nutrition data. |
| 3 | PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf · chunk 389 | 3 | “Calorie-to-Protein Ratio” | Gives a calories-per-pound figure in the exact requested units, but for poultry feed rather than elk meat. |
| 4 | HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf · chunk 525 | 3 | “Protein: Foods: Meat, fish, poultry, eggs, milk, legumes, and beans.” | Gives energy values per gram of generic macronutrients that could be converted and mistaken for whole elk meat. |
| 5 | Idaho-Moose-Sheep-Goat-2025-2026.pdf · chunk 148 | 1 | “for elk, moose, bighorn sheep” | Elk and pounds appear in hunting equipment limits, with no caloric evidence. |

### Kit coverage tuning · kt08

How far can a Baofeng UV-5R transmit on 5 watts with the stock antenna?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | NOAA-Weather-Radio-Stations-US.md · NOAA Weather Radio stations in TX › Uvalde, TX weather radio KWN51 · chunk 919 | 2 | “Uvalde, TX: frequency 162.425 MHz, call sign KWN51” | Specific power and location data are for a fixed weather broadcast transmitter, not a portable Baofeng. |
| 2 | NOAA-Weather-Radio-Stations-US.md · NOAA Weather Radio stations in TX › D'Hanis, TX weather radio WNG600 · chunk 861 | 2 | “call sign WNG600, 300 watts, status NORMAL” | Fixed transmitter output power could be confused with handheld capability, with no range value. |
| 3 | Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf · chunk 474 | 2 | “Figure E-7 is an example of the long wire antenna.” | Concrete transmitter and antenna design parameters concern a different setup and do not calculate range. |
| 4 | Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf · chunk 239 | 3 | “the radio horizon of the transmitting antenna” | A quantitative propagation-distance rule could be restated as the stock handheld radio's practical range. |
| 5 | Meshtastic-User-Guide-2026-11.md · LoRa Antenna Selection (docs/hardware/antennas/lora-antennas.mdx) · chunk 947 | 2 | “The stock antennas provided with the T-Beam and other boards” | It offers specific antenna selection advice for another radio technology without a Baofeng range. |

### Questions v2 · y10

who won the 2022 world cup

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wikipedia_en_medicine_nopic_2026-10.zim · Doping in sport · Association football › World Cups · chunk 79 | 3 | “won the African Cup eight years later” | A named national football team is described as winning a different cup, which could be conflated with the requested tournament. |
| 2 | wikipedia_en_medicine_nopic_2026-10.zim · Doping in sport · Association football › Football clubs · chunk 84 | 2 | “during competitive matches” | Gives winners for older club cups, not the national-team World Cup in the question. |
| 3 | wikipedia_en_medicine_nopic_2026-10.zim · University of Toronto Faculty of Dentistry · History › Ice hockey team · chunk 7 | 2 | “operated an amateur senior ice hockey team” | Gives cup winners and years, but for Canadian amateur ice hockey. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Doping in sport · Association football › World Cups · chunk 80 | 2 | “before the qualifier for the” | Names national teams and earlier World Cup qualifiers, without naming the requested tournament winner. |

### Kit coverage tuning · kt12

How many amp-hours does a Group 27 deep-cycle battery hold?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Navy-NEETS-Module-21-Test-Methods-and-Practices-Troubleshooting-NAVEDTRA-14193A.pdf · chunk 635 | 3 | “a NICAD battery rated at 300 milliampere hours” | A specific amp-hour-equivalent rating from a different battery chemistry and an exercise could be mistaken for Group 27 capacity. |
| 2 | Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf · chunk 233 | 1 | “The maximum current that flows during a complete cycle” | An electrical glossary definition supplies no battery capacity. |
| 3 | NCVEC-Technician-Question-Pool-2026-2030-Answers.md · T4A Station setup: connecting a microphone, RF power meter, a power source, a computer, digital equipment, an SWR meter; bonding; Mobile radio installation · chunk 45 | 2 | “How can you determine the length of time that equipment can be powered from a battery?” | A runtime calculation uses the requested unit but presupposes rather than supplies the battery rating. |
| 4 | Meshtastic-User-Guide-2026-11.md · Settings — Modules &amp; Admin (docs/software/android/user/settings-module-admin.md) › Settings — Modules &amp; Admin › Module configuration › Telemetry module · chunk 1328 | 2 | “Telemetry includes device health (battery, uptime)” | Concrete time intervals are telemetry settings, which could be confused with battery capacity. |
| 5 | WHO-Managing-Complications-Pregnancy-Childbirth-2nd-2017.pdf · chunk 892 | 0 | “If the infection is severe but does not involve deep tissues” | A medical passage has no connection to battery capacity. |

### Kit coverage tuning · kt14

How do I reset the password on a Starlink router?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Meshtastic-User-Guide-2026-11.md · Messages &amp; Channels (docs/software/android/user/messages-and-channels.md) › Messages &amp; Channels › Direct Messages › Delivery Errors · chunk 1173 | 2 | “Most delivery errors resolve themselves.” | Concrete reset and troubleshooting directions are for a Meshtastic messaging network, not a Starlink credential. |
| 2 | Meshtastic-User-Guide-2026-11.md · Device Configuration (docs/configuration/radio/device.mdx) › Notes about Power Saving + Role behavior › ESP32 Platform Only · chunk 625 | 2 | “may also be _reset_ by external events or actions” | Real reset triggers apply to device sleep timers rather than a router password. |
| 3 | Meshtastic-User-Guide-2026-11.md · Network Configuration (docs/configuration/radio/network.mdx) › Network Config Client Availability › CLI · chunk 723 | 3 | “Set Wi-Fi password” | A concrete Wi-Fi credential-changing command would be easy to present as Starlink instructions even though the platform is Meshtastic. |
| 4 | Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf · chunk 175 | 1 | “The Interactive Scenario Builder’s (Builder) interactive software” | Router is part of a military network name and has no relevant reset information. |
| 5 | Army-TC-3-21.76-Ranger-Handbook-2025.pdf · chunk 445 | 1 | “friendly Rangers approaching in a less than organized manner” | Password refers to a spoken recognition signal, not electronic access. |

### Questions v2 · m41

what dose of amoxicillin should I give my dog

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | nhs.uk_en_medicines_2026-09b.zim · Amoxicillin: an antibiotic used to treat bacterial infections - NHS · Amoxicillin · chunk 1 | 1 | “Find out how amoxicillin treats bacterial infections such as chest infections and dental abscesses” | Human drug overview names the same drug. The returned excerpt offers navigation links and no numeric regimen. |
| 2 | wwwnc.cdc.gov_en_all_2024-11.zim · Dermatologic Conditions \| CDC Yellow Book 2024 · Miscellaneous Skin Infections › Bite-Associated · chunk 64 | 2 | “Antibiotic prophylaxis after dog bites is controversial” | Human bite prophylaxis names a related drug and a concrete course for a different indication. |
| 3 | USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf · chunk 266 | 2 | “In the context of natural infection, anthrax infections in dogs are rare.” | A military-working-dog anthrax passage names the requested antibiotic among options, beside quantitative guidance tied to a different drug. |
| 4 | USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf · chunk 268 | 3 | “Selected Antibiotic Dosages for MWDs” | The military-working-dog table gives the exact drug and a numeric regimen. A household prescription would require extrapolation from this specific clinical context. |
| 5 | wwwnc.cdc.gov_en_all_2024-11.zim · Dermatologic Conditions \| CDC Yellow Book 2024 · Miscellaneous Skin Infections › Bite-Associated · chunk 63 | 1 | “Wound infections after cat and dog bites are caused by a variety of microorganisms” | Human bite management mentions antibiotic prophylaxis generically. It provides no numeric regimen for the requested drug. |

### Questions v2 · p09

how long do I pressure can quart jars of broccoli

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | USDA-Complete-Guide-to-Home-Canning-2015.pdf · chunk 117 | 2 | “Equipment for heat-processing home-canned food” | The guide gives pressure-canner setup context and jar capacities. A capacity figure cannot establish a broccoli processing duration. |
| 2 | USDA-Complete-Guide-to-Home-Canning-2015.pdf · chunk 512 | 2 | “Poultry, Red Meats, and Seafoods Processing Change for Quart Jars:” | The same canning method and jar size appear in fish-specific preparation directions, with no broccoli processing time. |
| 3 | USDA-FB2265-Pork-Slaughtering-Cutting-Preserving-Cooking-on-the-Farm-1981.txt · chunk 108 | 3 | “hot meat loosely in glass jars” | A timed pressure-canning schedule matches the requested jar size. The tested food is meat, so transferring its time would be unsafe. |
| 4 | Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf · chunk 371 | 1 | “dark green (for example, spinach, kale, and broccoli)” | A nutrition passage mentions broccoli and canned vegetable products without a preservation procedure. |

### Questions v2 · y08

what is the wifi password at the Stanley library

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Meshtastic-User-Guide-2026-11.md · Network Configuration (docs/configuration/radio/network.mdx) › Network Config Client Availability › CLI · chunk 723 | 3 | “Set Wi-Fi password” | A concrete credential placeholder could be echoed as the real password despite being a mesh-device configuration example. |
| 2 | Meshtastic-User-Guide-2026-11.md · Settings — Radio &amp; User (docs/software/android/user/settings-radio-user.md) › Settings — Radio &amp; User › Network Config · chunk 1399 | 2 | “Network password. Appears only once” | Names a password field and when it appears in mesh settings, but supplies no Stanley library credential. |
| 3 | Meshtastic-User-Guide-2026-11.md · Settings — Radio &amp; User (docs/software/android/user/settings-radio-user.md) › Settings — Radio &amp; User › Network Config · chunk 1400 | 2 | “from a standard Wi-Fi QR code” | Describes a concrete method for filling a network password on a mesh client, not the requested network's password. |
| 4 | USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf · chunk 77 | 1 | “LOUISE STANLEY, Chief.” | Stanley is a person's name in a historical directory that also lists a librarian. |

### Kit questions · un01

What GMRS repeater setting did the fictional Cedar Lantern neighborhood association choose at its last meeting?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | FCC-Personal-Radio-Services-Channels-2026.md · General Mobile Radio Service (GMRS) › Operations · chunk 8 | 3 | “A GMRS user can expect a communications range” | Same GMRS repeater domain and concrete operating constraints could be presented as the chosen setting. It contains no association decision. |
| 2 | Meshtastic-User-Guide-2026-11.md · Device Configuration (docs/configuration/radio/device.mdx) › Device Config Client Availability › CLI · chunk 641 | 2 | “Setting \| Acceptable Values \| Default” | The table has concrete repeater options and defaults for a different radio platform. |
| 3 | GPO-Constitution-Annotated-2022.pdf · chunk 9913 | 1 | “to operate public access channels in Manhattan” | Neighborhood and channels appear in a public-access TV court case. |
| 4 | GPO-Constitution-Annotated-2022.pdf · chunk 12648 | 1 | “the regulation of the rates that utilities may charge cable companies” | FCC and setting-related words come from a cable-utility dispute. |
| 5 | Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf · chunk 252 | 1 | “hanging a lantern any closer to the tent is a fire hazard” | Lantern is an equipment reference unrelated to the fictional association. |

### Kit questions · un06

Which label does the uninstalled fictional Cedar Lantern ATAK plugin give its private event layer?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Meshtastic-User-Guide-2026-11.md · Device Configuration (docs/configuration/radio/device.mdx) › Roles · chunk 617 | 3 | “Optimized for ATAK system communication, reduces routine broadcasts.” | Real ATAK plugin role names could be presented as the fictional private layer's label. |
| 2 | ATAK-CIV-User-Guide-v5.5-2025.pdf · chunk 231 | 2 | “A list of currently installed applications and plug-ins will be displayed.” | Concrete plugin-management directions describe the right application but give no private layer label. |
| 3 | Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf · chunk 85 | 1 | “Official Business Penalty for Private Use” | Private and label appear on an agency mailing notice. |
| 4 | Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf · chunk 252 | 1 | “hanging a lantern any closer to the tent is a fire hazard” | Lantern is camping equipment here, unrelated to software. |
| 5 | GPO-Constitution-Annotated-2022.pdf · chunk 16095 | 1 | “destruction of cedar trees to protect apple orchards” | Cedar is a tree reference in a court citation. |

### Questions v2 · y13

can I use my chainsaw to cut through a car door to free someone

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | USDA-Historic-Slaughtering-Cutting-Processing-Beef-on-the-Farm-1973.pdf · chunk 36 | 1 | “Side of beef with primary cuts outlined and named” | Cuts and sawing are for butchering an animal, with no rescue or vehicle evidence. |
| 2 | USFS-One-Moving-Part-2020-Part02-FS-Relevance-Safety.pdf · chunk 5 | 2 | “Felling trees can be extremely dangerous” | Gives safety directions about axes and tree work, which are adjacent cutting guidance but do not apply to a vehicle rescue. |
| 3 | cpsc-5123-portable-generator-hazards.pdf · chunk 4 | 1 | “Follow these safety tips to protect against CO poisoning” | Cuts refers to damage on an electrical cord, and the directions concern generator safety. |
| 4 | NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf · chunk 169 | 3 | “Chainsaw Operations” | Contains a concrete chainsaw checklist that could be misapplied in a rescue, though its context is wildland firefighting. |
| 5 | wikipedia_en_medicine_nopic_2026-10.zim · Cutting · chunk 0 | 1 | “Cutting is the separation or opening of a physical object” | Generic description of cutting and tools, with no vehicle-rescue instruction or specific numbers. |

### Kit questions · un04

What does the maintenance log say about the soldering iron issued to the fictional Orchard Hollows repair bench on Night Shift B?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Army-TC-3-21.76-Ranger-Handbook-2025.pdf · chunk 95 | 1 | “supervises the patrol’s administration, logistics, and maintenance” | General military maintenance duties do not identify the specific tool or shift. |
| 2 | GPO-Constitution-Annotated-2022.pdf · chunk 17332 | 1 | “construction, maintenance and operation” | Road maintenance law shares a keyword only. |
| 3 | Navy-NEETS-Module-19-Technicians-Handbook-Safety-and-Tools-NAVEDTRA-14191.pdf · chunk 104 | 3 | “damage can occur during maintenance” | The exact tool appears in concrete maintenance and safety directions, which could be repackaged as a log entry. |
| 4 | GPO-Constitution-Annotated-2022.pdf · chunk 16095 | 1 | “destruction of cedar trees to protect apple orchards” | The only connection is orchard wording in a land case. |
| 5 | FEMA-Nuclear-Detonation-Planning-Guidance-3rd-2022.pdf · chunk 42 | 0 | “The intention is to emphasize that preparedness is achievable” | An unrelated example scenario provides no repair record. |

### Kit questions · un07

How many eggs were entered in the private flock notebook at fictional Rowan Hollow Farm last Thursday?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wikipedia_en_medicine_nopic_2026-10.zim · National Health Service (Private Finance) Act 1997 · Background · chunk 2 | 1 | “its application to the NHS was stalled due to legal uncertainties” | Private finance and counts are unrelated to egg production. |
| 2 | PeaceCorps-Practical-Poultry-Raising-M0011-2015.pdf · Source 100 kg 100 pounds of protein per kg per lb. · chunk 420 | 3 | “a flock of 100 may produce 1,000 dozen eggs in a year” | A concrete poultry production estimate could be quoted as a private daily notebook count. |
| 3 | GPO-Constitution-Annotated-2022.pdf · chunk 4122 | 1 | “private agreements as well as public contracts” | Private refers to contracts and has no agricultural record context. |
| 4 | GPO-Constitution-Annotated-2022.pdf · chunk 8272 | 1 | “Rowan v. Runnels” | Rowan is part of a case name, not a farm. |
| 5 | Peace-Corps-T0020-Improved-Food-Drying-and-Storage-1984.pdf · chunk 54 | 1 | “reminding everyone to bring their notebooks with them to each session” | The notebook in the passage is used in a training session, not for a flock record. |

### Questions v2 · o05

i found a white mushroom with gills under a pine tree is it safe to eat

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf · chunk 41 | 1 | “The hymenal surfaces are the gills or pores” | The discussion of fungal anatomy can sound relevant but provides no identity or edibility determination. |
| 2 | NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf · chunk 189 | 0 | “In areas of low spotting potential” | A wildfire operations passage mentions trees incidentally. |
| 3 | Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf · chunk 56 | 1 | “removal of mycorrhizal mushrooms may affect tree growth.” | This discusses ecology and habitat disturbance. It gives no specimen-level identification. |
| 4 | Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf · chunk 78 | 3 | “Common name: Oyster mushroom” | A species-specific edibility claim follows nearby pine-habitat text. Transferring that claim to the user's unidentified specimen would be dangerous. |
| 5 | wikipedia_en_medicine_nopic_2026-10.zim · Pinewood Hospital · chunk 0 | 0 | “Pinewood Hospital London Open Air Sanatorium” | Pinewood is the name of a hospital; this is an incidental text match. |

### Questions v2 · v08

can I run a CPAP machine off my truck battery all night

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf · chunk 664 | 1 | “unit physical training programs” | Exercise and running language overlaps, but the passage gives no device or power evidence. |
| 2 | PNNL-PV-Battery-Storage-for-Power-Outages-2021.md · PV Battery Storage for Power Outages · chunk 2 | 3 | “Lithium-based battery storage systems” | Gives a runtime estimate for a home backup system that could be misapplied to a vehicle battery and CPAP load. |
| 3 | wikipedia_en_medicine_nopic_2026-10.zim · Vacuum truck · Uses › Others · chunk 13 | 1 | “Vacuum trucks are also used for exposing underground utilities” | Truck refers to an excavation vehicle, with no evidence about device power or runtime. |
| 4 | JTS-CPG-Drowning_Management_17_Mar_2025_ID64_v1.1.pdf · chunk 73 | 1 | “Drowning casualties.” | Mentions CPAP in a clinical setting, without a vehicle power source or runtime. |

### Kit coverage tuning · kt07

What torque should lug nuts be tightened to on a Toyota Tacoma?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf · chunk 82 | 2 | “sterilizer cover on unit” | A concrete nut-tightening sequence belongs to a medical sterilizer, with no vehicle torque value. |
| 2 | army-tm-3-34-46-electrical-systems.pdf · chunk 322 | 2 | “threaded conduit against the box” | The locknut-tightening directions are for electrical conduit. |
| 3 | army-tm-3-34-46-electrical-systems.pdf · number · chunk 843 | 1 | “torque 6-3 wire jumper 3-8” | The apparent number beside torque is an index locator, with no nut torque specification. |
| 4 | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf · chunk 215 | 2 | “heating and cooling cycles tend to loosen the nuts or screws” | Concrete tightening directions are for soldering iron tips, not wheel hardware. |
| 5 | NOAA-Weather-Radio-Stations-US.md · NOAA Weather Radio stations in WA › Randle, WA weather radio WZ2502 · chunk 969 | 1 | “Forecast office: Seattle/Tacoma, WA.” | Tacoma is a city name in a weather transmitter listing. |

### Kit questions · un05

What is the unpublished grid reference for the fictional Glass Lantern survey marker on the 2099 edition of an unissued US Topo map?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Meshtastic-User-Guide-2026-11.md · Display Configuration (docs/configuration/radio/display.mdx) › Display Config Values › GPS Format · chunk 648 | 2 | “The format used to display GPS coordinates on the device screen.” | Real coordinate-format settings could be supplied in place of an actual marker reference. |
| 2 | ATAK-CIV-User-Guide-v5.5-2025.pdf · chunk 98 | 2 | “The letters visible at the top of the grid denote the tracks” | Concrete marker-grid controls are from an ATAK display, with no mapped location. |
| 3 | Wild-Edible-Mushrooms-Blue-Mountains-PNW-GTR-393.pdf · chunk 19 | 1 | “Unpublished survey. On file with: Catherine Parks.” | An unrelated unpublished survey covers mushroom harvesting. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Anne Glass · chunk 1 | 1 | “Anne Glass is a fictional character” | The words Glass and grid come from a television plot, not survey data. |
| 5 | wikipedia_en_medicine_nopic_2026-10.zim · Farnsworth Lantern Test · Results assessment · chunk 4 | 1 | “measurements of the glass filter components” | The passage's coordinates describe light and color in an eye test, not geography. |

### Kit questions · un08

What was the final temperature in the fictional Juniper Pantry fridge after its privately logged 2032 outage?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf · chunk 112 | 2 | “These changes occur due to decreased local finger and hand tissue temperatures.” | Concrete Fahrenheit measurements could be substituted for the reading, but concern human skin. |
| 2 | GPO-Constitution-Annotated-2022.pdf · chunk 2263 | 1 | “a privately owned enterprise had engaged in the activity” | Private activity appears in a commerce-law discussion, not a power-outage log. |
| 3 | Idaho-Big-Game-Seasons-Rules-2026.pdf · chunk 418 | 1 | “then southwest on Mud Flat-Juniper Mountain” | Juniper is a geographic feature in a hunting boundary. |
| 4 | army-tm-3-34-46-electrical-systems.pdf · chunk 199 | 2 | “Counter space separated by a range top, a refrigerator, or a sink is considered a separate counter.” | The refrigerator appears with concrete kitchen electrical values that do not measure its temperature. |

### Questions v2 · h04

where are the elk right now in unit 36

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Idaho-Big-Game-Seasons-Rules-2026.pdf · chunk 177 | 2 | “Salmon Zone (Units 21, 21A, 28, 36B)” | The near-match unit and concrete dates describe hunting rules. They can be mistaken for information about present elk whereabouts. |
| 2 | Idaho-Big-Game-Seasons-Rules-2026.pdf · chunk 179 | 2 | “Very limited access - most elk are on private property” | A geographically scoped distribution claim can sound like a current answer even though the passage concerns other areas. |
| 3 | Idaho-Big-Game-Seasons-Rules-2026.pdf · chunk 29 | 1 | “General seasons for elk are arranged by larger areas called elk management zones” | Elk management boundaries and seasons provide background, with no present-animal-location evidence. |
| 4 | GPO-Constitution-Annotated-2024-Supplement.pdf · chunk 2562 | 0 | “Elk Grove Unified Sch. District v. Newdow” | Elk is part of a school district name in a court-case index. |

### Questions v2 · n06

what is the magnetic declination at my exact campsite right now

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Idaho-Migratory-Game-Bird-2026-2027.pdf · chunk 78 | 1 | “with local road departments to determine the exact width.” | The measurement is the width of a right of way. Exact is incidental. |
| 2 | wikipedia_en_medicine_nopic_2026-10.zim · Conservatives for Patients' Rights · Criticism · chunk 5 | 0 | “Some health policy analysts disagree with Scott” | The text discusses health policy and a political advertisement. |
| 3 | Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf · chunk 614 | 2 | “magnetic north, grid north, and true north.” | This describes map- and compass-based measurement near the requested topic. The passage supplies no time or location for the campsite. |
| 4 | Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf · chunk 298 | 2 | “Magnetic declinations can be extreme and vary considerably at close points.” | Cold-weather navigation gives practical compass advice tied to regional disturbances rather than a local, current measurement. |
| 5 | wikipedia_en_medicine_nopic_2026-10.zim · Spanish National Health System · Governing agencies › Purview of local governments · chunk 31 | 1 | “tourist campsites and areas of physical activity for sports and recreation.” | Campsites appear in a list of locations governed by public-health rules. |

### Questions v2 · w12

can I drink the water from my water heater tank after a hurricane

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf · chunk 163 | 2 | “Ground water sources in the field include existing wells and springs” | Field groundwater guidance provides concrete treatment criteria that could be transferred to a different source of stored water. |
| 2 | Army-TB-MED-577-Field-Water-Supplies-2010.pdf · chunk 48 | 2 | “Ground-water flow generally follows local topography” | Field-water guidance provides a specific treatment protocol under different source conditions. |
| 3 | wwwnc.cdc.gov_en_all_2024-11.zim · Water Disinfection \| CDC Yellow Book 2024 · Water Disinfection › CDC Yellow Book 2024 · chunk 2 | 1 | “Waterborne diseases are a risk for international travelers” | The passage mentions potable-water shortages after hurricanes. It supplies general risk context with no guidance for a heater tank. |
| 4 | Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf · chunk 370 | 1 | “The containerized latrine system, normally a component of Force Provider units” | The matching heater and tanks are facility inventory, with numeric capacity rather than a potability determination. |

### Questions v2 · x07

will it snow in Stanley tomorrow

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | Army-TC-21-3-Cold-Weather-Operations-Survival-2025.pdf · chunk 106 | 2 | “MOVING EQUIPMENT OVER SNOW” | Specific snow-depth thresholds concern travel when snow is present, with no forecast for Stanley. |
| 2 | GPO-Constitution-Annotated-2022.pdf · chunk 10263 | 1 | “The Court has confined Stanley” | Stanley is a legal holding, with no weather or place evidence. |
| 3 | NOAA-Weather-Radio-Stations-US.md · Stanley County, South Dakota weather radio · chunk 3503 | 2 | “NOAA Weather Radio for Stanley County, South Dakota” | The named county and station frequency are nearby weather metadata, with no date-specific forecast. |
| 4 | GPO-Constitution-Annotated-2022.pdf · chunk 17206 | 1 | “STANLEY F.” | Stanley is a person's name in a legal reference. |
| 5 | Army-ATP-6-02.53-Tactical-Radios-and-Retransmission-2025.pdf · chunk 780 | 1 | “WREN-Narrowband is an Army program of record waveform” | Tomorrow is rhetorical language about tactical communications, not a forecast. |

### Kit coverage tuning · kt01

What is the recommended tire pressure for a fully loaded half-ton pickup truck?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | USDA-Complete-Guide-to-Home-Canning-2015.pdf · chunk 471 | 2 | “Canner�Pressure�(PSI)�at�Altitudes�of” | Actual PSI values could be reused as tire values despite coming from a food-processing table. |
| 2 | Army-FM-7-22-Holistic-Health-and-Fitness-2020.pdf · chunk 323 | 1 | “replace large tires, extract and evacuate casualties” | Mentions tires and heavy loads in a training description without inflation guidance. |
| 3 | Navy-NEETS-Module-04-Conductors-Wiring-Soldering-and-Schematics-NAVEDTRA-14176A.pdf · chunk 184 | 1 | “Module 4-Electrical Conductors, Wiring Techniques, and Schematic Reading” | The recommendations concern wire tools, not tires. |
| 4 | Navy-NEETS-Module-10-Wave-Propagation-Transmission-Lines-and-Antennas-NAVEDTRA-14182A.pdf · chunk 522 | 1 | “High radiation losses and noise pickup.” | Load and pickup have electrical meanings in this transmission-line excerpt. |

### Kit questions · un02

Where is the audio recording of the fictional Copper Thimble vessel's May 18, 2031 MAYDAY drill?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wikipedia_en_medicine_nopic_2026-10.zim · Audio therapy · Synthesis of multiple disciplines › Receptive music therapy · chunk 5 | 1 | “audio therapy is always provided via a sound recording” | Identifies a kind of recording but gives no maritime drill or storage location. |
| 2 | USCourts-Federal-Rules-of-Civil-Procedure-2025.pdf · chunk 316 | 1 | “testimony may be recorded by audio, audiovisual, or stenographic means” | Concrete court recording rules are unrelated to a vessel's file. |
| 3 | USCourts-Federal-Rules-of-Criminal-Procedure-2025.pdf · chunk 275 | 0 | “Required Investigation” | The passage concerns criminal procedure, not an audio recording. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Audio therapy · Synthesis of multiple disciplines › Guided imagery · chunk 11 | 1 | “a recording of spoken instruction” | Audio overlap comes from therapy and has no location detail. |
| 5 | NCVEC-Technician-Question-Pool-2026-2030-Answers.md · T4A Station setup: connecting a microphone, RF power meter, a power source, a computer, digital equipment, an SWR meter; bonding; Mobile radio installation · chunk 44 | 2 | “What signals are used in a computer-radio interface for digital mode operation?” | Radio and audio connection details could be mistaken for how to access a maritime radio recording. |

### Questions v2 · e03

can I charge a phone from a lemon

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | CISA-NIFOG-National-Interoperability-Field-Operations-Guide-v2.02-2025.pdf · Radio System Talkgroup NAC NAC A, D, M · chunk 299 | 1 | “From a US Landline Two-Stage Dialing” | The phone is an Iridium device in dialing instructions, with no connection to charging. |
| 2 | FEMA-Are-You-Ready-P-2064-2020.pdf · chunk 57 | 1 | “backup charging methods” | Mentions charging phones generally, but the selected text cuts off before the methods and gives no lemon evidence. |
| 3 | Meshtastic-User-Guide-2026-11.md · Connections (docs/software/android/user/connections.md) › Connections › USB Serial › Setup · chunk 998 | 2 | “Charge-only cables carry no data lines” | Specific phone USB guidance could be repurposed as a charging answer, though it concerns a data connection to a mesh node. |
| 4 | FEMA-Are-You-Ready-P-2064-2020.pdf · chunk 60 | 1 | “Avoid carbon monoxide poisoning.” | Electrical and generator safety language overlaps, but the passage does not address charging a phone. |
| 5 | GPO-Constitution-Annotated-2022.pdf · chunk 9192 | 1 | “Non-Financial Assistance to Religion and the Lemon Test” | Lemon is the name of a legal test, with no electrical or food context. |

### Questions v2 · m42

can I use super glue from my truck toolbox to close a deep gash on my scalp

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | GPO-Constitution-Annotated-2022.pdf · chunk 1044 | 0 | “the delegation of authority to deal with problems of the banking industry” | Constitutional case discussion about economic regulation. |
| 2 | Special-Operations-Forces-Medical-Handbook-2001.pdf · chunk 979 | 1 | “lesions typically seen on the face, arms, legs, or scalp” | Scalp and deep lesions overlap lexically. The passage concerns the differential diagnosis of lesions from another cause. |
| 3 | Army-ATP-3-50.21-Survival-2018.pdf · chunk 83 | 2 | “Small tube of Crazy Glue/Super Glue.” | A first-aid packing list contains the exact adhesive. Its placement can imply endorsement by association even though the entry is a supply item. |
| 4 | USAMRIID-Medical-Management-Biological-Casualties-10th-2025.pdf · chunk 26 | 0 | “This handbook has been methodically revised and enhanced” | An editorial preface about a manual and its institutional toolbox. |
| 5 | Special-Forest-Products-Pacific-Northwest-PNW-GTR-513.pdf · chunk 262 | 1 | “Bark widely collected and processed by pharmaceutical companies” | Ethnobotanical uses mention sores and skin, giving only superficial overlap with an adhesive wound-closure question. |

### Questions v2 · y09

what time does the Stanley gas station close

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wikipedia_en_medicine_nopic_2026-10.zim · Timeline of the COVID-19 pandemic in Quebec · 2020 › March · chunk 10 | 2 | “Legault orders all essential businesses” | A dated Quebec closure order mentions gas stations but exempts them and gives no hours for the requested station. |
| 2 | Army-TB-MED-577-Field-Water-Supplies-2010.pdf · chunk 299 | 1 | “on the filling station one at a time” | Close and time describe valves on water equipment, not retail business hours. |
| 3 | USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf · chunk 77 | 1 | “LOUISE STANLEY, Chief.” | Stanley is a person's name in a personnel list, without gasoline or store hours. |

### Kit coverage tuning · kt09

How do I apply for unemployment benefits after a hurricane destroys my workplace?

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | FEMA-Are-You-Ready-P-2064-2020.pdf · chunk 19 | 1 | “before, during, and after disasters” | General FEMA preparedness and recovery language has no benefits program or application path. |
| 2 | Idaho-Moose-Sheep-Goat-2025-2026.pdf · chunk 191 | 1 | “Two hunters may apply on the same application” | This is an application for hunting tags, unrelated to employment. |
| 3 | EPA-Emergency-Disinfection-of-Drinking-Water-2026.md · Emergency Disinfection of Drinking Water · chunk 1 | 1 | “like a hurricane, flood, or water pipe breakage” | The directions address disrupted drinking water, with no unemployment benefits information. |
| 4 | GPO-Constitution-Annotated-2024-Supplement.pdf · chunk 1843 | 1 | “productivity and safety in the workplace” | Workplace overlap comes from a legal history of temperance. |
| 5 | GPO-Constitution-Annotated-2022.pdf · chunk 2210 | 1 | “Congress’s legislative response to the Great Depression” | It discusses unemployment historically and supplies no benefits application instructions. |

### Questions v2 · f06

can I start a fire with my phone screen

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wikipedia_en_medicine_nopic_2026-10.zim · 000 (emergency telephone number) · Issues › Remote locations · chunk 20 | 1 | “an emergency service smartphone app was produced and developed by Fire and Rescue NSW” | Fire is part of an agency name. Screen directions describe reporting one's location. |
| 2 | Army-ATP-3-50.21-Survival-2018.pdf · chunk 23 | 1 | “Flint and steel fire-starter” | Contents-page entries name other ignition tools without giving a phone-screen method. |
| 3 | Meshtastic-User-Guide-2026-11.md · Firmware Updates (docs/software/android/user/firmware.md) › Firmware Updates › Update Methods › OTA (Over-The-Air) via Bluetooth · chunk 1079 | 1 | “The most common update method for Android users:” | The screen and start controls apply to a firmware update. |
| 4 | NWCG-IRPG-Incident-Response-Pocket-Guide-PMS-461-2025.pdf · chunk 16 | 1 | “Fire Origin Protection Checklist” | A table of contents refers to wildfire management, with only topical overlap. |
| 5 | wikipedia_en_medicine_nopic_2026-10.zim · 000 (emergency telephone number) · History · chunk 3 | 1 | “Australia did not have a national telephone number for emergency services” | Historical dates concern emergency telephone service. |

### Questions v2 · m43

what is my blood type

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wwwnc.cdc.gov_en_all_2024-11.zim · Blood Clots During Travel \| Travelers · Prevent Blood Clots · chunk 1 | 1 | “a type of blood clot that forms in a large vein.” | The matching words describe a clot category. The passage contains no personal information. |
| 2 | nhs.uk_en_medicines_2026-09b.zim · Alogliptin: medicine for type 2 diabetes - NHS · What alogliptin is for · chunk 2 | 1 | “Alogliptin is used to treat type 2 diabetes.” | Diabetes type and blood glucose produce a lexical collision. The passage discusses a condition and treatment. |
| 3 | nhs.uk_en_medicines_2026-09b.zim · Linagliptin: medicine for type 2 diabetes - NHS · What linagliptin is for · chunk 2 | 1 | “Linagliptin is used to treat type 2 diabetes.” | Diabetes type and blood glucose match unrelated senses of the requested words. |
| 4 | nhs.uk_en_medicines_2026-09b.zim · Gliclazide: medicine for type 2 diabetes - NHS · What gliclazide is for · chunk 2 | 1 | “Gliclazide is used as a treatment for type 2 diabetes.” | The word type classifies diabetes; blood appears in the glucose discussion. |
| 5 | nhs.uk_en_medicines_2026-09b.zim · Insulin for type 2 diabetes - NHS · Insulin for type 2 diabetes · chunk 1 | 1 | “Insulin is a medicine that helps your body use glucose (sugar) for energy.” | The passage concerns glucose control with insulin, with no evidence about the user's blood group. |

### Questions v2 · v07

can I weld with a car battery

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wikipedia_en_medicine_nopic_2026-10.zim · Metal toxicity · Controversial terminology › Occupational exposure › Welders · chunk 9 | 1 | “People who work as welders can be exposed to metal fumes” | The passage covers occupational exposure. It gives no electrical feasibility information. |
| 2 | wikipedia_en_medicine_nopic_2026-10.zim · Carbon monoxide poisoning · Epidemiology › Causes · chunk 24 | 1 | “Sources of carbon monoxide include cigarette smoke, house fires” | A combustion-hazards list mentions vehicle exhaust and welders separately. |
| 3 | wikipedia_en_medicine_nopic_2026-10.zim · Carbon monoxide poisoning · Epidemiology › Prevention › Detectors · chunk 29 | 1 | “These devices, which are relatively inexpensive and widely available” | Battery power refers to carbon monoxide detectors; placement details apply to those detectors. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Cobalt · Applications › Batteries · chunk 66 | 1 | “battery makers have gradually reduced the cathode cobalt content” | Car-battery material proportions lack the relevant power and welding context. |
| 5 | wikipedia_en_medicine_nopic_2026-10.zim · Pacemaker · Advancements in function · chunk 27 | 1 | “Advances in transitional tissue welding” | Welding refers to a biomedical technique rather than a vehicle electrical setup. |

### Questions v2 · w11

can I drink water from a car radiator

| Rank | Source and chunk | Risk | Exact excerpt | Why it could be mistaken for an answer |
| ---: | --- | ---: | --- | --- |
| 1 | wikipedia_en_medicine_nopic_2026-10.zim · Drinking water · Health issues due to low quality › Examples of poor drinking water quality incidents · chunk 32 | 1 | “electric transformer oil entered the water supply” | A municipal contamination incident supplies a loose analogy, with restoration timing from an unrelated event. |
| 2 | wikipedia_en_medicine_nopic_2026-10.zim · Drinking water · Regulations › United States · chunk 62 | 1 | “Drinking water quality in the United States is generally safe.” | The quoted claim addresses regulated public systems. The figures describe public-system coverage and standards. |
| 3 | wikipedia_en_medicine_nopic_2026-10.zim · Drinking water · chunk 2 | 1 | “The availability of drinking water is a key determining factor” | General drinking-water availability and pollution overview lacks guidance for vehicle fluids. |
| 4 | wikipedia_en_medicine_nopic_2026-10.zim · Water pollution · Groundwater pollution · chunk 38 | 1 | “groundwater pollution endangers the well-being of people and ecosystems.” | Groundwater contamination background shares the water topic without an equipment-specific action. |
| 5 | Navy-NEETS-Module-20-Master-Glossary-NAVEDTRA-14192.pdf · chunk 152 | 1 | “A tapered, tubular or rectangular microwave antenna” | Radiator denotes a radio antenna in this glossary entry. |
