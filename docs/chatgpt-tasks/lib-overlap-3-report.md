# lib-overlap-3

The date comparison now preserves the precision of `YYYY`, `YYYY-MM` and `YYYY-MM-DD`. Month-only evidence spans the actual calendar month. If the register flags an edition mismatch, the comparison uses an unambiguous date from the quoted `editionPrinted` field. An ordinal edition or a range with several possible edition years remains undated. The documented content date for a verified reprint takes precedence by SHA-256. Those two dates and their source evidence are in `tools/library/overlap-content-dates.json`.

Printed evidence dates *Inhalation Injury and Toxic Industrial Chemical Exposure* to **25 July 2016** and the flagged ICRC *War Surgery* volume to **May 2010**. The audit can now date 49 of the 75 flagged entries in the register.

## Medical date eligibility

The same 351 distinct matched medical PDFs were evaluated before and after the change as of 5 December 2026. A partial date counts as more than five years old when its latest possible day precedes the cutoff. The date counts are independent of the historic and explicit outdating rules.

| Date status | Previous | Revised |
| --- | ---: | ---: |
| Missing or unparseable | 203 | 189 |
| More than five years old | 66 | 73 |
| Within the date cutoff | 82 | 89 |

## Audience-only comparison

The register has no setting field, so the scoped comparison still yields zero current labels. The lay caregiving bucket now has a single candidate, **`VA-Caregiver-Safe-Transfer-Tip-Sheet-2024.pdf`**, class 1, with a January 2024 edition. These are candidate counts for review. Counts are per area and can include a PDF in several areas.

| Area | PDFs | No audience | Single candidates | Neutral ties | No eligible candidate |
| --- | ---: | ---: | ---: | ---: | ---: |
| altitude-illness | 15 | 0 | 1 | 1 | 0 |
| burns | 5 | 0 | 2 | 0 | 0 |
| caregiving | 2 | 0 | 1 | 0 | 0 |
| cbrn-medical | 91 | 0 | 1 | 1 | 2 |
| cold-injury | 21 | 0 | 1 | 1 | 1 |
| drowning | 4 | 0 | 1 | 0 | 1 |
| envenomation | 7 | 0 | 1 | 1 | 1 |
| eye-injury | 4 | 0 | 1 | 0 | 1 |
| first-aid | 11 | 0 | 0 | 1 | 1 |
| heat-illness | 21 | 0 | 2 | 0 | 1 |
| infection | 107 | 0 | 2 | 1 | 1 |
| medicines | 34 | 0 | 1 | 1 | 2 |
| obstetrics | 14 | 0 | 2 | 1 | 0 |
| trauma-care | 63 | 0 | 0 | 2 | 1 |
| triage | 6 | 0 | 0 | 0 | 1 |
| wound-care | 11 | 0 | 1 | 1 | 0 |


## Verification

Both test files ran directly under `python -I -B`, with 17 tests passed. The isolated register audit matched 1,839 of 1,879 planned PDFs and resolved all tracked conflict references. This unit did not run embeddings or generate a production overlap map.

```powershell
python -I -B tools/library/test_overlap.py
python -I -B tools/library/test_overlap_register.py
python -I -B tools/library/overlap.py register --plan tools/kit/phone-plan.json --register tools/kit/sources.json --cards tools/knowledge/cards --as-of 2026-12-05 --output tools/library/out/overlap-register-audit.json
```
