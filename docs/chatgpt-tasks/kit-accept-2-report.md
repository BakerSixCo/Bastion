# kit-accept-2 report

This task accepted Lane E's batches kit-22 to kit-29 into the kit. Lane D audited them in `kit-audit-3` (22–24),
`kit-audit-4` (25–27), `kit-audit-5` (28) and `kit-audit-6` (29). As instructed, none of the audit findings holds a file
back. Each one is listed below as a candidate for the answer block list.

**Result:**

- **34 files accepted** into the kit, 40,213,800 bytes. All 34 are REFERENCE tier, in `reference/`.
  - kit-22 staged no files; only its report was merged.
- **Nothing skipped as a duplicate.** No staged file matches a document already in the kit.
- **No new trims.** None of the 34 entries has a trim plan. No entry is flagged `historic`, so `historic.json` came out
  unchanged when regenerated.
- **Kit verify:** 0 missing, 301 verified, 0 mismatched, 0 unknown, 0 unverified, 0 unreadable.
- **Kit tests:** 7 of 7 pass.

The kit files live only in the main checkout's git-ignored `tools/kit/docs/`. This branch commits only
`tools/kit/sources.json` (in the merge commits) and this report.

## Branch and merges

- **Base.** The worktree began at the repository's initial commit. I reset it to `origin/claude/hello-e9r4rq`
  (`936354a`) before merging.
- **Merges.** Each `chatgpt/kit-N` branch is one commit on the main line. I merged all eight in order, one `--no-ff`
  merge commit each: kit-22, kit-23, kit-24, kit-25, kit-26, kit-27, kit-28, kit-29.
  - kit-22 carries only its report and merged cleanly.
- **Conflicts.** kit-23 to kit-29 each conflicted in `sources.json`. Each was resolved as HEAD plus the entries that
  batch added, using a script.
  - The script checked that the branch only appended entries: none changed or removed an existing entry.
  - It checked that no added id, file path or SHA-256 collides with HEAD.
  - It copied the branch's appended text byte for byte.
  - It checked that the parsed result equals HEAD's entries plus the added ones.
- **Manifest size.** `sources.json` grew from 267 to 301 entries (+500 lines, the sum of the seven branches' own
  additions).
- **Staging consistency.** For every batch, the entries added on the branch are identical to Lane E's
  `.review-kit-N/staged-sources.json`. The set of staged files equals the set of manifest paths.

## Files accepted, per batch

Every file was hashed in staging and compared with its pinned SHA-256. It was then copied to `<kit path>.partial`,
hashed again, renamed into place and hashed a third time. All 34 matched at every step (**tested on PC**). No target
path existed beforehand.

| Batch | Topic | Files | OWN / REFERENCE | Bytes |
| --- | --- | ---: | --- | ---: |
| kit-22 | Microbiology and epidemiology (rights report only) | 0 | 0 / 0 | 0 |
| kit-23 | Firearm safety inspection policy | 1 | 0 / 1 | 1,259 |
| kit-24 | Household fire and weather preparedness | 9 | 0 / 9 | 19,854,630 |
| kit-25 | Heat and cold injury, water advisories | 3 | 0 / 3 | 16,313 |
| kit-26 | Paediatric emergency dosing and child pneumonia/diarrhoea | 2 | 0 / 2 | 3,904,914 |
| kit-27 | Human rabies post-exposure guidance | 2 | 0 / 2 | 289,195 |
| kit-28 | Current evidence for historic-only topics | 6 | 0 / 6 | 8,996,363 |
| kit-29 | Spanish first aid, health and preparedness | 11 | 0 / 11 | 7,151,126 |
| **Total** | | **34** | **0 / 34** | **40,213,800** |

**Per category:**

| Category | Files | Bytes |
| --- | ---: | ---: |
| Firearms (maintenance and safety policy) | 1 | 1,259 |
| Fire safety (English) | 3 | 4,790,145 |
| Weather hazards (flood, heat alerts, hurricane, tornado, lightning) | 6 | 15,064,485 |
| Heat and cold injury | 2 | 8,876 |
| Water | 1 | 7,437 |
| Paediatric clinical reference | 2 | 3,904,914 |
| Rabies | 2 | 289,195 |
| Poisoning | 1 | 790,996 |
| Stored-food pests | 1 | 6,349,168 |
| Meat and dairy processing, legume specifications | 4 | 1,856,199 |
| Spanish-language health and preparedness | 11 | 7,151,126 |
| **Total** | **34** | **40,213,800** |

