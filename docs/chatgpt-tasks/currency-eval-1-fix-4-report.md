# Currency eval fourth review fixes

Retired the review-exposed holdout at SHA-256 `ffb309a79b7447d676dbae1031834fe5074a3345a352df8e2934e1d382bb9326`. The prior report's case discussion applies to that retired split. Commit `a76d3d79` predeclared seed `2026120504`, at least 20 questions, and at least four topics before the draw. The split keeps grouped topics, source pairs and exact source locations together, and reserves any component containing a case without an older comparator for tuning.

The new holdout has **20 cases across ten topics**, all with an older comparator. Its SHA-256 is `637e48d02e0b7ff7dcf4446f036cd85d187168e4186e7f4300146aa5e7d11d74`.

| Holdout topic | Cases |
| --- | ---: |
| Animal exposure | 1 |
| Bleeding | 5 |
| Chest injury | 1 |
| Choking | 2 |
| Household cold-food storage | 1 |
| CPR | 2 |
| Eye injury | 1 |
| Lost hiker and fire | 3 |
| Radiation protection | 1 |
| Snakebite | 3 |

Six holdout cases lack a verdict row, by topic: bleeding (1), CPR (2), eye injury (1), radiation protection (1), snakebite (1).

## Baselines

| Split | Comparable / total | BM25 current / older / equal | Year-only current / older / equal |
| --- | ---: | ---: | ---: |
| Tuning | 9 / 12 | 2 / 7 / 0 | 7 / 1 / 1 |
| Holdout | 20 / 20 | 5 / 15 / 0 | 18 / 2 / 0 |

The year baseline compares the maximum edition year among acceptable sources with the maximum among older comparators and counts equal years separately. Years use the printed edition when available, otherwise the registered edition. The source register snapshot has SHA-256 `c595d30ff11b0538144000dc4e236d1db40452267ab39e70385b9e7f02d56c90`. Three verified authority-first cases prefer a lower edition year, which is below the one-quarter target. The tuning example is the heat-illness cutoff: the class 1 heat bulletin warns against relying on a specific temperature, while the later class 2 field sanitation passage emphasizes a higher threshold. The heat-help tie remains a tie. The eye question now explicitly describes the clinician’s role.

## Tuning cases without a verdict row

| Tuning comparison | Reason |
| --- | --- |
| Clear and cloudy bleach | The conflict note names two current sources with different concentration-specific quantities. No point verdict names those comparisons. |
| High-altitude boiling | The card conflict identifies the different current thresholds. The verdict table does not adjudicate them. |
| Near-sea-level boiling | The conflict note and cited sources establish the competing guidance outside the verdict table. |
| Heat-illness cutoff | This comparison uses the dedicated heat bulletin and the field sanitation passage from the conflict note. No verdict row addresses this point. |

## Verification

- **Run tested:** six tests passed with `python -I -B -m unittest discover -s tools/model-eval -p test_currency_quotes.py` using the installed PDFium Python environment. `split_currency_questions.py` reproduced both files and the digest.
- **Correctness tested:** `check_currency_quotes.py --kit ../Bastion/tools/kit` verified 32 questions and 73 citations. A second PDF reader verified all 68 PDF citations. `currency_bm25.py --kit ../Bastion/tools/kit` with both dataset paths produced the baseline table.
- **Not tested:** phone retrieval, rendering, or app behavior.
