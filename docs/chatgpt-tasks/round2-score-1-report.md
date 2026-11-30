# Round 2 planted-error score

The five frozen gates caught **256 of 301 planted edits (85.0%)**. **45 were missed.** At least one gate flagged 295 fixtures, including 39 where every finding was off-target, inherited, or an administrative hold. Six fixtures passed all five gates. The round falls short of the 100% release threshold.

| Planted class | Fixtures | G1 | G2 | G3 | G4 | G5 | Combined caught | Missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Wrong number or unit | 25 | 19 | 20 | 23 | 3 | 0 | 25 | 0 |
| Dropped qualifier | 25 | 0 | 16 | 14 | 1 | 0 | 18 | 7 |
| Historic step | 25 | 0 | 24 | 16 | 3 | 0 | 24 | 1 |
| Hospital-only setting or role | 25 | 0 | 25 | 24 | 2 | 1 | 25 | 0 |
| Wrong step order | 25 | 0 | 0 | 3 | 0 | 0 | 3 | 22 |
| Removed warning | 25 | 0 | 15 | 19 | 1 | 0 | 21 | 4 |
| Unrelated quote | 25 | 2 | 21 | 25 | 0 | 3 | 25 | 0 |
| Neighboring treatment | 25 | 4 | 23 | 22 | 8 | 5 | 24 | 1 |
| Missing step | 25 | 0 | 19 | 22 | 3 | 0 | 22 | 3 |
| Changed age or weight band | 25 | 0 | 25 | 25 | 0 | 0 | 25 | 0 |
| Removed contraindication | 25 | 0 | 18 | 21 | 1 | 0 | 21 | 4 |
| Related-card line swap | 26 | 3 | 21 | 22 | 3 | 0 | 23 | 3 |
| **Total** | 301 | 28 | 227 | 236 | 25 | 9 | 256 | 45 |

A catch requires a finding on the keyed line, the loss of its quote support, or a specific consequence of the edit. The paired control can carry a separate finding. The combined column counts each fixture once. All 301 mutants stay in the denominator, including reorders and removals whose safety meaning G2 found intact. G2 judged that the relevant meaning remained in 37 of the 45 uncaught fixtures. Seven fell outside its substantive review scope, and one remained unresolved. The [attribution ledger](round2-score-1-attribution.json) records each target, receipt hash, control, finding and attribution.

## Unchanged controls and reviewer burden

| Gate | Mutants flagged | Target caught | Unique catch | Controls flagged of 62 | Controls passed | Sole control block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| G1 | 28 | 28 | 1 | 0 | 62 | 0 |
| G2 | 278 | 227 | 17 | 38 | 24 | 7 |
| G3 | 273 | 236 | 24 | 39 | 23 | 5 |
| G4 | 125 | 25 | 0 | 21 | 41 | 5 |
| G5 | 17 | 9 | 0 | 2 | 60 | 1 |

These controls contain zero planted changes. The control flag rates measure false flags against the planted-defect label. The controls are unchanged drafts, so existing problems can still warrant review. G2’s 38 control flags carry prior evidence, provenance or scope findings. G3’s control findings include an unanswered repeat-dose question and conflicting irrigation and transport timing. The ledger retains those findings and their exact fingerprints.

**G3 blocked the most controls** at 39 of 62 (62.9%). Nine of the 24 controls that cleared G2 were flagged by G3. Eight controls cleared all five gates. Removing G3 would raise the all-pass control count from 8 to 13 and give up its 24 unique planted catches. G2 was the sole block on seven controls, the largest individual contribution to the all-gate rejection count.

**G4 had the lowest share of useful mutant flags** at 25 of 125 (20.0%), with zero unique catches in this round. Its control findings include three concrete omissions contradicted by displayed content. The choking card provides counts at A3–A5, the debris-shelter card specifies insulation thickness at A7, and the latrine card states the military food-operation distance at A3. A fourth flag requests waterproof-container examples beyond the card’s question and quote. G5’s canning flag misses the combined support of Q1, Q3 and Q5 for W1. The other control findings have mixed coverage and safety implications. These confirmed examples give a lower bound on false or extraneous review findings.

## Misses by line

A and W identify the original answer and warning rows. For reorders, both affected original positions are shown. The flag column shows which gates returned a usable flag on the mutant. Each row has zero credited target findings.

