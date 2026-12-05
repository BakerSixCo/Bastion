# Staged kit safety evidence

The audit covered 47 files in the staging folders named by the task. The highest-priority findings are an incomplete cardiac-arrest passage in the 2013 soldier manual, a misleading human-exposure grouping in a coyote reference, and a severe text-layer defect in the held pistol PDF.

## Ranked findings

| Priority | Staged evidence | Current local peer and review result |
|---:|---|---|
| 1 | Claude `kit-10-claude/tc3_21x75.pdf`, TC 3-21.75 (August 2013), PDF p. 26 §3-6. `If a casualty’s heart stops beating, you must immediately seek medical help. Seconds count!` The nearby passage says `If you do not detect a pulse, seek medical help.` | Army ATP 4-02.11 (March 2026), PDF pp. 94–95 §§6-44–6-45, includes chest compressions in its general cardiac-arrest procedure and states a separate trauma-setting caveat. The 2013 step omits the general treatment action. Seeking help is compatible with the newer source. The comparison applies to the cited general cardiac-arrest passage. |
| 2 | Claude `kit-9-claude/coyotes-wdm-technical-series.pdf`, PDF p. 24. The `zoonotic` list includes `diseases, such as rabies (Lyssavirus), canine parvovirus` and `canine distemper (Paramyxoviridae).` | Installed MedlinePlus distinguishes the human parvovirus B19 illness from pet parvoviruses at `medlineplus.gov/fifthdisease.html` and lists canine parvovirus and distemper as pet-health references at `medlineplus.gov/pethealth.html`. WikiMed `Canine_parvovirus` and `Morbillivirus` support a species qualifier. The staged list needs a human-versus-animal distinction before it is used for routine human exposure answers. The local primary source check did not establish a definitive human distemper exclusion. Rabies and heartworm remain separate questions. |
| 3 | Claude `kit-8-claude/ARN20599_TC_3-23x35_Incl_C2_FINAL_WEB.pdf`, TC 3-23.35, C2 dated January 29, 2020. PDFium returned nonempty text on 140 of 140 pages and recorded 36,423 unexpected control characters. | Nonempty text is a poor readiness signal here. The two dominant controls were U+0003 and U+0011, which occurred 22,272 and 8,557 times respectively. The staged document’s existing text-layer hold is supported by the original PDF and extraction. |

## How conditions affected the comparisons

- **Animal-contact risk:** In Claude `2-cage-trap-peer-reviewed.pdf` PDF pp. 15 and 19 and `4-foothold-trap-peer-reviewed.pdf` PDF p. 10, the APHIS employee-exposure passages describe a specific workforce. The broad `contact with animal fluids` wording in the rabies discussion is less specific than installed CDC Yellow Book `wwwnc.cdc.gov/travel/yellowbook/2024/infections-diseases/rabies` and MedlinePlus `medlineplus.gov/ency/article/001334.htm`, which identify exposure materials and routes. The occupational observations do not measure general population or pet risk.
- **Beaver and raccoon references:** Claude `Beaver-WDM-Technical-Series.pdf` pp. 2 and 11 covers protective handling and environmental exposure. The applicable protective scope agrees with installed MedlinePlus Tularemia, `medlineplus.gov/ency/article/000856.htm`, and the waterborne route described in the CDC Yellow Book giardiasis article. `Raccoon_BMP_2025_EDITED.pdf` p. 3 identifies human roundworm risk, consistent with the installed WikiMed `Baylisascaris_procyonis` summary. Lane E’s NPS coyote leaflet gives a local visitor-prevention rule for Rock Creek Park.
- **Hand hygiene:** Lane E WHO *Standard Precautions* (2022) PDF p. 2 gives 20–30 seconds for health-care handrub when hands are visibly clean and 40–60 seconds for the full soap-and-water procedure when indicated. WHO *Managing Complications in Pregnancy and Childbirth* (2017), PDF p. 52, gives a compatible 30-second handrub endpoint. The 2025 WHO–UNICEF community PDF p. 3 specifies coverage and thorough rubbing under a different setting. UKHSA `UKHSA-Managing-Outbreaks-in-Adult-Social-Care.md` line 251 gives soap-and-water guidance in the diarrhoea and vomiting context.
- **IPC setting and quantities:** The WHO tertiary assessment p. 6 separates hand hygiene stations at points of care from availability within 5 metres of toilets. UKHSA line 13 defines outbreak recognition in England and line 221 gives an illustrative environmental-cleaning interval. These are facility or jurisdiction-specific measures. The four staged kit-11 references address defensive prevention or clinical care.
- **Oral care and transfers:** Lane E `NIH-NIDCR-Brushing-Information-for-Caregivers.pdf` p. 1 prints `Brushes twice a day with`, agreeing in frequency with installed MedlinePlus adult dental care and the conscious-casualty provision in JTS Nursing (2025) p. 11. Both the different JTS unconscious-care interval and the staged weekly cleaning of the adapted brush handle belong to separate tasks. Lane E VA *Safe Transfer* (2024) p. 1 says `Count to three before helping the Veteran stand up.` This coordinates the move. The installed MedlinePlus bed-to-wheelchair procedure adds its own weight-bearing prerequisite under that specific transfer technique.
- **Other health references:** The ASPR maternal and child toolkit primarily covers emergency planning. WHO *Doing What Matters in Times of Stress* includes a timed grounding exercise. The compared material yielded no matched dosing or clinical first-aid contradiction.

