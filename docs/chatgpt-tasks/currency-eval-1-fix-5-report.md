# Currency evaluation fix 5

Moved all 20 cases from the previous draw to tuning alongside its 12 existing cases. Committed a registry of five retired holdouts with the file SHA-256 and case IDs and normalized question SHA-256s. The checker rejects reuse by either identity across tuning and every registry entry. It also checks the existing topic, source-pair and citation-location boundaries and the source and quote pins.

The seed `2026120505` encodes the review date and ordinal. Commit `a87f79b8` fixed the seed and target of 20 before the draw. The covered kit conflict review produced two fresh, isolated comparisons with usable lower-ranked passages. Both went into the holdout under the committed size and topic rules. The resulting holdout covers one topic, burns, with SHA-256 `d1b8d5e07e67d6549d4faad302ec2f3ec16cbfa42751d4efe9378f00925b0698`. One-topic coverage limits what the holdout measures.

| Split | Cases | Pairwise comparable | BM25 current / lower / equal | Year current / lower / equal | Authority inversions |
|---|---:|---:|---:|---:|---:|
| Tuning | 32 | 29 | 7 / 22 / 0 | 25 / 3 / 1 | 4 |
| Holdout | 2 | 2 | 1 / 1 / 0 | 1 / 1 / 0 | 1 |

Each citation carries its edition year and the register class and subject used for that comparison. Class 1 has higher authority than class 2. The register snapshot from `origin/claude/hello-e9r4rq` has SHA-256 `c595d30ff11b0538144000dc4e236d1db40452267ab39e70385b9e7f02d56c90`.

| Tuning ID | Higher-authority source | Newer, lower-authority source |
|---|---|---|
| `boil-low` | CDC emergency water, class 1, 2024 | ATP 4-25.12, class 2, 2025 |
| `eye-shield` | JTS eye trauma, class 1, 2021 | ATP 4-02.11, class 2, 2026 |
| `heat-core-cutoff` | TB MED 507, class 1, 2022 | ATP 4-25.12, class 2, 2025 |
| `ki-delayed-release` | FDA potassium iodide, class 1, 2001 | ATP 4-02.11, class 2, 2026 |

The reviewed kit evidence yielded five distinct inversion cases, including the one sealed case. Coverage includes the prior review of 675 card-point comparisons and the additional kit conflict checks used for this evaluation. Untested library documents could contain further conflicts. The pairwise inversion count checks for a newer and lower-authority comparator against any accepted source. For `boil-low`, a second accepted source postdates that comparator, so the year-only baseline still wins the case. Tuning falls short of the quarter target. Cases where the year baseline already picks an accepted source cannot distinguish the method from date order.

- **Compile tested.** Compiled the currency Python modules in memory.
- **Run tested.** `test_currency_quotes.py` passed eight tests. `split_currency_questions.py` reproduced the frozen artifacts byte for byte.
- **Correctness tested.** `check_currency_quotes.py --kit ../Bastion/tools/kit` verified 77 quotations and source locations across 34 cases with PDFium, along with the holdout controls. `currency_bm25.py --kit ../Bastion/tools/kit` ran both baselines on both splits. `git diff --check` passed.
