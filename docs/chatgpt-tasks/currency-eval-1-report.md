# Currency evaluation questions

30 questions test applicable source ranking or a genuine disagreement. There are 26 tuning questions and four holdout questions. Four cases expect both sources side by side with neither labelled older. The others require the current source to rank first and older guidance to carry its banner. The dataset includes 13 lay, 15 trained and two clinician scenarios, with 14 civilian and 16 military settings. Questions omit document and issuer names.

The superseded points and heat-exhaustion tie use the page-checked review at `docs/kb-research/library/currency-review/currency-review-1.json`. Each applicable case identifies its verdict rows and records the original inventory by path and SHA-256. Army heat exhaustion now uses file p. 189, paired with immediate evaluation on the heat bulletin's p. 51. The civilian altitude boil case shows both current instructions. The sea-level case ranks the current guidance ahead of the three five-minute passages. The clear and cloudy bleach cases distinguish disagreements between current sources from older guidance.

## Holdout

Retired the original six-question holdout at SHA-256 `48d6047ea48fb912be64485be54a1454a825e7dd38ad301409a336cfaf4b44df`. Reviewers had read it. The replacement uses seed `20261205` and its byte digest is in `tools/model-eval/currency-questions-holdout.sha256`. The split script connects cases sharing a topic or source document, then draws complete connected groups. Most non-water cases share sources, so the feasible holdout contains four water questions. It measures low- and high-altitude disinfection and leaves medical ranking to the tuning set in this split.

## Verification

- `python -I -B tools/model-eval/split_currency_questions.py` reproduced both files and the committed digest.
- `& ../Bastion/tools/.venv-npu/Scripts/python.exe -I -B tools/model-eval/check_currency_quotes.py --kit ../Bastion/tools/kit` verified 30 questions and 65 source citations. Each exact normalized quote is at least eight words and appears once at its named page or line. The checker uses the committed holdout digest.
- Negative checks rejected short, absent and duplicated quotes and a changed holdout. No retrieval, JVM or device test ran. The holdout was verified for evidence integrity only.
