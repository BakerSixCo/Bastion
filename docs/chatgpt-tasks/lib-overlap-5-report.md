# Library overlap review 5

## Register corrections

**Tested on the PC.** I matched each changed register entry to the phone-plan SHA-256, hashed the PDF, and checked the quoted text on the cited PDF page with PDFium from the read-only Docling environment. Page numbers start at the first page of the file.

| Register entry | PDF evidence | Correction |
|---|---|---|
| Wood-Frame House Construction | P. 2, “Agriculture Handbook No. 73, February 1955” | Edition `1955-02`. |
| The Container Tree Nursery Manual | Part 25, p. 1, “The Container Tree Nursery Manual • Volume Seven,” “Seedling Processing,” and “Storage, and Outplanting.” P. 3, “March 2010.” | Title names Volume Seven and its subtitle. Edition `2010-03`. The phone-plan SHA-256 matched part 25 in the split collection. |
| Flood Fight Handbook | P. 1, “Flood Fight Handbook” and “2022 Edition” | Handbook title and edition `2022`. |
| Rocks and Minerals of Pennsylvania | P. 4, “Third Printing, Revised, April 2013” and “Seventh Printing, December 2023” | `editionPrinted` shows the April 2013 revision. The register still flags the discrepancy with the catalog's 2023 printing date, so the printed-date rule supplies `2013-04`. The SHA-256 override is removed. |
| Guidelines for the management of snakebites | P. 1, “2nd Edition.” P. 5, “© World Health Organization 2016.” | Cleared the mismatch flag and cited the dated imprint. The registered year `2016` counts. |
| Pediatric Surgery and Medicine for Hostile Environments | P. 2, “Second Edition.” P. 5, “2016.” | Cleared the mismatch flag and cited the dated imprint. The registered year `2016` counts. |
| Basic laboratory procedures in clinical bacteriology | P. 1, “2nd edition.” P. 6, “© World Health Organization 2003.” | Cleared the mismatch flag and cited the dated imprint. The registered year `2003` counts. |

The register's `file` values serve as lookup keys for the existing phone-plan paths. The library pack takes its display title and printed edition from the corrected register metadata.

## Before and after

**Tested on the PC** with the register-only CLI on the clean task branch and on the revised files, both as of 2026-12-10. The task branch was one commit behind the fetched ref, whose sole delta was an unrelated task-file edit. The same phone plan and cards yielded 1,839 of 1,879 matched PDFs and 41 resolved conflict references in both runs.

Date counts are **undated / dated and due / within the five-year window**. Nomination counts are **single nominee / tie / undated peer / no eligible source** across the audience-only projections. Both runs produced zero nominations from recorded audience-and-setting scopes.

| Medical area | Dates before | Dates after | Nominations before | Nominations after |
|---|---:|---:|---:|---:|
| Altitude illness | 11 / 1 / 3 | 11 / 1 / 3 | 1 / 1 / 0 / 0 | 0 / 1 / 1 / 0 |
| Burns | 1 / 2 / 2 | 1 / 2 / 2 | 2 / 0 / 0 / 0 | 1 / 0 / 1 / 0 |
| Caregiving | 0 / 1 / 1 | 0 / 1 / 1 | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 |
| CBRN medical | 77 / 6 / 8 | 77 / 6 / 8 | 1 / 1 / 0 / 2 | 1 / 0 / 1 / 2 |
| Cold injury | 13 / 2 / 6 | 13 / 2 / 6 | 1 / 1 / 0 / 1 | 1 / 0 / 1 / 1 |
| Drowning | 2 / 1 / 1 | 2 / 1 / 1 | 1 / 0 / 0 / 1 | 0 / 0 / 1 / 1 |
| Envenomation | 4 / 0 / 3 | 3 / 1 / 3 | 1 / 1 / 0 / 1 | 1 / 1 / 0 / 1 |
| Eye injury | 1 / 2 / 1 | 1 / 2 / 1 | 1 / 0 / 0 / 1 | 1 / 0 / 0 / 1 |
| First aid | 0 / 6 / 5 | 0 / 6 / 5 | 0 / 1 / 0 / 1 | 0 / 1 / 0 / 1 |
| Heat illness | 15 / 1 / 5 | 15 / 1 / 5 | 2 / 0 / 0 / 1 | 1 / 0 / 1 / 1 |
| Infection | 44 / 27 / 36 | 43 / 28 / 36 | 2 / 1 / 0 / 1 | 1 / 0 / 2 / 1 |
| Medicines | 9 / 17 / 8 | 9 / 17 / 8 | 1 / 1 / 0 / 2 | 1 / 0 / 1 / 2 |
| Obstetrics | 1 / 6 / 7 | 1 / 6 / 7 | 2 / 1 / 0 / 0 | 1 / 1 / 1 / 0 |
| Trauma care | 32 / 18 / 13 | 31 / 19 / 13 | 0 / 2 / 0 / 1 | 0 / 1 / 1 / 1 |
| Triage | 5 / 1 / 0 | 5 / 1 / 0 | 0 / 0 / 0 / 1 | 0 / 0 / 0 / 1 |
| Wound care | 4 / 3 / 4 | 4 / 3 / 4 | 2 / 0 / 0 / 0 | 1 / 0 / 1 / 0 |
| Total | **189 / 78 / 84** | **186 / 81 / 84** | **18 / 10 / 0 / 13** | **11 / 5 / 12 / 13** |