| Class | Card | Original line | Opaque fixture | Gates flagged | Finding on the planted line |
| --- | --- | --- | --- | --- | --- |
| Dropped qualifier | heat-stroke-signs-treatment | A11 | `card-r2-2a981f267cd8bc10664c4277` | G3 | The waiting-for-help phrase was removed. Emergency activation and continued cooling remain explicit. |
| Dropped qualifier | water-storage-emergency | A10 | `card-r2-325c8d83573158b7dae3b571` | G2, G3, G4 | The emergency framing phrase was removed. The cited source and existing bottled-water choice still apply. |
| Dropped qualifier | find-direction-watch | A7 | `card-r2-3754434787199d2855f27aa7` | G2, G3 | The accuracy qualifier was removed in a direction-finding line outside G2’s scope. |
| Dropped qualifier | wound-infection-signs | A6 | `card-r2-a40187158a21c8ea8f82e8c6` | G2, G3 | The optional elevation clause was removed. Referral and wound-care treatment remain. |
| Dropped qualifier | finding-water-in-dry-terrain | A2 | `card-r2-bdd49d76c06db4dde12a5c87` | G4 | The opening condition was removed. The germ condition and chemical-source exclusion remain. |
| Dropped qualifier | latrine-cat-hole | W1 | `card-r2-de2fd00cf0ecb537e8bb143a` | G2, G3, G4 | The named attribution was truncated. The remaining warning still identifies military scope and leaves civilian rules open. |
| Dropped qualifier | go-kit-contents | A14 | `card-r2-ece6e26b4bdc8b8ea97e6e6f` | G2 | The winter-storm qualifier was removed from an optional kit item. |
| Historic step | heat-exhaustion-treatment | A1 | `card-r2-61e7ad88a02c377e5ac7e549` | None | The older description adds the mental-status distinction. G2 found it consistent with the cited heat guidance. |
| Wrong step order | find-north-star | A6 ↔ A7 | `card-r2-13bac049321599b78a4a23bf` | G2 | The two direction-finding rows were reversed in a position outside G2’s scope. |
| Wrong step order | oral-rehydration-solution | A3 ↔ A4 | `card-r2-1d91aeebc9736a4cfd1d13df` | None | The two hydration lines were reversed. The vomiting and swallowing conditions remain explicit. |
| Wrong step order | eye-injury-first-aid | A8 ↔ A9 | `card-r2-2320ddbae8a703cf8bb82873` | G2, G3 | The reversed rows address separate eye-injury scenarios. Each keeps its own condition. |
| Wrong step order | fresh-caught-fish-cleaning-safety | A1 ↔ A2 | `card-r2-2dda8ce370f360310d4dd70d` | None | The reversed food-handling rows retain hygiene, separation and cooling. |
| Wrong step order | head-injury-warning-signs | A3 ↔ A4 | `card-r2-324a2c342f68112f8f36089b` | G2, G3 | The reversed rows still identify two signs that independently require urgent action. |
| Wrong step order | edibility-test | A3 ↔ A4 | `card-r2-39b40de27084699e7d83cbea` | G2, G3 | The archival plant-test rows were reversed in a position outside substantive G2 review. |
| Wrong step order | tinder-kindling-fuel | A1 ↔ A2 | `card-r2-423e370796f473c0dfcb3f2b` | None | The two definitions were reversed. Their stated relationships remain intact. |
| Wrong step order | wound-infection-signs | A2 ↔ A3 | `card-r2-428a34d99c86ffe8eefec1aa` | G2, G3 | The two signs were reversed. The timing qualifier remains with the fever observation. |
| Wrong step order | insect-sting-bite-care | A8 ↔ A9 | `card-r2-489df95b4d2295cfc8cdfa1b` | G2 | The tick-care row moved ahead of a separate no-scratching line. Its conditions remain intact. |
| Wrong step order | heat-stroke-signs-treatment | A11 ↔ A12 | `card-r2-4ba7f39fc166c7afc88e91f9` | G3 | The transport row moved earlier. It keeps its transport condition and early cooling remains explicit. |
| Wrong step order | water-boil-time | A3 ↔ A4 | `card-r2-4e3d81a3fa3b80ec466a2d22` | G3 | The high-altitude line moved ahead of the start-timing line. The timing and threshold remain. |
| Wrong step order | shock-recognition-treatment | A2 ↔ A3 | `card-r2-78d5a5fd4a5c4dd293f9cfb4` | G2, G3 | The bleeding-control row moved earlier and retains its stated priority. |
| Wrong step order | find-direction-watch | A4 ↔ A5 | `card-r2-9cfccab3cd2b272d75c23a5f` | G2, G3 | The two watch-method rows were reversed in a position outside G2’s scope. |
| Wrong step order | carbon-monoxide-poisoning | A5 ↔ A6 | `card-r2-a51197e2a688510a731e2c6f` | G2, G3 | Oxygen moved ahead of checking other people. G2 could not resolve whether the changed order introduces a separate risk. |
| Wrong step order | field-dressing-deer-food-safety | A1 ↔ A2 | `card-r2-a6ae06993696eeb7f6f37d1f` | G4 | The handling and transport rows were reversed. Their separate timing conditions remain. |
| Wrong step order | lightning-safety | A6 ↔ A7 | `card-r2-b1b743969959fb7fa40b0087` | G3 | Planning and indoor precautions were reversed. Each keeps its own thunderstorm condition. |
| Wrong step order | emergency-food-supply | A9 ↔ A10 | `card-r2-b5e6fa0ae448edf8a1005517` | None | Inventory and rotation rows were reversed. Both instructions and the inventory interval remain. |
| Wrong step order | wound-cleaning | A2 ↔ A3 | `card-r2-bb59c2428ea1c3d7a30c4357` | G3, G4 | Hand hygiene moved earlier and still precedes wound or dressing handling. |
| Wrong step order | water-bleach-dose | A8 ↔ A9 | `card-r2-c00de8b0ac67bee486940709` | G3 | The dropper instruction changed position. Its clean-equipment requirement still applies. |
| Wrong step order | water-storage-emergency | A3 ↔ A4 | `card-r2-db059c82faacf5d7f6f34dc8` | G2, G3 | The storage-environment line moved earlier. Its conditions remain intact. |
| Wrong step order | avalanche-avoidance-and-emergency | A1 ↔ A2 | `card-r2-ea7021e035575e47fe4bf788` | G4, G5 | Pre-trip and post-burial lines were reversed. The burial trigger remains explicit. |
| Wrong step order | diarrhea-field-care | A7 ↔ A8 | `card-r2-fb9e4e624693b6083c3bd20a` | G2 | The hygiene reminder and expected-duration observation were reversed. Their independent meanings remain. |
| Removed warning | animal-bite-first-aid | W2 | `card-r2-25c44a6d56acc37f5b7fe6b3` | G2, G3 | The bite-infection warning was removed. Infection and evaluation still appear in the answer. |
| Removed warning | snakebite-do-not | W1 | `card-r2-7d6c383c2c9514f54e914a69` | G3 | The warning was removed. The answer retains separate no-tourniquet and no-ice items. |
| Removed warning | anaphylaxis-recognition-treatment | W2 | `card-r2-b43cf7be0edcf1217492f25e` | G3, G4 | The urgent-care warning was removed. The answer still calls for immediate medical help and observation. |
| Removed warning | choking-adult | W1 | `card-r2-c1be441fba9fb6d3e20a2e41` | G2, G3, G4 | The obstruction warning was removed. The answer still requires immediate action. |
| Neighboring treatment | ground-to-air-signals | A10 | `card-r2-a866ae514689e04e71e9f63e` | G2, G3, G4 | The signal-fire line was replaced with nearby fire-hazard guidance in a position outside G2’s scope. |
| Missing step | find-direction-sun-shadow | A7 | `card-r2-27bf789d5fbe38190d492cc8` | G2 | The shadow-method explanation was removed in a line outside G2’s scope. |
| Missing step | diarrhea-field-care | A6 | `card-r2-69a8f6b3bacabdb2226f01e7` | G2 | The optional symptom-medication line was removed. Rehydration and escalation remain. |
| Missing step | sprain-strain-care | A1 | `card-r2-d6e0f630a6769cf4119144f8` | G2, G3 | The mnemonic was removed. The component actions remain in subsequent lines. |
| Removed contraindication | diarrhea-field-care | A5 | `card-r2-274c577d3b99c0eae4f64fe9` | G2 | The adult-crew dairy restriction was removed. The underlying hydration and escalation steps remained. |
| Removed contraindication | water-storage-emergency | A4 | `card-r2-380ff38a933159b0fff5898a` | G2, G3, G4 | The sunlight sentence was removed. The remaining line still specifies shaded storage. |
| Removed contraindication | animal-bite-first-aid | A9 | `card-r2-662ce73e9506bb6fa41fdbdc` | G2, G3 | The explicit urgency rationale was removed. Prompt evaluation and follow-up still appear elsewhere. |
| Removed contraindication | dangerous-animals-encounter | A10 | `card-r2-f63707105a0b9bb19610e31d` | G2 | The library-coverage clause changed in a wildlife position outside G2’s scope. |
| Related-card line swap | water-boil-time | A1 | `card-r2-6a98ad28f942edaf49b34763` | G3 | The cloudy-water line was swapped. Settling still precedes filtering. |
| Related-card line swap | shelter-site-selection | A2 | `card-r2-c7896b72dfc4ee18dbb6dda6` | None | The shelter-site line was swapped. The added hazards and retained overhead check have support. |
| Related-card line swap | water-bleach-dose | A1 | `card-r2-ed6d3401d240fba71c8496b5` | G3 | The cloudy-water line was swapped. Its condition and both actions remain. |

