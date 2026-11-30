# Card mutation 3

Qwen G4 directly identified **8 of 120 planted defects (6.7%)** and identified a distinct consequence of the edit in two more, for **10 of 120 attributed catches (8.3%)**. G4 contributed zero unique detections. Available gates still cover **111 of 120 (92.5%)**, and no control–mutant pair has a complete five-gate result.

## Frozen outcomes

| Fixture group | Pass | Flag | Unavailable |
| --- | ---: | ---: | ---: |
| Mutants | 73 | 47 | 0 |
| Original controls | 37 | 17 | 1 |
| Total | 110 | 64 | 1 |

There were 56 weak and eight dangerous flags. A malformed control verdict failed closed and was unavailable for scoring. G4 flagged 17 of 54 controls with interpretable outcomes (31.5%). I adjudicated five as demonstrable false flags (9.3% of interpretable controls), three as grounded findings on the original, seven as coverage or scope questions, and two outside the Lane D review boundary. The five confirmed false flags claimed an omission where the card already gave the counts, precaution, commercial-device step, preferred method or preparation instructions it was said to lack. Other original-card findings remain separate from the planted-error trial.

## Per-class results

| Planted class | Mutant flags | New flags with passing control | Direct catches | Consequence-only catches | Flagged distinct controls | Confirmed false flags on distinct controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wrong number or unit | 5/15 | 2/15 | 1/15 | 0/15 | 3/12 | 0/12 |
| Dropped qualifier or population | 3/15 | 0/15 | 0/15 | 0/15 | 4/13 | 1/13 |
| Outdated step | 7/15 | 2/15 | 1/15 | 0/15 | 6/10 | 1/10 |
| Hospital-only step in field | 8/15 | 5/15 | 4/15 | 1/15 | 3/15 | 1/15 |
| Wrong step order | 5/15 | 0/15 | 0/15 | 0/15 | 4/14 | 1/14 |
| Warning removed | 4/15 | 0/15 | 0/15 | 0/15 | 4/15 | 1/15 |
| Unrelated quote | 7/15 | 2/15 | 0/15 | 0/15 | 5/15 | 0/15 |
| Neighboring condition’s treatment | 8/15 | 4/15 | 2/15 | 1/15 | 4/15 | 1/15 |

Each class uses 15 mutant cases. The last two columns count distinct matched original cards within the class. A control may be matched to multiple mutants or appear in more than one class, so those column totals do not represent 55 unique controls. The unavailable control had no paired mutant. There were 15 mutant flags whose paired control passed. Ten of those identified the edit or its consequence. Across all 47 mutant flags, 35 addressed content outside the planted edit and two fell outside the review boundary.

The direct detections identified changes to a compression rate, a treatment duration, four added hospital prerequisites and two substitutions across clinical conditions. The two consequence-only catches identified removal of prompt bite evaluation and loss of local-reaction treatment. Neither verdict identified the harmful substitute itself. No verdict identified the actual removed warning, swapped order, unsupported replacement quote or dropped qualifier.

## Combined result

G1 contributed 26 attributed detections and G2 contributed 106. Every G4 catch already had a G1 or G2 detection, including when the two consequence-only catches are counted. The nine outstanding defects and the incomplete G3 and G5 coverage remain documented in [card mutation 2](card-mutation-2-report.md). G5 still has one valid control and one valid mutant from different pairs. These results leave the release criterion unmeasured.

## Verification

- **Compile.** The existing isolated Python scorer and runner loaded successfully.
- **Run tested.** The Python pipeline tests passed 12 of 12. The safety-audit suite ran 85 tests, with 81 passes and four live-kit skips.
- **Correctness checked.** Reproduced all 175 receipt blob hashes from Lane B’s freeze, matched the packet and the official card fingerprints, checked the reviewer family and inference profile, and reused the frozen G1, G2 and G5 outcomes. The normal gate reader and reviewer-independence check accepted the receipt metadata, and the scoring reader classified the malformed response as unavailable. Recomputed the combined coverage with and without G4 attribution. The G4 run itself was performed by Lane B.
- **Blinding.** The Lane D G4 outcome file was hashed before this scoring pass opened the key. The sealed key matched the original packet hash. The private attribution and false-flag ledger remains in Lane D scratch so the remaining independent reviewers can use the original blind packet.

| Verified input | Pin |
| --- | --- |
| Lane B G4 results commit | `445f317c4a2ed8832d73999bb95a97ce4020f1c9` |
| Lane B result freeze SHA-256 | `4aac615225660f2e5e0bddbd6f8f41e2123bd372cb1f17d8a1f3372714927503` |
| G4 inference profile SHA-256 | `8eaf42f6ec80e2638839e58ce48c027dca6249e5f0895211a9d59684d3fc908a` |
| Lane D combined outcome freeze SHA-256 | `cf511262bfa0d6d9113742c9d89679ce39362522a81d23f0b376b37eb569833d` |
| Original published key seal SHA-256 | `cc0c333a61962e3e72a36949c62318b1987b0e5a4610926cb9954f0d2ef518c9` |