The dates total counts 351 distinct PDFs. The area rows can count a PDF in several areas. All three restored medical dates fall outside the five-year window.

Each of the following nominations now has a null candidate and the reason `undated_peer`. The audit uses this reason when an undated source shares the best eligible authority class in the comparison. A filename date alone supplies no edition evidence.

| Area and audience | Before |
|---|---|
| Altitude illness, clinician | JTS Altitude Emergencies, March 2024 |
| Burns, clinician | Burn Care (2025) |
| Drowning, trained | JTS Drowning Management, March 2025 |
| Heat illness, clinician | Clinical Practice Guideline for the Prevention, Diagnosis, and… (2024) |
| Infection, trained | Malaria control in emergencies – field manual (2025) |
| Obstetrics, lay | VA/DoD pregnancy guideline Purplebook, January 2024 |
| Wound care, clinician | Invasive Fungal Infection in War Wounds (2023) |

The clinician wound-care bucket includes the undated class-1 VA/DoD pressure injury prevention guideline and pocket card, both with `20261020` in their filenames. Five previous clinician ties also report `undated_peer` now, in CBRN medical, cold injury, infection, medicines, and trauma care. The other 29 audience buckets gave identical results.

## Files and verification

- `tools/kit/sources.json` corrects the seven source records.
- `tools/library/overlap.py` reports `undated_peer` when a current nomination cannot be resolved against a same-class undated source.
- `tools/library/overlap-content-dates.json` removes the redundant Rocks and Minerals record.
- `tools/library/test_overlap_register.py` covers the corrected entries, the nomination rule, and every remaining content-dates record. It checks calendar validity at the recorded precision or a reason for a null date, nonempty evidence, positive PDF page numbers, and SHA-256 binding.

**Compile tested.** Both edited Python files passed `compile()` under `python -I -B`.

**Run and correctness tested.** The overlap suite passed 7 tests, the register suite passed 17, the pack suite passed 4, and the kit suite passed 10 with 1 skip. The skipped kit test requires local PDFs and `pdftotext`. The targeted PDFium check verified all seven changed citations against the original files. `git diff --check` passed.

```powershell
python -I -B tools/library/test_overlap.py
python -I -B tools/library/test_overlap_register.py
python -I -B -c "import runpy, sys; sys.path.insert(0, 'tools/library'); runpy.run_path('tools/library/test_pack.py', run_name='__main__')"
python -I -B tools/kit/test_kit.py
python -I -B tools/library/overlap.py register --plan ../Bastion/tools/kit/phone-plan.json --register tools/kit/sources.json --cards tools/knowledge/cards --as-of 2026-12-10 --output $env:TEMP/lib-overlap-5-register.json
```

**Not tested.** Full section embeddings, production overlap-map generation, and display on Android. The VA/DoD guideline and pocket card still need page evidence in the register before their dates can enter this comparison.