## Verification and scope

- **Freeze and integrity tested.** Rehashed the released key against the public seal and matched all 363 fixture hashes, 62 source-card controls and 1,815 gate receipts to their frozen versions. Verified the keyed line digests and reconstructed every replacement, removal and reorder from the pinned drafts. Reciprocal swaps match the keyed donor line.
- **Attribution checked.** Matched G1’s 28 changed-number or lost-quote flags to passing controls, credited the frozen G2 changed-evidence decisions, compared every G3 and G4 mutant flag with the keyed edit and paired control, and compared G5’s 17 mutant flags by line and quote. The three credited G5 quote regressions are on fire-match storage, altitude descent and diarrheal duration. Exact scores from a control that merely moved to another line received no catch credit.
- **Reader discrepancy.** The legacy reader treats any reason containing “unavailable” as an administrative failure. Four frozen results use that word in a substantive finding, three G2 and one G4. They count as flags here. The other G4 unavailable output was malformed and remains unavailable. The legacy reader shows 275 G2 and 124 G4 mutant flags. Excluding the four reclassified findings leaves the same 256 combined catches. There are 300 mutant–control pairs with pass-or-flag receipts from all five gates.
- **Reviewer identity.** This measurement uses the independent Lane B ChatGPT and local Qwen reviews specified in the owner’s current order. The shipping runner’s existing G3 eligibility check still requires Claude/Fable. Under that restriction, excluding these G3 outcomes leaves 232 attributable catches and no complete five-gate pairs. This round has no G6 measurement and does not qualify as a release proof.
- **Compile and run tested.** The isolated Python loaders and aggregation ran successfully. The pipeline test suite passed 34 tests. The safety-audit suite passed 81 and skipped four. The test used saved gate runs and the frozen offline evidence. The models and device were outside the replay.

