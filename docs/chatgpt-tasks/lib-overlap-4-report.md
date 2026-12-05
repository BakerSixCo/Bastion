# Library overlap review 4

The edition comparison now rejects review, effective or operation dates, and unchanged printings. A single volume's date cannot stand for a multi-volume entry with a conflicting printed date. The SHA-256 evidence record identifies the substantive Rocks and Minerals revision (Claude 12-05: the Wood-Frame record, which set the date to null, was removed; the printed-date rule gives the file's real date, 1955-02). Missing evidence, including a null `editionPrinted`, leaves the edition undated. The source register stays intact.

The five-year window starts from the earliest day an edition could have been issued. On 2026-12-05, `2021`, `2021-12` and `2021-12-04` are due. `2021-12-05` is still within the window.

## Printed date audit

I checked all 75 `edition-printed-differs` entries for an absolute difference of more than ten calendar years between the registered year and the previous parser's result. Twelve qualified. I checked each cited page against the PDF identified by the register SHA-256. Seven differences still exceed ten years after the fix. Page numbers below start at the first PDF page.

| Source | Registered → previous parser | Printed evidence and disposition |
|---|---|---|
| Wood-Frame House Construction | 1989 → 1955-02 | P. 2, “Agriculture Handbook No. 73, February 1955.” The title page credits L. O. Anderson and O. C. Heyer. This PDF is the 1955 handbook, a different edition from the 1989 catalog entry. The 1989 edition remains unverified; the file is dated 1955-02 for comparison (Claude 12-05: a null record had wiped this date). |
| Defra goat welfare code | 2023 → 1989-09-01 | P. 2, “The Code came into operation on 1 September 1989.” This dates operation. The PDF supplied no issue or revision date I could verify. Undated. |
| The Container Tree Nursery Manual, volumes 1–7 | 1989 → 2010-03 | Pp. 1 and 3 say “Volume Seven.” “March 2010” on p. 3 belongs to that volume. The phone plan points to this one PDF under the set title. The set has no comparison date. |
| Wild Side of the Menu No. 2 | 2003 → 2022-08 | P. 1, “FN125 (Reviewed Aug. 2022).” This dates review. The PDF supplied no issue or revision date I could verify. Undated. |
| Irrigation Principles and Practices | 1982 → 1969-01 | P. 4, “January 1969,” the contractual preparation imprint. P. 3 lists September 1982 under “Reprint R75.” January 1969 is the supported issue and stays. |
| Orchard Management | 1982 → 1969-06 | P. 4, “June 1969,” the contractual preparation imprint, followed by a series of reprint dates ending in September 1982. June 1969 is the supported issue and stays. |
| Sandbagging Techniques / Flood Fight Handbook | 2004 → 2022 | P. 1, “2022 Edition,” on the Flood Fight Handbook cover. Correct for the handbook in these bytes. |
| Rocks and Minerals of Pennsylvania | 2023 → 2004-05 | P. 4, “Fourth Edition, May 2004” is the fourth edition's initial issue. “Third Printing, Revised, April 2013” establishes a later revision. “Seventh Printing, December 2023” dates the printing. Use April 2013. |
| Guideline for Disinfection and Sterilization in Healthcare Facilities | 2008 → 2024-06 | P. 1, “Update: June 2024,” with the actual revised text marked on PDF p. 71. June 2024 is a content revision and stays. |
| ICRC War Surgery, vol. 1 | 2022 → 2010-05 | P. 3, “© ICRC, May 2010,” is the publisher's date for this volume. Correct for these bytes. |
| Ponds — Planning, Design, Construction | 1982 → 1997-11 | P. 11, “Issued June 1982” and “Revised November 1997.” November 1997 is the revision and stays. |
| OSHA Laboratory Safety Guidance | 2026 → 2011 | P. 1, “OSHA 3404-11R 2011,” is the cover imprint. The issue year 2011 stays. |

The off-phone nursery parts provide separate volume evidence. Volume 7's p. 2 lists vol. 1 as 1995, vol. 2 as 1990, vol. 3 as 1992, and vol. 4 as 1989. It lists vols. 5 and 6 as 1990 and 1999, respectively. Their own PDFs disagree. Part 17 p. 2 gives 1989 in vol. 5's citation, and part 20 p. 2 gives 1998 in vol. 6's citation. Those two volumes need independent issue confirmation before assigning a date. The overlap comparison can date a separately identified volume such as vol. 7 to its own imprint.

## Medical register audit

Same phone plan, register, conflict notes, and reference date (2026-12-05) before and after. Coverage was 1,839 of 1,879 phone PDFs with 41 resolved conflict references. Among 351 distinct medical PDFs, the 189 undated files in both runs split into 181 with neither a registered edition nor a printed one, five with only an unflagged ordinal edition, and three flagged with an ordinal as their only printed edition evidence. The flagged catalog years do not resolve that ambiguity.

Each area shows **undated / due / within window**. “Due” in this table counts dated PDFs only. A PDF may appear in more than one area.

| Area | Before | After |
|---|---:|---:|
| Altitude illness | 11 / 1 / 3 | 11 / 1 / 3 |
| Burns | 1 / 2 / 2 | 1 / 2 / 2 |
| Caregiving | 0 / 1 / 1 | 0 / 1 / 1 |
| CBRN medical | 77 / 6 / 8 | 77 / 6 / 8 |
| Cold injury | 13 / 2 / 6 | 13 / 2 / 6 |
| Drowning | 2 / 1 / 1 | 2 / 1 / 1 |
| Envenomation | 4 / 0 / 3 | 4 / 0 / 3 |
| Eye injury | 1 / 2 / 1 | 1 / 2 / 1 |
| First aid | 0 / 6 / 5 | 0 / 6 / 5 |
| Heat illness | 15 / 1 / 5 | 15 / 1 / 5 |
| Infection | 44 / 25 / 38 | 44 / 27 / 36 |
| Medicines | 9 / 16 / 9 | 9 / 17 / 8 |
| Obstetrics | 1 / 6 / 7 | 1 / 6 / 7 |
| Trauma care | 32 / 16 / 15 | 32 / 18 / 13 |
| Triage | 5 / 1 / 0 | 5 / 1 / 0 |
| Wound care | 4 / 2 / 5 | 4 / 3 / 4 |
| Distinct PDFs | **189 / 73 / 89** | **189 / 78 / 84** |

Five year-only 2021 PDFs become due. They are *Anesthesia for Trauma Patients*, *Pain, Anxiety and Delirium*, the *Green Book* introduction, *Sexually Transmitted Infections Treatment Guidelines*, and *War Wounds – Wound Debridement and Irrigation*. The clinician wound-care audience-only projection changes from a tie to *Invasive Fungal Infection in War Wounds (2023)*. The other 40 audience projections agree across both runs. No register entry provides a medical audience-and-setting scope for a nomination.

## Verification

- Compile tested under `python -I -B` using `compile()` for both changed Python files.
- Run and correctness tested under `python -I -B` with `tools/library/test_overlap.py` (7 tests) and `tools/library/test_overlap_register.py` (15 tests). Regressions cover issue versus review/operation/printing, revision, SHA-bound date evidence, bundle versus single-volume identity, null evidence, and the year/month/day cutoff.
- Register run and correctness checked against the base branch and this change with the same inputs and the following CLI. The PDF evidence above checks dates and file identity. The corpus embedding and map were outside this register audit.

```powershell
python -I -B tools/library/overlap.py register --plan ../Bastion/tools/kit/phone-plan.json --register tools/kit/sources.json --cards tools/knowledge/cards --as-of 2026-12-05 --output $env:TEMP/lib-overlap-4-register.json
```
