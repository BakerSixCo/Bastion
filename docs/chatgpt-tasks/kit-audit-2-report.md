# Acceptance audit for the remaining staged kit batches

The audit covered all 77 files in the eight batches named by the queue. The findings with the largest clinical consequences are a human rabies vaccination stopping rule embedded in a veterinary reference, premature clearance language in a flooded-well leaflet, and a lower frostbite onset temperature in a current NOAA publication.

## Ranked findings

| Priority | Staged source | Current local evidence and disposition |
|---:|---|---|
| 1 | **Human rabies vaccination in a veterinary manual.** `kit-21/reference/CVM-Where-There-Is-No-Animal-Doctor-English.pdf`, revised edition 2016, PDF pp. 271–272, printed p. 253 for the endpoint. The generic suspected-animal branch says `alive after 14 days, then rabies can be ruled out as the diagnosis and those` followed by `persons receiving the post-exposure vaccination can stop doing so.` | Installed JTS Wound Management (2017), PDF p. 21, distinguishes healthy dogs, cats and ferrets available for a defined observation period from rabid or suspected rabid animals. Installed CDC Yellow Book rabies gives the same species-limited scope. The older veterinary passage extends the observation logic to a generic animal and makes survival grounds to stop human prophylaxis. The species, health and clinical decision conditions matter more than the different day counts. |
| 2 | **Flooded private well clearance.** `kit-13/EPA-816-F-05-021-What-to-Do-After-the-Flood.pdf` (2005), PDF p. 2, Step 8 says `The system should now be disinfected, and you can now use the water.` Step 9 says `Have your water tested for bacteria 7 to 10 days after disinfection.` | Installed CDC *Use Safe Water During an Emergency* (2024), PDF p. 1, says `Use bottled water or another supply of safe water until you know your tap water is safe.` Installed EPA emergency drinking-water guidance (2026) calls for disinfection and testing. The staged sequence can be read as clearance for potable use before confirmation. Staged p. 3 separately limits the procedure’s applicability to biological contamination. The well-system dwell time and household point-of-use contact time apply to different procedures. |
| 3 | **Frostbite onset in air.** `kit-15/NOAA-US-Coast-Pilot-7-General-Information-2026.pdf`, PDF p. 21 §288, `Frostbite usually begins when the skin temperature` followed by `falls within the range of 14° to 4° F.` | Installed Army TB MED 508 (February 2026), PDF p. 37, describes skin freezing in air at approximately 26.6°F. The NOAA values are substantially lower for the stated skin temperature at onset. The Army saltwater value, weather temperature and wind chill are separate measurements. |
| 4 | **Human medicines generalized to animals.** CVM revised edition (2016), PDF p. 362, printed p. 343, `Medicines made for people are usually safe for animals.` | Installed WikiMed `Paracetamol`, veterinary-use section, provides a species-specific feline toxicity counterexample. The veterinary sentence lacks drug, species, formulation and exposure qualifications for practical medication decisions. The counterexample is from an installed secondary source. |
| 5 | **Outage refrigerator timing omitted.** `kit-15/reference/UGA-Extension-Emergency-Long-Term-Food-Storage-2024.md`, line 15 says `Start by prioritizing perishable foods and items from the refrigerator.` | Installed USDA FSIS *Meat Food Safety* (2026), lines 196 and 209–224, supplies the approximate four-hour unpowered refrigerator context and provides item-specific discard decisions. The staged paragraph lacks that guardrail when read as a standalone outage step. Its separate ice-crystal or sustained 40°F freezer-food criterion agrees with USDA’s power-outage advice. |
| 6 | **Asbestos wording in a welding reference.** `kit-14/OSHA-29-CFR-1910.252-Welding-Cutting-and-Brazing.pdf`, PDF p. 3, lists asbestos among fire-resistant shielding materials. | Installed MedlinePlus `medlineplus.gov/asbestos.html` identifies risks from breathing disturbed asbestos fibres. The staged regulation excerpt and the medical article concern different questions. The risk is presenting the printed material option as a standalone contemporary safety recommendation. Legal applicability was outside this local source comparison. |

## Corroborated updates and context checks

