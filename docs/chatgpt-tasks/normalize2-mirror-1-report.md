# Normalize2 retrieval at 20,000 candidates

**No gains or regressions at 20,000.** Each of the 103 scored cases keeps its baseline verdict. Kit-3 remains 24/44 and kit coverage tuning remains 57/59. Two top-three file orders change.

## Scope and controls

**Tested on PC.** Both indexes were rebuilt against the same in-place `.textcache-pdfbox` Kit cache used for the device-faithful mirror. The input held 118 PDF caches and 27 direct-text files. The current extraction usability check rejects two PDFs in both runs, so each retrieval index contains 143 documents. The sorted cache manifest hashes UTF-8 lines of basename, tab, member SHA-256 and LF. Its digest is `2ff479ea850bbf6849eb3dcc18e0f88a5832fa8653867adb07b765cd02dc96d4`.

Both arms first run the current mirror port of `DocExtract.normalizePdf`, including U+FFFD replacement and the normal page joins. In the comparison arm only, the exact Lane C `apply_normalize2` runs once over the normalized document immediately before chunking. This keeps the production document boundary. Lane C's extraction audit used a page-level projection. The pinned prototype blob at origin `11797b4517821d3a0d5ebd0ee171007a3ca213fc` has SHA-256 `4f16e8f9079f3c031d589866efd1088207a3f74e894a68d82229deec23809fd5`.

Both replays use the 700-unit target, 1,000-unit chunk hard limit, regular body OR window at 20,000, normal five-passage selection, the integration historic filename list and the same four local reference ZIMs. This corpus represents the standalone kit files and the live lean-kit archives. Imported bundle PDF chunks from the older export are outside this raw-text rebuild. Markdown flags, page notes, and rare-term reservation are off for this pair.

Both allowed eval inputs use the exact expected library filename and normalized phrase in the same returned passage. The benchmark reads the kit questions and tuning inputs from the pinned integration revision.

| Input | SHA-256 |
| --- | --- |
| `kit-questions.json` | `55afa996364ae18390b1221c54dc900356e1796f0c42be1ce3e49746ae43609f` |
| `kit-coverage-v1.json` tuning | `f1f1da2f2b047d5013de31c5a3309bbb1db62a36816ae00676245e249bf56d4c` |

## Retrieval verdicts

| Eval input | Baseline hits | Normalization 2 hits | Gains | Regressions | Top-three file order changes |
| --- | ---: | ---: | --- | --- | ---: |
| Kit-3 | 24/44 | 24/44 | — | — | 1/52 |
| Kit coverage tuning | 57/59 | 57/59 | — | — | 1/67 |

Every scored case retains its baseline hit or miss verdict.

Top-three file order uses the first three distinct filenames in the selected passages. The order column includes the eight unscored cases in each corpus.

The two file changes were:

- Kit-3 `md01` stays a miss. The expected USCG marine-channel Markdown file moves from third to second among distinct filenames. Its returned passage changes from ordinal 0 to 25, and the expected phrase is absent in both.
- Tuning `kt12` is an unscored trap. The Navy Master Glossary enters the top three at rank two and the Meshtastic guide moves to fourth in the passage list. The scored totals exclude this trap.

## Index controls

The current pass yielded 71,453 chunks. Normalization 2 yielded 71,483 (+30). The prototype changed text for 87/116 admitted PDFs. 87 PDFs changed at least one chunk payload and 11 changed chunk count. Both database integrity checks passed, and the document rows and direct-text chunk payloads agree.

## Verification and reproduction

**Python compilation and vectors.** All three pinned Python sources compiled and all three focused upstream tests passed under Python 3.12.10. The mirror's own existing normalization composed with the new pass matched all 48 versioned vectors. The isolated existing retrieval fixture passed 13/13.

**PC run and correctness.** Both indexes were built and read through the ordinary mirror ranking path. `PRAGMA quick_check` passed on both. Every scored case uses the frozen input's expected filename and phrase. The run records changes in hit verdict separately from changes in selected file order.

**App compile and launch, device retrieval, and generated answers.** Untested in Lane B.

To reproduce, stage `tools/pdftext/normalize2.py` from the pinned revision in a temporary Python import directory. Create the baseline with `build_index.py --text-cache <kit>/.textcache-pdfbox --replace-replacement-chars`. For the second build, apply this wrapper with the same kit and cache paths. Run the same two inputs with `screen_study.study` at cap 20,000 and inject `historic_filenames` from the same revision's `android/app/src/main/assets/library/historic.json` into `TimedRetriever` for both variants.

```python
from unittest.mock import patch
import build_index
from normalize2 import apply_normalize2

current = build_index.normalize_pdf

def revised(text, *, replace_replacement_chars=False):
    normalized = current(text, replace_replacement_chars=replace_replacement_chars)
    return apply_normalize2(normalized)

with patch.object(build_index, "normalize_pdf", revised):
    build_index.build_index(kit, comparison, text_cache=cache,
                            replace_replacement_chars=True)
```
