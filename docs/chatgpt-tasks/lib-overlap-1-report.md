# lib-overlap-1

The overlap tooling and conflict locators are ready for the library pipeline. The production map and acceptance run are waiting for the accepted section corpus, the new source register and NPU embeddings. The current register matches 239 of the 1,166 planned PDF identities by filename and SHA-256. The accepted sections and issuer-status input were unavailable at this checkpoint.

The operator runs `embed` with the pinned BGE-small EN v1.5 NPU path already used by the retrieval mirror. SQLite checkpoints each completed section ID and model revision. `map` requires shared terms and a cosine floor, then uses groups whose members all link to each other. Pairs sharing a document or exact PDF digest do not create cross-source links. The floor of 0.83 is an uncalibrated starting value. Conflict locators are used only for audit.

A current-guidance label requires matching registered audience and explicit section subject and setting. Class then edition applies where comparable. If two current class 1 sources remain, the links stay neutral. Clinical guidance due for review cannot win on class alone. Medical older-guidance candidates go to the review list and keep neutral links. Historic sources retain their label. An only-source result means the accepted map found no equivalent passage under its matching thresholds.

## Conflict audit

The checked branch has 46 nonempty notes. Six explicitly state no disagreement. The other 40 cards have 54 marked comparisons, including two within one PDF. These are passage checks for the located issues, with 108 anchor strings verified against original source text or its local extract. The method's historical inventory of 33 is a different count. Notes with several independent claims can need more cases. A card note hash change requires the fixture to be reviewed again.

The PDFium preview had 944 sections from 22 PDFs. Docling had 180 from five PDFs. Neither preview contains both sources for any of the 52 cross-source cases. The within-document cases require a separate check. No grouping rate can be inferred from these previews.

The table records every preview miss. Each pair is PDFium / Docling. "Absent" counts missing source PDFs. The exact source filenames and digests for each side are in `tools/library/overlap-conflicts.json`.

| Card | Comparison and missing sources |
| --- | --- |
| `altitude-illness-treatment` | hydration (2 absent / 2 absent) · mild-ams-descent (2 absent / 2 absent) |
| `altitude-sickness-recognition` | altitude-threshold (2 absent / 2 absent) · early-hape (2 absent / 2 absent) |
| `anaphylaxis-recognition-treatment` | position (1 absent / 2 absent) · repeat-interval (1 absent / 2 absent) |
| `animal-bite-first-aid` | rabies-observation (2 absent / 2 absent) · who-handles-animal (1 absent / 1 absent) |
| `bleeding-severe-limb` | tourniquet-threshold (1 absent / 2 absent) · tourniquet-release (1 absent / 2 absent) |
| `burn-first-aid` | dressing (1 absent / 2 absent) · palm-versus-hand (2 absent / 2 absent) |
| `choking-adult` | when-to-act (1 absent / 2 absent) · sequence (1 absent / 2 absent) |
| `cpr-adult` | compression-ratio (2 absent / 2 absent) |
| `dehydration-signs` | thirst-as-guide (2 absent / 2 absent) |
| `diarrhea-field-care` | ors-composition (2 absent / 2 absent) |
| `drowning-rescue-care` | stop-criterion (2 absent / 2 absent) |
| `edibility-test` | plant-identification (within PDF / within PDF) |
| `emergency-food-supply` | cold-holding (1 absent / 1 absent) |
| `eye-injury-first-aid` | eye-protection (2 absent / 2 absent) |
| `fallout-shelter-basics` | shelter-duration (2 absent / 2 absent) |
| `find-direction-sun-shadow` | tropics-qualification (2 absent / 2 absent) |
| `find-north-star` | other-celestial-guides (2 absent / 2 absent) |
| `fracture-splinting` | repositioning (2 absent / 2 absent) |
| `frostbite-treatment` | field-thawing (1 absent / 1 absent) · temperature-range (1 absent / 1 absent) |
| `go-kit-contents` | water-quantities (1 absent / 1 absent) |
| `heat-exhaustion-treatment` | evacuation-time (2 absent / 2 absent) · hydration-quantity (2 absent / 2 absent) |
| `heat-stroke-signs-treatment` | giving-drinks (2 absent / 2 absent) · sweating-sign (1 absent / 1 absent) |
| `hypothermia-signs` | temperature-threshold (1 absent / 1 absent) |
| `hypothermia-treatment` | field-external-heat (1 absent / 1 absent) |
| `latrine-cat-hole` | water-setback (1 absent / 1 absent) · food-setback (within PDF / within PDF) |
| `lost-what-to-do` | stay-or-move (2 absent / 2 absent) |
| `nuclear-detonation-first-actions` | stay-inside-duration (2 absent / 2 absent) |
| `oral-rehydration-solution` | water-volume (2 absent / 2 absent) |
| `potassium-iodide-radiation` | timing (2 absent / 2 absent) · thyroid-disease (2 absent / 2 absent) |
| `river-crossing` | moving-water (2 absent / 2 absent) · cold-shock-duration (1 absent / 1 absent) |
| `shelter-site-selection` | rock-shelter (2 absent / 2 absent) |
| `shock-recognition-treatment` | food-and-drink (2 absent / 2 absent) |
| `snakebite-do-not` | bandaging (2 absent / 2 absent) |
| `snakebite-first-aid` | bandaging (2 absent / 2 absent) · identifying-bite (2 absent / 2 absent) |
| `snow-cave` | avalanche-location (2 absent / 2 absent) |
| `sucking-chest-wound` | breathing-worse (1 absent / 2 absent) |
| `water-bleach-dose` | bleach-concentration (1 absent / 1 absent) |
| `water-boil-time` | altitude-threshold (1 absent / 1 absent) |
| `water-storage-emergency` | amount (1 absent / 1 absent) |
| `wound-cleaning` | object-removal (2 absent / 2 absent) |

## NPU handoff

From the checkout containing the accepted and scoped v0 sections and updated register, run the first command with the NPU worker Python. It resumes an existing vector database. Run the second command when the embeddings and issuer-status inputs are available.

```powershell
# queue: NPU
tools/.venv-npu/Scripts/python.exe -I -B tools/library/overlap.py embed --sections tools/library/out/sections.jsonl --vectors tools/library/out/overlap-vectors.db --model tools/kit/pc-eval/matcher/bge-small-en-v1.5-5c38ec7
tools/.venv-npu/Scripts/python.exe -I -B tools/library/overlap.py map --sections tools/library/out/sections.jsonl --vectors tools/library/out/overlap-vectors.db --cards tools/knowledge/cards --plan tools/kit/phone-plan.json --register tools/kit/sources.json --issuer docs/kb-research/library/issuer-status.json --as-of 2026-12-04 --output tools/library/out/overlap.json
```

Tested on the PC. Seven regression tests passed. A synthetic smoke test exercised vector normalization, checkpoint resume and the map CLI through a successful comparison. Both real parser previews ran as availability audits. The full NPU workload and overlap labels on the accepted corpus remain unverified.
