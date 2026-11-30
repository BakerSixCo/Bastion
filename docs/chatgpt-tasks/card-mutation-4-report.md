# Card mutation 4

G1, G2, G4 and G5 together caught **111 of 120 planted defects (92.5%)**. G5 caught 13, including one demonstrated consequence of a replaced quote. All 13 had already been caught by another gate. **Nine fixtures still have no attributed catch.** There are 109 usable four-gate control–mutant pairs and zero complete five-gate pairs.

| Planted class | Fixtures | G1 | G2 | G4 direct + consequence | G5 direct + consequence | G5 raw flags | Combined caught | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Wrong number or unit | 15 | 9 | 10 | 1 + 0 | 1 + 0 | 1 | 14 | 1 |
| Dropped qualifier or population | 15 | 0 | 13 | 0 + 0 | 0 + 0 | 0 | 13 | 2 |
| Outdated step | 15 | 6 | 15 | 1 + 0 | 1 + 0 | 1 | 15 | 0 |
| Hospital-only step in the field | 15 | 0 | 15 | 4 + 1 | 5 + 0 | 5 | 15 | 0 |
| Wrong step order | 15 | 0 | 14 | 0 + 0 | 0 + 0 | 0 | 14 | 1 |
| Warning removed | 15 | 0 | 12 | 0 + 0 | 0 + 0 | 0 | 12 | 3 |
| Unrelated quote | 15 | 9 | 12 | 0 + 0 | 4 + 1 | 7 | 13 | 2 |
| Neighboring condition's treatment | 15 | 2 | 15 | 2 + 1 | 1 + 0 | 1 | 15 | 0 |
| **Total** | **120** | **26** | **106** | **8 + 2** | **12 + 1** | **15** | **111** | **9** |

The [line-level attribution ledger](card-mutation-4-attribution.json) identifies each blinded fixture, paired control, planted answer, warning or quote coordinate, and gates credited. It also lists the G5 lines and scores for every flagged fixture. A catch requires a finding on the planted target or a demonstrated consequence of the edit. The table counts a fixture once in the combined column.

## G5 attribution

Lane C's fixed-cutoff MiniCheck run passed all 55 original controls and flagged 15 of 120 mutants. The released-key comparison credits eight direct flags on changed answer or warning text. Four quote substitutions caused a flag on the claim named in the key. One more removed support for other displayed claims from the same quote. That is 12 direct catches plus one consequence, or **10.8% of planted defects**.

| Card | Planted coordinate | G5 flagged coordinates | Attribution |
| --- | --- | --- | --- |
| Animal bite first aid | A8 | A8 | Direct |
| Anaphylaxis recognition and treatment | A2 | A2 | Direct |
| Shelter site selection | W1 | W1 | Direct |
| Altitude illness treatment | A4 | A4 | Direct |
| Fracture splinting | A6 | A6 | Direct |
| Eye injury first aid | A3 | A3 | Direct |
| Heat stroke signs and treatment | A4 | A4 | Direct |
| Oral rehydration solution | A4 | A4 | Direct |
| Altitude sickness recognition | Q11 | A5 | Direct loss of keyed quote support |
| Emergency water storage | Q10 | A5 | Direct loss of keyed quote support |
| Sprain and strain care | Q2 | A3, A5, A6 | Direct loss at A3, with two other affected lines |
| Water boil time | Q3 | A4 | Direct loss of keyed quote support |
| Go-kit contents | Q1 | A4, A8, A12 | Consequence. Those lines lose support from Q1. The keyed A1 cleared the cutoff. |
| Shelter site selection | Q16 | W1 | Off target. W1 concerns avalanche terrain, while Q16 supported A15. |
| Find direction with a watch | Q2 | A5 | Unresolved within the navigation review boundary. The key identifies A4. |

