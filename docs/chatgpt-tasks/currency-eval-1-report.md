# Currency evaluation questions

The corpus contains 27 source-disagreement questions. There are 21 tuning questions and six frozen holdout questions. The holdout is pinned to LF on checkout to preserve its byte digest. The fixed seed is `20261204`. The split keeps questions about the same topic together, so similar cases cannot cross the split.

- Tuning corpus: `tools/model-eval/currency-questions.json`.
- Holdout: `tools/model-eval/currency-questions-holdout.json`.
- Holdout SHA-256: `48d6047ea48fb912be64485be54a1454a825e7dd38ad301409a336cfaf4b44df`.

Each case includes audience, civilian or military use, field or facility setting, and a gold source with its digest and exact passage location. Each competing source has a reason it should rank below gold for that question. Some comparisons involve two current sources with different instructions or scopes. In those cases the question specifies the relevant agency or setting. These cases test source selection and cannot resolve an unscoped disagreement. The corpus uses card conflict notes and the point reviews at `ae85bd4b`.

## Verification

Ran the checker in the installed PDFium Python environment from the Lane D worktree.

```powershell
& ../Bastion/tools/.venv-npu/Scripts/python.exe -I -B tools/model-eval/check_currency_quotes.py --kit ../Bastion/tools/kit --holdout-sha256 48d6047ea48fb912be64485be54a1454a825e7dd38ad301409a336cfaf4b44df
```

It verified 27 questions and 54 citations against exact file hashes and page or line locations. A temporary tuning-file test with an invented quotation failed, and an incorrect holdout digest failed. Two proposed cases without a verified source anchor were excluded before freezing the split. No retrieval ranking, JVM, or device run was performed. The frozen holdout was used only for integrity and citation verification.
