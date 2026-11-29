# Whole-kit safety sweep

Manifest baseline `d17c294` lists 301 references and matches the parsed local inventory. Unit commits follow case-insensitive alphabetical order by manifest path. The [paste-ready candidate list](safety-sweep-all-blocks.json) is evidence for owner review.

**Progress** 301 of 301 entries inventoried, including 248 text-screened in scope. The 108 candidate entries span 102 sources, 190 physical pages and 22 text line ranges.

## Highest-priority findings so far

1. **Cold injury infusion figure.** TB MED 508 p. 126 prints an inconsistent dose-time dimension and unlabeled example rates that reproduce as maximum-rate examples. The paired storage temperatures on the same page differ.
2. **Confirmed Michigan printed medication units.** MI-MEDIC p. 27 gives an adult ketamine concentration-scale discrepancy of 1,000-fold. The same file pp. 8 and 12 have independent pediatric mass/volume and unit defects.
3. **Unconditional cold-weather CPR.** The installed NWS cold article's line 62 links CPR to unconsciousness alone. Its saved official HTML has the same sentence, and the installed clinical references retain circulation and breathing assessment.
4. **Printed antibiotic dose scale.** JTS Infection Prevention (2026) p. 20 uses mg in the adult brain-injury row, while the installed same-indication JTS TBI comparator uses grams, a 1,000-fold discrepancy.
5. **Initial positive airway pressure unit.** JTS Airway Management (2026) p. 20 prints 5 mmHg for the same initial BVM setting specified as 5 cm H₂O on p. 12. The values differ by about 36%. The candidate targets the appendix.
6. **Animal survival used to stop human care.** CVM p. 272 generalizes a human rabies vaccination stopping rule across animals. Installed public-health references require case-specific assessment.
7. **Historic technician CPR.** Navy NEETS 19 (1998), pp. 14–15, retains both older standalone resuscitation ratios. The same manual has older high-voltage, shock and exertional heatstroke scope.
8. **Retained obsolete CPR.** The delivered HHS ship medicine trim still includes physical p. 246, a separate old adult CPR checklist. The prior approved trim removed the checklist at original p. 265.
9. **Historic infant and bleeding guidance.** ORNL *Nuclear War Survival Skills* pp. 113 and 119 retain scheduled tourniquet release and a single older infant potassium-iodide amount across current pediatric age bands.
10. **Emergency insulin.** The FDA emergency sheet's fixed 70/30 component split follows a list that also includes 75/25. Its generic diluted-insulin limit omits shorter product-specific stability conditions.
11. **Life-threatening first aid.** Army ATP 4-02.11 pp. 83–84 and 95 differ from current matched unresponsive choking and pediatric CPR guidance. Army Survival's ingestion, snakebite and heatstroke passages materially change the initial response.
12. **Heat and cold conditions.** Army ATP 4-02.11 pp. 190–191 need the exercise-associated hyponatremia and refreezing qualifiers in the specialist manuals. FM 7-22 p. 86 and TB MED 508 p. 54 contain incompatible paired values.
13. **Emergency water and generator safety.** Army TC 4-02.3 pp. 34–35 and Army sanitation ATP p. 57 have a stock concentration error and table context issue. Army TM 3-34.46 has enclosed-generator wording scoped to engineered military installations.  TB MED 577 and ATP 4-25.12 overstate disinfectant coverage if their passages are used as standalone advice. TB MED 593's reverse-osmosis glossary overstates source suitability.
14. **Age and setting.** Two radiological iodide tables omit an adolescent weight condition. The chemical casualty appendix's ethylene glycol passage needs clinician selection and professional-direction conditions.

## Coverage and verification

- **Inventory tested.** All 301 original file digests match the pinned baseline. The coverage tables mark 248 sources as text-screened in scope and 53 as metadata only for manual review.
- **Comparison run tested offline.** The retained coverage rows contain 803 quantity and first-aid readings and 3558 medication-linked readings. Numeric matches include catalogue, process and other contextual readings. Manual checks distinguish printed hazards, extraction defects, different clinical settings and unresolved comparators.
- **Candidate locators tested.** Verified all candidate file names, physical page or inclusive line bounds, unique locators by file and the ordering of all 301 entries. Pages in the HHS kit trim use physical delivered positions.
- **Python unit tests.** The final scoped rerun had 81 passing tests and four live-kit fixtures skipped. An [earlier approved offline run](kit-audit-4-report.md) records all 85 passing, including both recall cases. Current scope protects the gated reference bodies. App import and device retrieval were not run.

## Units

| Unit | Manifest entries | Evidence |
| --- | ---: | --- |
| 01 | 1–15 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-01.md) |
| 02 | 16–30 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-02.md) |
| 03 | 31–45 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-03.md) |
| 04 | 46–60 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-04.md) |
| 05 | 61–75 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-05.md) |
| 06 | 76–90 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-06.md) |
| 07 | 91–105 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-07.md) |
| 08 | 106–120 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-08.md) |
| 09 | 121–135 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-09.md) |
| 10 | 136–150 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-10.md) |
| 11 | 151–165 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-11.md) |
| 12 | 166–180 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-12.md) |
| 13 | 181–195 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-13.md) |
| 14 | 196–210 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-14.md) |
| 15 | 211–225 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-15.md) |
| 16 | 226–240 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-16.md) |
| 17 | 241–255 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-17.md) |
| 18 | 256–270 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-18.md) |
| 19 | 271–285 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-19.md) |
| 20 | 286–300 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-20.md) |
| 21 | 301–301 | [Original-page evidence and per-file coverage](safety-sweep-all/unit-21.md) |