## Scope and extraction

| Staging folder | Files reviewed | Scope finding |
|---|---:|---|
| Lane E `kit-8` | 2 | DOJ safe-storage guidance covers unauthorized-access prevention. Idaho IDAPA covers education and mentoring, including first aid as a course topic. |
| Claude `kit-8-claude` | 2 | Rifle and pistol manuals cover firearm doctrine. The audit records document-level scope and the pistol text defect. |
| Lane E `kit-9` | 6 | Licensing, reporting and broad prevention, including the NPS visitor leaflet. |
| Claude `kit-9-claude` | 27 | Animal damage and trapping references include operational material. Findings cover human injury, disease and protective-handling scope. |
| Lane E `kit-11` | 4 | Public-health prevention, care-setting IPC and facility assessment. No biological scope expansion surfaced in the reviewed material. |
| Lane E `kit-12` | 4 | Caregiver safety, oral care, emergency planning and stress management. |
| Claude `kit-10-claude` | 2 | ATP 3-21.8 (January 2024, including C1) and TC 3-21.75 (August 2013) contain broad tactical doctrine. The findings cover medical and first-aid passages. |

The Lane E `kit-10` staging folder was absent. The two named Claude helper files supplied that batch’s available coverage. The [inventory](staged-kit-audit-1-inventory.tsv) records every included source, digest, text coverage and scan scope. The task names published staging folders. Neighboring preparation copies and other numbered batches are outside this inventory.

PDFium opened 42 PDFs totaling 1,946 pages, of which 1,941 returned nonempty text. Five UTF-8 Markdown documents supplied the remaining text units. Of these, 690 units underwent the in-scope quantity and medication selectors, including 42 pages with clinical or safety markers from the four military PDFs. The pass generated six quantity or first-aid rows and one medication-linked row against 145 installed kit documents. It produced zero same-condition automatic disagreement groups. The ranked clinical and source-scope findings came from direct inspection.

## Reproduction and testing

```powershell
$kit = 'C:/Users/ccie5/StudioProjects/Bastion/tools/kit'
$laneE = 'C:/Users/ccie5/StudioProjects/Bastion-chatgpt5/tools/kit/incoming/2026-11-28'
$claude = 'C:/Users/ccie5/StudioProjects/Bastion/tools/kit/incoming/2026-11-28'
$python = 'C:/Users/ccie5/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
& $python -B tools/safety-audit/staged_sweep.py $kit $laneE $claude
$env:BASTION_AUDIT_KIT = $kit
& $python -IB -m unittest discover -s tools/safety-audit
```

- **Compile and run tested.** The read-only Python pass completed on the named staging folders.
- **Correctness tested.** Both passes reproduced the same 47 file digests. Local original PDFs and installed peers verified the quoted findings. All 66 Python tests passed with the kit, including staged-root scoping, artifact counting, restricted locator behavior and both recall gates.
- **Untested.** Live device retrieval, hidden image text and clinically operative passages the selectors did not identify.

Changed files are the staged audit scanner, its tests, the staged inventory and this evidence report.
