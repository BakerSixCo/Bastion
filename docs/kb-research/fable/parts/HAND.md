<<<READ>>>
## How to read this map

- **Horizons** (which of the owner's scenarios a topic serves): trip, disaster, collapse, rebuild, generations.
- **Priority**: **life-critical** (wrong or missing costs lives soon), **essential** (needed to survive or rebuild), **enrichment** (valuable, not urgent).
- **Role** of a source: *encyclopedia* (the broad government reference for the whole topic) or *authoritative guide* (the dedicated source where exact steps, numbers or doses matter).
- **Verified** means the edition was seen on the issuer's own domain on the date given. `verified: false` means it could not be checked (host blocked, login-only, not found); those entries are kept because the source matters, and their edition must not be trusted until someone checks it.
- This is a map of sources. It contains no medical or safety advice.

<<<SPECIALIST>>>
These are the references a specialist reaches for in one niche, the way a hazmat responder reaches for the Emergency Response Guidebook: pocket guides, field operations guides, job aids, identification keys, design handbooks and data tables. Each row says whether it can be used on the phone alone. All are also in `sources.json` under `<Domain> / Specialist references / <niche>`. Many more specialist items sit under their ordinary topics in section 4 (for example the JTS clinical practice guidelines, NIFOG, the NWCG Incident Response Pocket Guide, TB MED 577, the AFPMB technical guides, the NIST handbooks).

The ERG itself: **ERG2024** is the current edition (PHMSA; English PDF 11.04 MB; Spanish and French PDFs; official Android app). It was confirmed from a phmsa.dot.gov search result, because PHMSA's site refuses automated page fetches. The next edition is expected in 2028.

<<<PHONE>>>
BASTION is phone-only, so each source was classed by how it reaches the phone:

1. **A PDF** (most sources): download on a PC, copy to the phone. BASTION already reads PDFs.
2. **An existing Kiwix ZIM**: Ready.gov (2026-10, about 2 GB), MedlinePlus (2025-01, 1.9 GB, but see the licence finding), USDA Complete Guide to Home Canning (2025-04, 19.8 MB), Army Publishing Directorate (2024-12, 8.2 GB, already behind on 2025 and 2026 editions), CDC Travelers' Health (2024-11, holds the superseded 2024 Yellow Book), NHS Medicines A to Z (2026-09), CIA World Factbook final snapshot.
3. **A web site with no PDF or ZIM**: must be captured into a ZIM on a PC (Kiwix's zimit does this). This is real work per site and several government hosts refuse automated access (cdc.gov, fsis.usda.gov, fema.gov, phmsa.dot.gov, uscg.mil, usace.army.mil, faa.gov, fcc.gov, osha.gov, gao.gov, nrcs.usda.gov and others returned HTTP 403 to scripts), so a person with a browser has to fetch them.
4. **A database or tool with no offline form**: a gap. Listed below.

Tools that do work offline on a phone, as stated by their issuers: the ERG app and PDF; CAMEO Chemicals (official Android app, runs offline); Mobile REMM (v6.0, 2025) and the REMM offline package; CHEMM (installable offline copy); the NIOSH Pocket Guide (6.2 MB PDF); the USNO Air Almanac (one PDF per year). These were not installed or tested here.

<<<GAPS>>>
Each gap names the best free non-government option found. **None of these is for inclusion without the owner's OK**: they are outside the owner's government-only rule. The largest gaps, in order of consequence:

1. **A general encyclopedia, a dictionary and school textbooks** (the generational tier). No government publishes these. The realistic carriers are Kiwix ZIMs: Wikipedia, Wiktionary, Wikibooks, LibreTexts, Khan Academy, Project Gutenberg by Library of Congress class. Government material covers teaching method (What Works Clearinghouse guides, Put Reading First), reference data (NIST) and the DOE Fundamentals Handbooks (mathematics, physics, chemistry, electrical, mechanical, materials: 1992 to 1993, still hosted, status "Archive"), but not a curriculum.
2. **A village-level medical handbook, a dental handbook and a midwifery handbook for lay people.** The government sources are either clinical (WHO, JTS, VA/DoD) or consumer pages. Hesperian's books (Where There Is No Doctor, Where There Is No Dentist, A Book for Midwives) fill this, under Hesperian's own terms.
3. **CPR.** There is no free, current, government-written CPR guideline; the American Heart Association's is copyrighted.
4. **Crafts with no government how-to**: spinning and weaving, pottery and glass, papermaking and bookbinding, smelting and small foundry work, joinery, bicycle repair, small-engine and car repair for lay people (TM 9-8000 is login-only).
5. **Veterinary care**: no government field manual for a lay stock-keeper beyond FAO's 1994 primary animal health care manual (all rights reserved).
6. **Edible wild plants**: no current federal field guide to edible plants; Army ATP 3-50.21 has the survival appendix and the Forest Service has regional guides.
7. **Navy training courses (NEETS, rate manuals, mathematics)**: no official public host was found, so they cannot be verified as current. Army TC 9-60, 9-62, 9-64 and 9-72 are active official substitutes for the electronics basics.

All gaps recorded during verification follow.

<<<FINDINGS>>>
The findings that change what the kit should hold. Each comes from an issuer page seen on 2026-12-02 or 2026-12-03 unless marked otherwise; the appendix has every note.

**Newer editions than commonly cited**

1. Army first aid: TC 4-02.1 is inactive. **ATP 4-02.11, Casualty Response, Tactical Combat Casualty Care, and First Aid (23 March 2026)** replaces it. ATP 4-25.13 is now ATP 4-02.13 (2021). TB MED 508 (cold injury) is 9 February 2026.
2. Joint Trauma System: **TCCC Guidelines dated 1 May 2026**; several 2026 revisions (infection prevention 3 Nov 2026, snakebite, a new spider and scorpion guideline, extremity fractures, airway). Many prolonged-field-care guidelines are still 2016 to 2017. There is no JTS pediatric or obstetric guideline.
3. **WHO Guidelines for drinking-water quality: new consolidated edition, 17 June 2026.** **FDA Food Code 2026** replaces 2022. **Dietary Guidelines for Americans 2025-2030** were released 7 January 2026.
4. Army field manuals reissued in 2025 and 2026: Ranger Handbook (TC 3-21.76, 19 Sep 2025), Military Mountaineering (TC 3-97.61, 26 Nov 2025), TC 21-3 cold weather (30 Sep 2025), new ATP 3-90.96 Arctic (2025), ATP 4-44 Water Support (8 Jul 2026), ATP 4-02.19 Dental Services (31 Jul 2026), FM 3-63 Detainee Operations (10 Mar 2026), FM 3-11 CBRN (10 Apr 2025). **The Kiwix Army ZIM (2024-12) has none of these.**
5. Others: AFRRI radiological casualties handbook 5th edition (2022); USAMRIID Blue Book 10th edition (Nov 2025); FEMA CPG 101 v3.1 (May 2025); FEMA P-320 safe rooms sixth edition; FAA Aviation Weather Handbook 8083-28B (2026); USCG SAR Addendum 16130.2I (Feb 2026) and Incident Management Handbook 3120.17C (June 2025); VA/DoD hypertension and COPD guidelines (2026); CDC vaccine storage toolkit (July 2026); EPA wildfire smoke guide (June 2026); UNHCR WASH Manual 8th edition (March 2026); NIST Handbooks 44, 130, 133 (2026); USGS geologic time fact sheet 2026-3023; Federal Judicial Center scientific evidence manual 4th edition; USCIS 2025 civics test guide.

**Sources that are gone, frozen or closed**

6. **CIA World Factbook was discontinued** (CIA notice of 4 February 2026). Kiwix holds a final snapshot.
7. **DOE Energy Saver pages return 404**; **EPA Burn Wise stopped updating on 30 October 2025**; USAID's document library (dec.usaid.gov) no longer resolves, taking "Water for the World" with it; usip.org no longer serves its publications; CDC's bioterrorism site is gone; NLM WISER is retired; the FDA Poisonous Plant Database is decommissioned; NIGMS and NIH curriculum booklets are offline; NREL was renamed and its addresses moved to nlr.gov. Anything still wanted from these should be captured now or taken from the archive.
8. **Login-only on the Army site**: TC 3-25.26 Map Reading and Land Navigation (still the 2013 edition, but the linked PDF now redirects to login), ATP 3-50.3, ATP 3-18.13 pack animals, TM 9-8000 automotive principles. Army Graphic Training Aids are CAC-only. Canada's nursing guidelines moved behind a portal.
9. **No longer free**: the UK Ship Captain's Medical Guide (24th edition, December 2024) is sold; the US Ship's Medicine Chest (2003, free on govinfo) is still the latest US one-volume guide. The Nautical Almanac is sale-only; **the USNO Air Almanac is a free whole-book PDF each year** and is the free official celestial almanac.

**Licence traps**

10. **MedlinePlus is not all public domain.** The A.D.A.M. Medical Encyclopedia, the ASHP drug monographs and the herb monographs are licensed to NLM and may not be redistributed; only the health-topic summaries, medical tests and genetics pages are public domain. The Kiwix MedlinePlus ZIM contains the licensed parts.
11. **Older WHO and FAO books say "All rights reserved"** (WHO Pocket Book of Hospital Care for Children 2013, IMCI chart booklet 2014, district-hospital surgery 2003; most FAO manuals from 1985 to 2001). WHO works from about 2016 on are CC BY-NC-SA 3.0 IGO and may be passed on non-commercially. SARE books are copyright SARE. The Psychological First Aid guide is copyright NCTSN and NCPTSD.

**Conflicts inside the government sources**

12. Federal sources do not print the same bleach dose for water: EPA's table (February 2026) is by bleach strength; Ready.gov (2021) and FEMA 477 (2004) give older single figures. Under the library method, EPA's current table is the subject authority. CDC's well-disinfection page (May 2025) has crossed table references.

**Good finds**

13. **ERIC** (US Department of Education) hosts about 75 Peace Corps manuals in full text (gardening, poultry, beekeeping, fish ponds, grain storage, wells, earth building, teaching), public domain, small PDFs.
14. **nvlpubs.nist.gov** hosts the old Bureau of Standards circulars: Lime (C30), Soap (C62), Inks (C426), heat treatment of steel (Monograph 88).
15. **Bureau of Reclamation manuals index**: about 100 free design manuals (small dams, canals, concrete, earth, groundwater, drainage, water measurement).
16. **A Kiwix ZIM of the USDA Complete Guide to Home Canning** (2015 revision, 19.8 MB) and a **Ready.gov ZIM (2026-10)** already exist.
17. Army TC 9-60, 9-62, 9-64, 9-72 (communications-electronics fundamentals) are active and public: an official replacement for the Navy NEETS modules, which have no official public host.

<<<ARCHIVE>>>
The archive index lists 432 files: 190 kit documents, 120 reference-tier documents, 40 incoming, 19 ZIM collections, 55 cards. Its 53 subject headings and the reference-tier publishers were compared with the tree.

### Topics the archive covers that the draft tree missed

Added to the tree in section 1, marked `from-archive`:

- Hunting, fishing and trapping regulations (state season booklets and statutes).
- Trapping methods by species (AFWA best management practices).
- Unexploded ordnance and abandoned mines.
- Home fire safety and escape planning (U.S. Fire Administration).
- Working-dog and pet emergency care (JTS K9 guidelines; FDA).
- Medicines and medical devices in a disaster (FDA insulin storage, drugs after floods).
- Diving medicine.
- TAK / ATAK operation (TAK Product Center user guide).
- Amateur-radio licence exam preparation (NCVEC question pools).
- Consumer device repair (iFixit).
- Wildlife damage management (APHIS Wildlife Services technical series).
- Home weatherization and leak repair (DOE, EPA WaterSense).
- Non-English editions (Spanish sheets from MedlinePlus, FEMA, USFA, FDA, NWS).
- State constitution and state law (Idaho).
- Physical fitness and conditioning (FM 7-22, ATP 6-22.5).

These archive sources were not re-verified in this pass, so they are in the tree but not in `sources.json`. Every other archive subject maps onto an existing topic.

### Archived sources with a newer or better government replacement

| Archived | Status found |
|---|---|
| FM 3-25.26 Map Reading and Land Navigation (2001) | Superseded: TC 3-25.26 (15 Nov 2013) is the active edition, but its PDF is now login-only on the Army site. The archive's incoming `TC3-25x26-Part1.pdf` may be the only reachable copy. |
| JTS Snakebite Envenomation CPG ID81 (file "26 Apr 2026 v1.1") | The JTS index lists this guideline with the date 27 Jul 2026 while the PDF file name still says 26 Apr 2026. Re-download and compare. |
| USCG Navigation Rules handbook (file of 2022-10-27) | Corrected file issued 8 August 2024 (Rule 35(g) text and a graphic). Replace. |
| Federal Rules of Evidence, Civil and Criminal Procedure (1 Dec 2025) | Amendments took effect 1 Dec 2026; the 2026 pamphlets were not yet posted on 2026-12-02. Re-download when posted. |
| AUXFOG v1.1 (2016) | No longer on CISA's field operations guides page; no replacement found. NIFOG v2.02 is current (same as archive). |
| Special Operations Forces Medical Handbook (2001) | No free official current edition found. Current free government sources for the same job: JTS Prolonged Casualty Care Guidelines (2021), Borden Institute "Prolonged Care" (2025), ATP 4-02.11 (2026). |
| Theater of Operations Electrical Systems, TM 3-34.46 (2013) | Its status could not be looked up; ATP 3-34.45 Electric Power Generation and Distribution (5 Feb 2024) is active and newer. Check whether TM 3-34.46 is still active. |
| NEETS modules (NAVEDTRA 14173A and others) | No official public host found, so currency cannot be shown. Army TC 9-60, 9-62, 9-64, 9-72 are active official equivalents. |
| MedlinePlus ZIM (2025-01) | Nearly two years old and includes licensed A.D.A.M. and ASHP content. Better: capture only the public-domain health topics (the topic XML is 29 MB). |
| CDC Travelers' Health ZIM (2024-11) | Holds the 2024 Yellow Book; the 2026 edition is online (no PDF). |
| USDA Avalanche Handbook, AH 489 (1976) | No newer government handbook found. Still the only one; treat as dated. Ready.gov has an avalanche sheet (2024). |
| EPA Burn Wise (2010, 2026 pages) | Programme ended; pages frozen since 30 Oct 2025. Keep the archived copies. |
| DOE Energy Saver guide (2022), Whole-House Weatherization (2025) | Energy Saver web pages now return 404. Keep the archived copies. |
| CDC Make Water Safe (2024), EPA Emergency Disinfection (Feb 2026) | Both are the current editions. Note the bleach-dose difference between EPA, Ready.gov and FEMA 477 (finding 12). |
| Complete Guide to Home Canning (2015) | Current. A 19.8 MB Kiwix ZIM of it exists. |
| Ship's Medicine Chest (2003), WHO Essential Medicines 24th list (2025), FDA KI guidance (2001), FEMA nuclear planning guidance 3rd ed (2022) and 72-hour guidance (2023), AFRRI 5th ed (2022), USAMRIID 10th ed (2025), ORNL-5037 (1979), TB MED 507 (2022), TB MED 508 (2026), TB MED 577 (2010), ATP 4-02.11 (2026), ATP 4-25.12 C2 (2025), ATP 3-50.21 (2018), Ranger Handbook (2025), TC 21-3 (2025), ATP 6-02.53 (2025), NIFOG 2.02, IRPG (Jan 2025), NIMS 3rd ed (2017), Are You Ready P-2064 (2020), Bowditch (2024), Chart No. 1 (Edition 13), Constitution Annotated (2022 + 2024 supplement), NIST SP 811 (2008), PFA field guide 2nd ed (2006) | All confirmed as the current editions. Additions worth making alongside them: FEMA "Nuclear Detonation Preparedness" 2nd ed (2024); JTS CBRN guideline series (2025 to 2026); NIST SP 330 (2019); ATP 3-90.96 Arctic (2025). |
| Non-government items in the archive: WikiMed, Appropedia, energypedia, iFixit, Wikivoyage, Wiktionary and Stack Exchange ZIMs; AFWA trapping BMPs; Where There Is No Animal Doctor; Robert's Rules (1915); Ray's Arithmetic; NCVEC pools; Honey Bee Health Coalition; ILRI; Meshtastic guide | Outside the owner's government-only rule. Government alternatives where they exist: Jefferson's Manual and House Rules (parliamentary procedure); DOE Fundamentals Handbook Mathematics and the What Works Clearinghouse mathematics guides (arithmetic teaching); FAO primary animal health care manual (veterinary; all rights reserved). The rest are gaps and need the owner's decision. |

<<<FRAMEWORKS>>>
Used for coverage only, not as sources.

- **FEMA Community Lifelines**: safety and security (Governance: security, policing; Hazards); food, hydration, shelter (Food & agriculture; Public health: water; Shelter); health and medical (Emergency & trauma care; Medicine without doctors; Public health); energy (Energy & power); communications (Electronics, radio & computing); transportation (Transport & navigation); hazardous materials (CBRN & hazardous materials); water systems (Public health: community water systems, sanitation). All eight have topics and sources.
- **Army survival priorities and the rule of threes** (ATP 3-50.21): first aid, shelter, fire, water, food, signalling, navigation, will to survive. All are topics under Survival & fieldcraft. Fire, and finding water in the wild, have no dedicated source beyond ATP 3-50.21 and the cold-weather manuals.
- **WHO essential health services and public health functions**: reproductive, maternal, newborn and child health; infectious disease; non-communicable disease; mental health; surgery and emergency care; essential medicines; surveillance, immunization, health promotion, environmental health. All have topics. Weakest: rehabilitation, palliative care and dentistry (few lay-level government sources).
- **Dartnell's *The Knowledge*, the Manual for Civilization, the Global Village Construction Set**: agriculture, food and clothing, substances (lime, soap, soda, acids), materials (clay, glass, metals), medicine, power, transport, communication (paper, printing, radio), advanced chemistry, time and place, the scientific method. All are topics. Government sources are thin exactly where these works are strongest: small-scale smelting and foundry, glass, textiles, paper and printing, and machine-tool building. Machine construction (GVCS-style) has no government source at all.
- **Library of Congress Classification** (A to Z): A general works (gap: encyclopedia); B philosophy and religion, M music, N fine arts, P language and literature (one enrichment topic, almost all gap; Project Gutenberg by LC class is the carrier); C, D, E, F history (thin: Army "American Military History", State Department outlines, LoC country studies; world history is a gap); G geography and recreation; H social sciences (economics topic); J political science and K law (well covered); L education; Q science; R medicine; S agriculture; T technology; U and V military and naval science; Z bibliography and library science. Every class has a topic; A, B, M, N, P and world history depend on non-government material.

<<<METHOD>>>
**Method.** I drafted the tree first from the four horizons (first hour to next century), then checked it against the frameworks above. Verification was split into thirteen passes by domain, each run as a separate research session with the brief's rules: fetch the issuer's index or landing page, record the edition as printed, look for supersession, write `verified: false` when the page could not be seen. A second set of passes looked only for specialist references (the owner's addendum). I merged the passes by script (duplicates removed by URL and title), kept each pass's evidence note in `sources-evidence.json`, and did the archive check last, after the draft, as the brief requires.

**Limits.**

- Of {N} sources, {NV} are marked verified. Of those, {NSN} were confirmed from a search result on the issuer's domain without opening the page, and {NERIC} were confirmed on ERIC, not on the author agency's own site. A strict reader should treat both groups as "probably right, re-check before download".
- I did not re-run the passes' checks myself one by one. The evidence notes let a reviewer re-check any entry; I re-checked three index pages myself on 2026-12-03 (the Army ATP list, the JTS guideline list, the CIA Factbook notice; 12 entries) and all matched what the passes recorded; the other entries rest on the passes.
- Many government hosts refuse scripted access (HTTP 403) or failed to resolve from this PC (all NGA hosts, parts of USDA, FPL, Borden by TLS). Their entries are `verified: false` or verified by search result only. NGA publications (Bowditch, Pub. 102, Pub. 117, sight reduction tables) need a re-check in a browser.
- A shared web-search limit ran out part-way through most passes; the rest was done by direct fetches. Topics that were never searched are named in the appendix (for example Extension fuel-storage guides, PAHO, UFC criteria, the USDA Yearbooks and Farmers' Bulletins on NAL, MIL-HDBK materials series).
- Sizes are approximate; many are estimates (marked "est" in `offline`) because nothing over 5 MB was downloaded. One PDF of 5.6 MB was fetched by accident (FEMA 72-hour guidance) and not used further.
- Distribution statements on Army publications were not read one by one; a publication listed on the public index is assumed releasable, and a few turned out to be login-only.
- Licences are quoted as seen on the page where one was seen; for many WHO, FAO and UN items the licence line on the PDF itself was not read and the entry says so.
- Horizon and priority tags are my judgement, set per topic, not per source.
- "Latest edition" is as of 2026-12-02 and 2026-12-03. Federal web content was changing during the check (hosts renamed, programmes ended), so some URLs will move again.
- Coverage is uneven: medicine, trauma, hazards, CBRN, water and governance are deep; fire-making, vehicle repair, wind power, lighting, wire telephony, metallurgy and woodworking have one source or none.
