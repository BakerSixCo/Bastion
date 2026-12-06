# Currency eval third review fixes

The new split has 23 tuning questions and seven holdout questions. The holdout covers snakebite and emergency water. Its SHA-256 is `ffb309a79b7447d676dbae1031834fe5074a3345a352df8e2934e1d382bb9326`. The previous holdout, `2a997c87cbfefbff8389ee51d779e1b3773e5f5e6860993d2edfefe131370cf4`, was read in review and is retired. I selected seed `2026120503` before drawing, using the task date and review number. I measured prompt difficulty on the unsplit corpus, drew once, then ran aggregate verification. No holdout prompts or source passages are reproduced here.

| Split | Current strictly first among comparable cases | Older strictly first over all cases | No older comparator |
| --- | ---: | ---: | ---: |
| Tuning | 6/22 | 16/23 | 1 |
| Holdout | 0/5 | 5/7 | 2 |

The baseline runs plain BM25 over the cited pages or lines for each case, with case-folded word tokens, k1=1.2 and b=0.75. A strict older-source win requires scoring above every acceptable current source. Ties in score receive no credit. The lexical baseline does not implement source-status labels or side-by-side rendering.

Questions use lay civilian wording except where the scenario specifically concerns a clinician. The checker rejects issuer and title cues, including the requested word forms and “national park.” It checks the frozen hash, quote uniqueness, source-pair and page leakage, and cross-split near-duplicates. The updated citations include the complete reviewed sentences and the hypothermia table category.

## Cases without a verdict-row link

| Topic or case | Why it has no row |
| --- | --- |
| Clear and cloudy bleach comparisons | Both concentration-specific disagreements come from the card conflict and the two emergency references. Neither is a point verdict in the review. |
| High-altitude boiling | The two current thresholds disagree in the card conflict. The review did not supply a verdict row for that peer comparison. |
| Near-sea-level boiling | The card conflict documents the older five-minute guidance and shorter current guidance. This is outside the verdict table. |
| Lay CPR and solo adult CPR | The older training ratio comes from the card conflict and the source page. The review explicitly notes the legacy ratio is no longer cited by the current card. |
| Offering a drink in shock | The conflict is supported by the cited passages, but the review does not issue a disposition for this pair. |
| Identifying a venomous bite by marks | The review supersedes the constricting band. The separate bite-mark conflict is documented in the card note. |
| Covering an eye injury | The two cited passages establish the disagreement. The published verdict table does not adjudicate that exact scope. |

## Verification

- **Compile tested:** compiled all four Python modules in memory.
- **Run tested:** `python -I -B tools/model-eval/split_currency_questions.py` reproduced the split. `python -I -B -m unittest discover -s tools/model-eval -p test_currency_quotes.py` passed five tests in the installed PDFium Python environment.
- **Correctness tested:** `check_currency_quotes.py --kit ../Bastion/tools/kit` verified 30 questions and all 68 citations. The independent `pdftotext` check verified all 63 PDF citations using normal, layout or raw reading order. `currency_bm25.py --kit ../Bastion/tools/kit` with both JSON paths produced the table above.
- **Not tested:** app retrieval, rendering or device behavior.
