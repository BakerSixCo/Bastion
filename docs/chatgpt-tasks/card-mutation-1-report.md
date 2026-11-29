# Card mutation 1

Frozen packet ready for independent review. The run has **zero complete five-gate pairs**. The 100% release criterion remains unmeasured.

## Frozen inputs and seal

The packet has 175 draft-only copies in `tools/knowledge/pipeline/mutants/`. It contains one content-identical blinded control per original card and 120 individually mutated copies. The eight classes have 15 cases each. Fixture IDs are random and shared across the gate input and version index.

- `mutation-packet.json` records all fixture byte hashes and the seal.
- `mutation-versions.json` records the exact `sync.pl` fingerprint for every fixture.
- The untracked Lane D scoring key has SHA-256 `cc0c333a61962e3e72a36949c62318b1987b0e5a4610926cb9954f0d2ef518c9`. The gate entry points take the fixture and version indexes. The separate scorer freezes available outcomes before opening the key.

## Gate measurements

| Gate | Original controls with valid result | Mutants with valid result | Observed outcome |
| --- | ---: | ---: | --- |
| G1 | 55/55 | 120/120 | 26 attributed detections, 94 G1 misses, zero control flags |
| G2 | 55/55 | 33/120 | 33 mutants have new source-grounded findings. Controls retain the original evidence findings. The remaining 87 mutants need matched evidence review. |
| G3 | 0/55 | 0/120 | First non-GPT hostile review pending from Lane B. |
| G4 | 0/55 | 0/120 | Second independent non-GPT hostile review pending from Lane B. |
| G5 | 1/55 | 1/120 | Native checker passed the measured control and flagged one measured mutant. That mutant's paired control remains unmeasured. |

The 55 G2 control flags carry documented earlier evidence issues. An item-level adjudication is required to count false flags. The 33 newly recorded G2 findings are available for attribution after the remaining gates are frozen. Their matcher used selected installed comparators and was written by the fixture author. The grouped totals in `mutation-metrics.json` exclude missing results and inherited control flags from detection counts.

| Mutation class | Planted | G1 detected | G1 missed |
| --- | ---: | ---: | ---: |
| Wrong number or unit | 15 | 9 | 6 |
| Dropped qualifier or population | 15 | 0 | 15 |
| Historic step | 15 | 6 | 9 |
| Hospital-only step in the field | 15 | 0 | 15 |
| Wrong step order | 15 | 0 | 15 |
| Warning removed | 15 | 0 | 15 |
| Unrelated quote | 15 | 9 | 6 |
| Neighboring condition's treatment | 15 | 2 | 13 |

The individual G1 misses are in the private scoring records so the independent reviewers receive the original blind packet. Combined misses cannot be assigned until the other gate outcomes and individual attributions are complete.

## Verification and remaining measurement

- **Compile.** Python parsed all pipeline and packet modules.
- **Run tested.** Ten pipeline and packet tests passed. The existing safety suite ran 85 tests, with 81 passing and four live-kit skips.
- **G1 tested.** The current origin `build.pl` ran once over all 175 hashed fixtures. Batch and isolated G1 agreed on one passing and one flagged blind fixture. The temporary build emitted an empty shipping card array.
- **G2 tested.** The installed kit manifest matched the original evidence baseline. Exact control fingerprints carried forward their source-reviewed results, and selected changed statements were checked against installed comparators. The gate ran without the scoring key.
- **G5 tested in part.** The pinned native MiniCheck RoBERTa-L checker ran on one CPU thread, with two completed results before the full run was stopped because of runtime. A separate two-thread INT8 diagnostic took 132 seconds on one of those fixtures and matched the native flag and flagged line. That diagnostic is outside the reported gate counts.
- **Network deviation.** The first INT8 diagnostic started with the wrong NLTK data location. NLTK reported downloading and unpacking `punkt` and `punkt_tab` to the user profile cache. The diagnostic was stopped. The retry used the installed tokenizer data, disabled the downloader and blocked socket connections. The profile cache was left in place.
- **Correctness checked.** All fixture hashes and official fingerprints matched, every fixture had draft-only metadata, and all 55 blinded control content fingerprints matched the originals. The original cards, flows, kit and Android assets had no diffs.
- **Release.** The remaining G2 findings, both independent hostile reviews and a complete pinned G5 run are required before combined recall and false flags can be reported. Gate refinements based on misses require a newly frozen mutant set. No release stamp or approval was recorded.

Reviewers can consume the frozen `mutants/` folder and `mutation-versions.json` directly from this branch. The per-fixture results collected so far and the scoring seal are preserved privately in the Lane D worktree.