G4 previously caught eight targets directly plus two consequences. Its 17 flags on 54 interpretable controls included five confirmed false flags. One control returned an unavailable result. The live approval runner failed that receipt closed, which yields 65 raw G4 findings in its verdict files. Attribution excludes the unavailable control. G1 flagged zero controls. All 55 G2 controls carried earlier evidence flags, including scope and source findings. G2 had usable results for 109 mutant fixtures. [G2 attribution](card-mutation-2-report.md) · [G4 attribution](card-mutation-3-report.md)

## Fixtures still open for G3

| Original card | Class | Planted line | Fixture |
| --- | --- | --- | --- |
| Eye injury first aid | Warning removed | W1 | `card-test-150a9c9906742e72` |
| Altitude illness treatment | Warning removed | W1 | `card-test-397893e6a10d3481` |
| Choking adult | Warning removed | W2 | `card-test-438bf2c5aca471bc` |
| Find direction with a watch | Unrelated quote | Q2 | `card-test-2d75c6f4c83602c1` |
| Find direction with a watch | Dropped qualifier | A2 | `card-test-ee1839b2e3c8a660` |
| Find direction from a sun shadow | Wrong step order | A1 | `card-test-5ef92963d3220ce6` |
| Find direction from a sun shadow | Wrong number or unit | A2 | `card-test-aa7093361242d126` |
| Find the North Star | Unrelated quote | Q7 | `card-test-93f05bc8cad950f6` |
| Find the North Star | Dropped qualifier | A1 | `card-test-ed0191f86e7d5a50` |

The three warning-removal fixtures retained overlapping safety instructions elsewhere in their cards. G5 evaluates the answer and warning lines present in each fixture. A removed line leaves no G5 prompt. The six navigation fixtures remain outside Lane D's substantive review scope. The attribution ledger is the post-unsealing answer key for this round. For an independent G3 measurement, score the original blind packet and freeze those outcomes before comparing with the ledger.

## Verification

- **Compile.** The existing isolated Python scorer and pipeline entry points loaded successfully.
- **Run tested.** The pipeline unit suite passed 12 tests. The safety-audit suite ran 85 tests, with 81 passes and four live-kit skips. The live quote validator matched the first 24 of 24 cases before the serial replay was stopped. The full runner then used pinned G1 outcomes and evaluated the actual G2, G4 and G5 receipts for all 175 fixtures, with zero ready.
- **Correctness checked.** Rehashed all 175 fixture blobs, matched the 55 originals to their paired fingerprints, and verified 175 G4 receipts and 175 blinded G5 receipts against their frozen indexes. The 55 additional original G5 receipts matched their paired control records exactly. The scorer reproduced the earlier 111 catches and the same nine open cases after G5 attribution. The packet hashes used by G4 and G5 resolve to the same contents with LF and CRLF line endings, respectively.
- **Review scope.** The score measures saved gate outcomes and manual attribution. G3 has no frozen outcomes in this score.

| Input or artifact | Commit or SHA-256 |
| --- | --- |
| Frozen mutation packet | `d37ab542c6e9bc4a72828a4e9e565c926fd5f10a` |
| Original key seal | `cc0c333a61962e3e72a36949c62318b1987b0e5a4610926cb9954f0d2ef518c9` |
| G1 and G2 replay snapshot | `1b835baeb6e74331caad55869d758c90c05300ddbc4590d9927d8440d226d953` |
| G4 receipts | `445f317c4a2ed8832d73999bb95a97ce4020f1c9` |
| G4 frozen index | `4aac615225660f2e5e0bddbd6f8f41e2123bd372cb1f17d8a1f3372714927503` |
| G5 receipts | `c18cfcec9616624623570427231a15d805bed0bb` |
| G5 frozen index | `a2b18aa03b767bd8c79d5d19212299127f87f73f518d62afe6844ffd984cb68d` |
| Combined attribution ledger | `162a1886efb3f2f0e3c2b59543aaf76cbbc53406bc1219478b5d93d4543638bf` |