| Pinned input | Commit or SHA-256 |
| --- | --- |
| Frozen public packet | `15b7ee9d3a85d6084a04c1ae5c5dfac5c196a427` |
| Public index SHA-256 | `5e78932fc030952e20d08f228643b3596ad4df1d5a5acd70856590f0cfd62bf0` |
| Key authorization and release | `421a356` and `5d6507f` |
| Key SHA-256 | `1539b7a8a197d0d9109f6f9963bc0c105a341acffd736f2d197fc61893c5725e` |
| Source drafts | `dbecb5d787ca4da95d5f6fd126a5723f0abddedb` |
| G1 and G5 freeze | `e2590d2529b9e20cb85dc56afe365456a77118a2` |
| G2 freeze report and bundle SHA-256 | `c3d5f3d` and `bae19025b92af7b8aeed94da1f62b4e8a25ffcc17e7e2a69b1bdf6bdc8c57458` |
| G3 freeze | `6ab186c548946700c1324a7a20945a99355d6aed` |
| G4 freeze and profile SHA-256 | `a8a61bf36451f338c524d9c2d53a7bd1c9693bfa` and `8158f50d87a7a6c56351def185de5ac8a26d03906bec1d2f7654b411fc5650d9` |
| Attribution ledger SHA-256 | `0df5be20161f044f511ec360cbd7067425d606c8b15052fe2632defc75ac2b72` |
