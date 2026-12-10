# Lane B report — library-coverage-map-1

## Deliverables

- [Coverage map](../kb-research/coverage-map/coverage-map-1.json) inventories the existing library payload and maps the 40 domains and levels 0–8 to source evidence. It records the evidence label, locator where available, tier, assigned levels and coverage call. It also contains the ranked gaps and offline source leads.
- [Summary](../kb-research/coverage-map/coverage-map-1.md) gives the storage figures and the first gaps for the five field priorities.
- [Generator](../kb-research/coverage-map/coverage_map.py), [topic review](../kb-research/coverage-map/topic-review.json) and [tests](../kb-research/coverage-map/test_coverage_map.py) reproduce the map with Python 3.12 and the standard library.

The map follows the project's existing content-inventory method of checking topic labels against the material held on disk. The generator uses the kit manifest, source registers, document titles and available outlines, web-capture seed titles, and the existing read-only SQLite ZIM title index. The topic review supplies aliases and infrastructure estimates. A dedicated title or usable heading from an OWN, OFFICIAL or REFERENCE holding supports a covered call. A title in a ZIM, an inferred heading, or a match to only part of a compound subtopic supports a thin call. The ranking puts immediate field uses first within survival, medicine, water, food and power.

## Results and verification

| Result | Verification |
| --- | --- |
| Python syntax | **Tested.** Python 3.12.10 compiled the generator and test source in memory. |
| Generator run | **Tested.** Two independent runs against the shared kit each produced the JSON and Markdown. Both pairs matched the delivered files byte for byte. The JSON SHA-256 is `1c42c3b615d38125aafa984f4cdd6803d09538d66bc421a798f6c2c6f13744e9`. |
| Coverage logic | **Tested.** Four unit tests passed. The fixture exercises direct document coverage, partial aliases, ZIM-title-only evidence, missing evidence, and exclusion of titles from absent archives. Other tests check domain aggregation, tier eligibility and representative Android tier rules. |
| Goal and evidence integrity | **Tested.** An independent Python check compared every subtopic with the goal, checked tiers and inventory references, verified all gap ranks and the two-candidate limit, and inspected the restriction on domain 31. The run found 181 covered, 708 thin and 198 missing subtopics out of 1,087. Four gaps had one candidate each in the local reviewed registers. |
| Phone field subset | **Tested by stat and sum.** 108 files total 9,249,581,449 bytes (9.25 GB). The scenario selects specialist ZIMs and up to two direct documents per field subtopic from the existing phone plan. Each path contributes once. |
| Full base-station library payload | **Tested by stat and sum.** 2,319 files total 142,132,939,760 bytes (142.13 GB). The current inventory includes retained archive datasets and superseded copies. It excludes external map packs, apps, models, speech, work files and index overhead. |
| Existing phone plan | **Tested on the PC by path and size.** 2,026 of 2,132 listed items matched local inventory for 119,466,160,915 bytes (119.47 GB). Actual phone storage and provisioning were **not tested**. |

Run from the repository root.

```powershell
$coverageKit = Join-Path $HOME 'StudioProjects/Bastion/tools/kit'
python -I -B docs/kb-research/coverage-map/test_coverage_map.py -v
python -I -B docs/kb-research/coverage-map/coverage_map.py --kit $coverageKit
```

## Limits

- **Not tested.** Full topic depth, currency and field suitability were outside this inventory pass. The SQLite title index represents 19 of the 144 held ZIM files and retains one archive per normalized title. Other ZIM evidence comes from available metadata. Unscanned content may cover some gaps. Empty level assignments mean the evidence did not establish an infrastructure level. The level estimates and priority order are Lane B judgments for review.
- **Not tested.** Candidate URLs, editions and redistribution terms were carried from the local reviewed source registers. The earlier checks were not repeated online. The four candidates need review for title scope, terms and any third-party material before accession. Other gaps had no additional locally documented share-cleared lead. Domain 31 was evaluated only as history and reference.
- **Not tested.** Applied Android builds, app launch and field use were outside Lane B scope.