### Per file

All paths are under `tools/kit/docs/reference/`. The `.md` files are Lane E's attributed text extracts (`origin:
derived`); the PDFs are publisher originals (`origin: url`).

| Batch | File | Bytes | Edition | Flags |
| --- | --- | ---: | --- | --- |
| kit-23 | `FWS-241-FW-2-Firearm-Safety-Inspection-and-Professional-Repair.md` | 1,259 | 2026-08-31 | `firearms` |
| kit-24 | `USFA-Our-Home-Fire-Escape-Plan.pdf` | 116,367 | 2020-01 | |
| kit-24 | `USFA-High-Rise-Apartment-and-Condominium-Fire-Safety.pdf` | 180,208 | 2020-10 | |
| kit-24 | `USFA-Hear-the-Beep-Where-You-Sleep.pdf` | 4,493,570 | 2025-11 | |
| kit-24 | `NWS-Flood-Safety-for-You-and-Your-Family.pdf` | 6,699,360 | 2024-10 | |
| kit-24 | `NWS-Extreme-Heat-Alert-Names-and-Thresholds-Factsheet.pdf` | 257,291 | 2025-03 | |
| kit-24 | `NWS-Weather-Safety-Heat-English-Spanish.pdf` | 1,290,569 | undated | `edition-unrecorded` |
| kit-24 | `NWS-Hurricane-Safety-for-You-and-Your-Family-2018.pdf` | 4,151,781 | 2018-08 | |
| kit-24 | `NWS-Tornado-Safety-for-You-and-Your-Family-2018.pdf` | 1,994,495 | 2018-08 | |
| kit-24 | `NOAA-Knows-Lightning-2014.pdf` | 670,989 | 2014-05 | |
| kit-25 | `NWS-Heat-Cramps-Exhaustion-Stroke.md` | 2,757 | undated | `edition-unrecorded` |
| kit-25 | `NWS-During-Extremely-Cold-Weather.md` | 6,119 | undated | `edition-unrecorded` |
| kit-25 | `EPA-Water-Decontamination-FAQ-for-Customers-2026.md` | 7,437 | 2026-09-21 | |
| kit-26 | `Michigan-MDHHS-MI-MEDIC-Pediatric-Emergency-Reference-4.1.5.pdf` | 979,040 | 2024-04 | |
| kit-26 | `WHO-Guideline-Management-Pneumonia-and-Diarrhoea-in-Children-9789240103412.pdf` | 2,925,874 | 2024-12-31 | |
| kit-27 | `Maine-CDC-Health-Advisory-2026PHADV025-US-CDC-Rabies-PEP.pdf` | 285,065 | 2026-09-15 | |
| kit-27 | `UKHSA-Rabies-Post-Exposure-Risk-Assessment-2026.md` | 4,130 | 2026-11-20 | |
| kit-28 | `EPA-Recognition-Management-Pesticide-Poisonings-6e-Chapter-3.pdf` | 790,996 | 2013 | |
| kit-28 | `MSU-Extension-P2443-Control-Household-Insect-Pests-2026.pdf` | 6,349,168 | 2026-07 | |
| kit-28 | `Iowa-State-Djimsa-Deep-Tissue-Beef-Carcass-Chilling.pdf` | 951,300 | 2022 | |
| kit-28 | `USDA-9-CFR-Part-416-Establishment-Sanitation-2026.pdf` | 208,311 | 2026-01-01 | |
| kit-28 | `USDA-AMS-Commodity-Specification-Dry-Edible-Beans-Peas-Lentils-2023.pdf` | 505,055 | 2023-07 | |
| kit-28 | `WI-DATCP-Buttermaker-License-Exam-Study-Guide.pdf` | 191,533 | 2021-11-27 | |
| kit-29 | `FDA-Seguridad-alimentaria-agua-apagones-inundaciones-2023.pdf` | 858,408 | 2023-01 | |
| kit-29 | `FEMA-P-2131-Plan-de-comunicacion-familiar-para-emergencias-2018.pdf` | 1,084,447 | 2018-07 | |
| kit-29 | `USFA-Seguridad-contra-incendios-en-el-hogar.pdf` | 1,078,934 | 2020-08 | |
| kit-29 | `USFA-Seguridad-contra-el-monoxido-de-carbono.pdf` | 356,994 | 2025-12 | |
| kit-29 | `USFA-Incendios-forestales-Protejase-y-proteja-su-comunidad.pdf` | 3,546,286 | 2020-08 | |
| kit-29 | `USFA-Los-generadores-portatiles-y-las-tormentas-de-invierno.pdf` | 200,011 | 2020-01 | |
| kit-29 | `MedlinePlus-Primeros-auxilios-es.md` | 3,708 | 2026-07-22 | |
| kit-29 | `MedlinePlus-Servicios-de-emergencias-medicas-es.md` | 1,474 | 2026-07-24 | |
| kit-29 | `MedlinePlus-Preparativos-y-recuperacion-ante-un-desastre-es.md` | 1,292 | 2025-05-12 | |
| kit-29 | `MedlinePlus-Heridas-y-lesiones-es.md` | 1,610 | 2021-12-14 | |
| kit-29 | `NIDDK-Concentracion-baja-glucosa-hipoglucemia-es.md` | 17,962 | 2021-07 | |

SHA-256 values are in `tools/kit/sources.json` and in each batch's own report.

## Duplicate check

No file was skipped. Each of the 34 staged files was checked against the kit as it stood before acceptance
(**tested on PC**):

- **SHA-256** against all 267 pinned hashes, and against a fresh hash of every file on disk in `tools/kit/docs/`.
- **File name** against every manifest file name, case-insensitive.
- **Source URL** against every manifest `url` and every URL recorded in `inputs`.
- **Topic.** I read the manifest titles for overlapping topics: heat, cold, water, fire, generators, sanitation, butter
  and Spanish. The nearest neighbours are related but different documents:
  - TB MED 507/508, CPSC 5123 and FEMA *Are You Ready?*
  - the EPA emergency-disinfection extract
  - the historic 1924 USDA butter bulletin
  - the DLIFLC Spanish guide

Lane E had already left out copies it found in the kit or in earlier batches. From the kit: FEMA P-2064, the NWS winter
brochure, the DOJ storage brochure and the CDC water PDFs. From an earlier batch: kit-29 did not repeat kit-24's
bilingual heat sheet.

## Not accepted

| Item | Reason |
| --- | --- |
| kit-22 | No files staged: OpenStax *Microbiology* is rights-held (AI-use clause), CDC SS1978 stays deferred. Report merged only. |
| Everything in `.review-kit-23` … `.review-kit-29` other than the staged copies | Outside this task. These are Lane E's rights-review originals, source HTML and review PNGs. They include rights-held or unverified works: WHO Model Formulary 2010, WHO Pocket Book 2013, WHO Europe primary-care pocket book (an HTML shell), WHO SEARO rabies decision tree, SDSU *Butcher's Guide*, NZ MPI dairy template, USFA *Every Second Counts*, the 2019 NWS tornado flyer and the Huntsville brochure. They also include superseded copies (USDA AMS 2021 pulse specification) and sources left unstaged (Maine provider algorithm, Minnesota and UKHSA HTML). |

## Audit findings per accepted file (answer-block candidates)

Page numbers are one-based physical PDF pages, as in `answer-block-list-1.json`. For `.md` files the list has no page,
so the line is given; the passage or the whole file would need blocking.

**Two of Lane D's own dispositions were holds.**

- `kit-audit-4` said the MI-MEDIC ketamine arithmetic "is sufficient to hold this page for owner review".
- It said the NWS cold-page CPR line "warrants holding the article as a cold-weather replacement pending review".

Following this task's instruction, both files are accepted. These two are the strongest block candidates and should go
on the block list before either file reaches a device.

### Strong block candidates (wrong or unsafe as printed)

| File | Where | Finding | Audit |
| --- | --- | --- | --- |
| `Michigan-MDHHS-MI-MEDIC-Pediatric-Emergency-Reference-4.1.5.pdf` | p. 27 | The adult IV ketamine row prints `500 mcg/5 mL` beside 75–150 mg and 0.75–1.5 mL. The printed volume holds one-thousandth of the stated mass. Other ketamine rows on the page read `500 mg/5 mL`. | kit-audit-4 #1 |
| `Michigan-MDHHS-MI-MEDIC-Pediatric-Emergency-Reference-4.1.5.pdf` | pp. 8, 12 | p. 8: on the gray 3–5 kg card, the second adenosine dose is `1 mg` in `0.4 mL` of 6 mg/2 mL, which is 1.2 mg (+20%). p. 12: on the red 8–9 kg card, the first dose shows a bare `0.9` with no unit. | kit-audit-4 #2 |
| `NWS-During-Extremely-Cold-Weather.md` | line 62 | `If the person is unconscious, administer CPR.` CPR is not conditioned on breathing or pulse. TB MED 508 (2026) requires a prolonged check in severe hypothermia. | kit-audit-4 #3 |
| `MedlinePlus-Primeros-auxilios-es.md` | line 17 | `un RCP (DEA)` uses the abbreviation for CPR to name the AED. | kit-audit-6 #3 |
| `FDA-Seguridad-alimentaria-agua-apagones-inundaciones-2023.pdf` | p. 3 | The drinking-water bleach amount (8 drops per gallon) gives no stock strength, no cloudy-water amount and no chemical-contamination limit. `Hierva el agua por 1 minuto` has no altitude condition. | kit-audit-6 #1 |
| `FDA-Seguridad-alimentaria-agua-apagones-inundaciones-2023.pdf` | p. 2 | Read alone, the `45° F o menos` reading can pass for proof that perishable food is safe. The preceding time-above-40 °F condition is easily lost. | kit-audit-6 #2 |

### Caveats: safe in context, risky as an isolated passage

| File | Where | Finding | Audit |
| --- | --- | --- | --- |
| `NWS-Hurricane-Safety-for-You-and-Your-Family-2018.pdf` | p. 2 | Shelter "on the lowest level" omits FEMA's "not subject to flooding". The generator warning covers only indoor use, not outdoor clearance from openings (CPSC; FEMA ≥ 20 ft). | kit-audit-3 #1, #3 |
| `NWS-Tornado-Safety-for-You-and-Your-Family-2018.pdf` | p. 2 | Lowest-floor shelter without FEMA's flood-risk qualifier. | kit-audit-3 #2 |
| `NWS-Weather-Safety-Heat-English-Spanish.pdf` | p. 1 | The heat-exhaustion and heat-stroke action charts (including `CALL 911`) are images with no text layer. This is a retrieval gap, not a conflicting recommendation. | kit-audit-3 #4 |
| `NWS-Extreme-Heat-Alert-Names-and-Thresholds-Factsheet.pdf` | p. 1 | Mock alert: `up to 111` is a sample value, and "Mon Jun 24 2025" was a Tuesday. It is not a threshold. | kit-audit-3 #5 |
| `NWS-During-Extremely-Cold-Weather.md` | line 52 | Frostbite rewarming says `warm, NOT hot` with no temperature and no no-refreezing condition (TB MED 508 pp. 50–51). | kit-audit-4, scope |
| `NWS-Heat-Cramps-Exhaustion-Stroke.md` | lines 29, 33 | `above 103°F` and the one-hour escalation are NWS lay criteria. They differ from the Army exertional criteria and the 30-minute interval in ATP 4-02.11. | kit-audit-4, scope |
| `WHO-Guideline-Management-Pneumonia-and-Diarrhoea-in-Children-9789240103412.pdf` | pp. 13, 33 | The p. 13 summary of the diarrhoea recommendation omits the p. 33 footnote "Cholera was not considered". Fast-breathing and chest-indrawing branches (pp. 19, 21) and the facility-only hypoxaemia signs (p. 26) need their conditions. | kit-audit-4 #6, scope |
| `Michigan-MDHHS-MI-MEDIC-Pediatric-Emergency-Reference-4.1.5.pdf` | whole file; pp. 6, 28, 29 | A dose detached from its colour band, weight, indication, concentration and route is incomplete. Pages 6, 28 and 29 (the poster and two poisoning charts) have no text layer. | kit-audit-4, scope |
| `EPA-Recognition-Management-Pesticide-Poisonings-6e-Chapter-3.pdf` | pp. 4–5 | p. 4 opens "Syrup of ipecac was historically given…". The restriction ("unlikely … would ever be indicated for home or pre-hospital gastric decontamination") is on p. 5. Block p. 4 if a chunk can carry p. 4 without p. 5. | kit-audit-5 #1 |
| `WI-DATCP-Buttermaker-License-Exam-Study-Guide.pdf` | p. 4 | 165 °F/30 min (vat) and 185 °F/15 s (HTST) are licensed-plant conditions. No household on-farm equivalent is validated. | kit-audit-5 #2 |
| `Iowa-State-Djimsa-Deep-Tissue-Beef-Carcass-Chilling.pdf` | pp. 12–13 | Commercial-plant deep and surface temperatures are study measurements, not an on-farm endpoint. | kit-audit-5 #3 |
| `MSU-Extension-P2443-Control-Household-Insect-Pests-2026.pdf` | p. 19 | Freezing applies only when there are "no signs of infestation", and kills eggs and young larvae of most pests. Infested food is handled separately (p. 17). | kit-audit-5 #4 |
| `USDA-AMS-Commodity-Specification-Dry-Edible-Beans-Peas-Lentils-2023.pdf` | pp. 5–6 | `Moisture – 10% to 15%` is a procurement grade for named bean classes, not a household drying endpoint. | kit-audit-5 #5 |
| `USDA-9-CFR-Part-416-Establishment-Sanitation-2026.pdf` | p. 5 | Part 417 (HACCP) begins on the same page. The file has no on-farm chilling or dressing standard. | kit-audit-5 #6 |
| `MedlinePlus-Preparativos-y-recuperacion-ante-un-desastre-es.md` | line 9 | `Asegúrese de evacuar su casa` drops the "be ready to" of the English page. It reads as an unconditional order to evacuate. | kit-audit-6 #4 |
| `USFA-Incendios-forestales-Protejase-y-proteja-su-comunidad.pdf` | p. 1 | The footer wording makes local officials the object of "leave". This is a printed defect; the main boxes are clear. | kit-audit-6 #4 |
| `USFA-Los-generadores-portatiles-y-las-tormentas-de-invierno.pdf`, `USFA-Seguridad-contra-el-monoxido-de-carbono.pdf` | p. 1 | Outdoor generator use without CPSC's "away from doors, windows and vents", FEMA's 20 ft or cooling before refuelling. | kit-audit-6 #5 |
| `NIDDK-Concentracion-baja-glucosa-hipoglucemia-es.md` | lines 152–169 | Oral 15–20 g glucose, with no ability-to-swallow criterion and no paediatric band. The honey and syrup examples need the infant restriction. | kit-audit-6 #6 |
| `FEMA-P-2131-Plan-de-comunicacion-familiar-para-emergencias-2018.pdf` | p. 4 and others | PDFium emits Spanish lines in reversed word order; pypdf reads them correctly. The phone uses PDFBox and was not tested; this needs a `kit-text-N` check. | kit-audit-6 #7 |
| `FWS-241-FW-2-Firearm-Safety-Inspection-and-Professional-Repair.md` | whole file | No finding. It is administrative inspection and repair policy for official-duty equipment; step-by-step cleaning is still a kit gap. | kit-audit-3 |
| `NWS-Flood-Safety…`, `NOAA-Knows-Lightning-2014.pdf`, `USFA-Our-Home-Fire-Escape-Plan.pdf`, `USFA-High-Rise…`, `USFA-Hear-the-Beep…`, `EPA-Water-Decontamination-FAQ…`, `Maine-CDC-Health-Advisory…`, `UKHSA-Rabies…`, `MedlinePlus-Servicios…`, `MedlinePlus-Heridas…`, `USFA-Seguridad-contra-incendios-en-el-hogar.pdf` | — | No conflicting finding. The lightning statistics are historical (2014), and the high-rise elevator and shelter branches are conditional. FA-354S's "más de 10 años" differs slightly from USFA's other handout, which counts alarms of exactly 10 years. The rabies sources are U.S.- and England-specific. | kit-audit-3, -4, -6 |

### Findings on files already in the kit (raised by these audits)

| File | Where | Finding | Audit |
| --- | --- | --- | --- |
| `EPA-Emergency-Disinfection-of-Drinking-Water-2026.md` (OWN) | line 17 | `above 5,000 feet (1,000 meters)`: 5,000 ft is 1,524 m. The new EPA FAQ and the installed CDC sheet both use 6,500 ft. | kit-audit-4 #7 |
| WikiMed ZIM, `Oral_rehydration_therapy` | Zinc section | It attributes 10–20 mg zinc daily to WHO, but WHO's 2024 guideline (p. 13, p. 35) now suggests 5 mg. | kit-audit-4 #5 |
| `Special-Operations-Forces-Medical-Handbook-2001.pdf` (historic) | p. 411 | `Syrup of ipecac - effective in some cases`. Its block entry already lists pp. 158, 414, 426 and 427; p. 411 is a candidate addition. | kit-audit-5 #1 |
| `USDA-Historic-FB876-Making-Butter-on-the-Farm-1924.pdf` (historic) | p. 19 | 145–150 °F for 25–30 min falls below both modern pasteurization pairs in 7 CFR § 58.334. | kit-audit-5 #2 |
| `reference/CVM-Where-There-Is-No-Animal-Doctor-English.pdf` | p. 272 | Already on `answer-block-list-1.json`. The accepted Maine/CDC and UKHSA sources are the current counter-evidence. | kit-audit-4 #4 |

**Anchor spot check (tested on PC).** I re-read Lane D's quote anchors in the installed kit copies with pypdf 7.2.0,
and in the `.md` files by line. All 29 anchors were found on the stated physical page or line.

- One anchor needed a line-break hyphen joined: "pre-/hospital" on EPA p. 5.
- The NIDDK anchor is on line 157, inside the 152–169 range Lane D cited.
- The MI-MEDIC p. 12 bare `0.9` and the image-only chart content were not re-checked; they are Lane D's visual
  findings.

## Licence notes that constrain later handling

- **MI-MEDIC (CC BY-NC-ND 4.0) must ship unmodified.** It can be blocked from answers at retrieval, but it cannot be
  trimmed or re-cut.
- **WHO child guideline (CC BY-NC-SA 3.0 IGO).** Any adaptation must carry the same licence.
- **MSU P2443** may be copied "without alteration for nonprofit educational purposes".
- **Djimsa et al. (CC BY 4.0).**
- **EPA pesticide chapter (EPA and MUSC).** Covered by EPA's statement that the documents "may be freely distributed and
  used for non-commercial, scientific and educational purposes".
- **The rest.** U.S. federal works or attributed extracts of them, plus three others:
  - the Maine CDC alert, which reproduces the U.S. CDC advisory
  - the Wisconsin DATCP guide, which prints no notice
  - UKHSA, under the Open Government Licence v3.0

## Bytes added

| Where | Bytes |
| --- | ---: |
| `tools/kit/docs/reference/`, accepted files | 40,213,800 |
| `tools/kit/out/`, trims | 0 (no new trim plans) |
| **Total new bytes on the PC** | **40,213,800** |

**Phone footprint.** No entry is trimmed, so all 34 files ship as they are: 40,213,800 bytes.

## Open items for the coordinator

- **Block list.** Add the six strong candidates above to the answer block list before these files go to a device. The
  three entries on files already in the kit are also candidates.
  - The `.md` entries need either a line-level block or a whole-file block; the current list format is page-based.
- **Tier.** Lane E placed all 34 files in `reference/`, including federal agency works (NWS, USFA, FDA, FEMA, EPA, USDA,
  NIDDK, MedlinePlus). They therefore rank below OWN and OFFICIAL passages (`SourcePolicy.preferTruth`). I kept Lane E's
  tiers unchanged; moving any to the docs root is a separate decision.
- **Spanish retrieval.** kit-29 is the first Spanish clinical material. The English quantity and dose sweep returned zero
  readings on it, so its clinical numbers have only had Lane D's manual review.
- **Device test not done.** No accepted file was imported on the emulator or a phone (`kit-device-N`). The
  phone-faithful text check (`kit-text-N`) was not run; this matters for the FEMA P-2131 word order and the MI-MEDIC
  image-only pages.

## Verification

- **Tested on PC.** `python -I tools/kit/kit.py verify C:/Users/ccie5/StudioProjects/Bastion/tools/kit/docs` printed
  "0 missing, 301 verified, 0 mismatched, 0 unknown, 0 unverified, 0 unreadable" and exited 0. Before this task it
  reported 267 verified.
- **Tested on PC.** `python -I tools/kit/test_kit.py -v` ran 7 tests, all OK, including the schema check and
  historic-asset parity.
- **Tested on PC.** `python -I tools/kit/historic_list.py` regenerated `historic.json`. Its content is unchanged
  (30 names), because no accepted entry carries the `historic` flag. The file is therefore not in the commit.
- **Tested on PC.** `kit.py trim`: no new trim plans, so nothing to run. The 7 existing plans are unchanged.
- **Tested on PC.** SHA-256 was checked before and after every copy (34 files). The duplicate, staging-consistency and
  anchor checks are described above.
- **Not tested.** App import, retrieval, PDFBox text extraction on the phone, and the answer block list itself.
