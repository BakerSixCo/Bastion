# Safety audit of Lane E replacement-sources batch 17

The staged FDA Anascorp record matches its intake pin. It verifies the identity and U.S. indication of one product. The comparison leaves the earlier hold on a different regional antivenom and the separate table-extraction issue open.

| Review point | Staged evidence | Installed comparison and disposition |
| --- | --- | --- |
| **U.S. product identity and indication.** | FDA Center for Biologics Evaluation and Research, Anascorp. Content current March 2, 2018, HTML metadata dated May 26, 2022. Staged lines 13–19 identify STN 125335, the named equine Centruroides product, and its indication for clinical signs of scorpion envenomation. | Installed JTS *Spider and Scorpion Envenomation* (July 2026), physical pp. 7–8 and 16–17, distinguishes clinical risk, regional products and escalation. JTS pp. 7–10 separately discuss observed younger-child risk, nonverbal presentation and clinician severity grading. The stage supports the named U.S. identity and indication. It does not provide an age-specific rule, a regional interchangeability claim or approval for treating an unknown exposure. |
| **Earlier JTS table hold.** | The excerpt links to FDA-hosted prescribing information at line 22. The prescribing document itself is outside this stage. The selected approval fields supply no preparation, dilution or treatment protocol. | [Whole-kit unit 06](safety-sweep-all/unit-06.md) flags a separate Israel antivenom entry on JTS p. 17 and a cross-column extraction issue on p. 16. The FDA Anascorp record cannot establish the intended formulation or concentration for the different product, or repair the p. 16 layout. Both earlier holds remain. The record also does not settle the separate JTS pediatric reaction-management concern. |

## Verification

- **Compile.** No new code to compile.
- **Run tested.** The 1,062-byte staged SHA-256 matched the intake manifest, report and local review copy. The FDA HTML matched its frozen hash. Six source lines matched, and the prescribing record identifier was verified against the original hyperlink offline.
- **Comparator run.** The inherited quantity, first-aid and dose scan used 234 full-scope installed texts from 301 catalog entries and found no strict stage leads. The product and regional distinctions were checked directly. Python tests passed 81 cases with four live-kit skips.
- **Correctness checked.** Verified the stated source dates, product fields and named JTS physical-page contexts. The audit did not test treatment, app ingestion or device retrieval.