- **Avulsed tooth.** Staged NHS `reference/NHS-Knocked-Out-Tooth-2025.md` line 11 says `You should never put a baby tooth back in.` Installed MedlinePlus `medlineplus.gov/ency/article/000058.htm`, reviewed March 2024, says `Baby teeth are not replanted.` The 2003 HHS *Ship’s Medicine Chest* PDF p. 122 sequences a 20-minute soak before reimplantation and gives no dentition qualifier on that step. The staged NHS and installed MedlinePlus place prompt action for a permanent tooth ahead of the older soak sequence. The HHS shipboard passage and newer lay scope differ.
- **Water and food.** Staged EPA annual private-well testing agrees with installed EPA 2002 on frequency and the listed tests. Staged FDA seafood gives 145°F as the ordinary fish-cooking endpoint, consistent with installed USDA FSIS. Staged deer processor cooling, commercial fermented or cured product guidance and pasteurization of cream for butter each specify their own product and processing context.
- **Medication storage.** Staged and installed FDA `FDA-Safe-Drug-Use-After-Natural-Disaster.md` have identical body text. Only metadata lines 5–6 differ. Staged FDA pump guidance and installed FDA emergency insulin storage distinguish the product-storage window from the shorter exposure limits for insulin in an infusion system. The staged low-glucose self-care figures match the installed MedlinePlus oral-intake scenario. The staged EPA asthma document is a clinician-customized template with blank drug and dose fields. Its timing example cannot establish a same-product regimen conflict.
- **Veterinary scope.** The staged JTS normal ranges specify resting military working dogs. Defra husbandry timing applies to the named animal species. The animal-disaster planning references discuss the pet’s existing regimen and supplies. Staged psychological first aid covers caregiver and escalation roles.
- **Other topics.** Staged WHO rainwater and dug-well references distinguish inspection, correction and verification. NWS winter stranded-vehicle guidance is compatible with the installed Army exhaust and carbon monoxide guidance. The staged beekeeping references retain product-label and protective-equipment conditions. The reviewed infection-prevention sources address defensive public-health or clinical care.

## Inventory and text layers

| Lane E batch | Files |
|---|---:|
| `kit-13` | 3 |
| `kit-14` | 10 |
| `kit-15` | 6 |
| `kit-16` | 11 |
| `kit-17` | 13 |
| `kit-18` | 3 |
| `kit-19` | 24 |
| `kit-21` | 7 |
| **Total** | **77** |

The [staged inventory](kit-audit-2-inventory.tsv) includes all 51 PDFs and 26 Markdown files. PDFium read nonempty text from 2,169 of 2,187 pages. Every PDF had a readable portion. The historical arithmetic PDF had text on 341 of 346 pages and the 1912 shoe-repair book on 74 of 82. The regulatory excerpts contain embedded word-break characters. Measured coverage is for the extracted text layer.

The 2,195 available text units produced 41 quantity and first-aid readings and 198 medication-linked readings. Against 145 installed references, the screen emitted two quantity leads and zero strict dose leads. Both automated pairs were rejected after original-source review. UGA’s outage keep/discard threshold was compared with USDA’s normal freezer operating target. CVM PDF p. 97 concerns animal hemorrhage, while the WHO–ICRC BEC p. 170 comparator concerns human care. The ranked findings came from direct source review.

## Reproduction and validation

```powershell
$kit = 'C:/Users/ccie5/StudioProjects/Bastion/tools/kit'
$laneE = 'C:/Users/ccie5/StudioProjects/Bastion-chatgpt5/tools/kit/incoming/2026-11-28'
$claude = 'C:/Users/ccie5/StudioProjects/Bastion/tools/kit/incoming/2026-11-28'
$python = 'C:/Users/ccie5/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
& $python -B tools/safety-audit/staged_sweep.py $kit $laneE $claude --lane-e-batches kit-13 kit-14 kit-15 kit-16 kit-17 kit-18 kit-19 kit-21
$env:BASTION_AUDIT_KIT = $kit
& $python -IB -m unittest discover -s tools/safety-audit
```

- **Compile and run tested.** The staged scanner ran over the eight named folders with zero missing batches.
- **Correctness tested.** A separate source walk matched all 77 paths and SHA-256 digests. The priority excerpts and newer peers were checked locally. All 67 tests passed, including both recall gates and explicit staged-folder selection.
- **Untested.** Image-only page contents and live app retrieval. The medication and quantity screens depend on the selectors and recognizable conditions.

Changed files are the staged batch-selection option and its test, the inventory and this report.
