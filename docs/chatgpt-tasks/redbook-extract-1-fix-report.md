# Redbook extraction fix report

Updated `tools/kb-research/redbook.py` to extract the June 2025 reader tree from the pinned offline bundle. Docling converts the reader prose, and Beautiful Soup removes Word markup before conversion. The search index supplies coverage IDs and heading-depth checks. This report replaces `docs/chatgpt-tasks/redbook-extract-1-report.md`.

The generated managed asset is `tools/kit/library/files/Electronics, radio & computing/NTIA Redbook (June 2025 Edition).md`.

## Verification

| Check | Status | Result |
| --- | --- | --- |
| Input integrity | Tested by the extractor’s SHA-256 gate and `Get-FileHash -Algorithm SHA256` on the companion HTML | `index-WCdN65AX.js` matched `f101aa90f5490c5e4acd28c85d871471912fdef9820e6696c62c81a2a010a762`. `index.html` matched `30951592c22c37d49bf200e705d74c6e1edd5f524c7542e1255f71a9af10373b`. |
| Python compile | Tested with `python -I` and `compile(Path(...).read_bytes(), ..., 'exec')` | Passed on Python 3.12.10. |
| Tokenizer | Tested with `python -I tools/kb-research/redbook.py --self-test` | Four tests passed. They cover nested delimiters, exact span ends, JS escape cooking, and rejection of malformed, interpolated, ambiguous, or nonliteral inputs. |
| Offline CLI | Tested with the command below | Exit 0. The UTF-8 asset is 3,437,563 bytes with SHA-256 `ce64e5f39199460b4bd8990f0918d051d2faaf8efc848f31b52fb45ffc6b3958`. |
| Section coverage and order | Tested by the extractor and a separate read of the saved Markdown | Each of 1,499 search IDs occurs once. Of those, 556 match reader nodes and 942 match visible HTML locations. The capture gap for `S-2` is recorded in the asset. The reader yielded 1,749 nodes, 1,597 headings, and 1,687 bodies with output. Chapters 1–12 precede annexes A–O and the Summary of Changes marker. |
| Text retention | Tested by rendering the assembled Markdown with markdown-it and comparing visible text to the reader HTML | All 2,061,902 non-whitespace reader-body characters matched in order. The asset passed a separate check for residual Word `mso-` styles and `o:p` tags. |
| Tables and prose | Tested by comparing rendered cell matrices and body text to the cleaned reader HTML | 165 tables rendered as pipe Markdown and 143 kept HTML to preserve their structure or inline markup. 625 prose blocks in 537 reader nodes kept cleaned HTML after Docling’s Markdown changed visible text or inline markup. |
| Footnotes | Tested by checking the rendered and saved anchor targets | All 152 definitions were retained. 192 references target 149 definitions, with one working backlink per linked definition. The three definitions without a captured reference retain their text. |
| Managed asset | Tested with `git check-ignore` and `git ls-files` | The generated asset is ignored under `tools/kit/.gitignore` and absent from the tracked file list. |

```powershell
$python = Join-Path $HOME 'StudioProjects/Bastion/tools/.venv-docling/Scripts/python.exe'
$bundle = Join-Path $HOME 'StudioProjects/Bastion/tools/kit/library/incoming/redbook/index-WCdN65AX.js'
$asset = 'tools/kit/library/files/Electronics, radio & computing/NTIA Redbook (June 2025 Edition).md'
& $python -I -B tools/kb-research/redbook.py $bundle $asset
```

## Capture gaps

- **Tested by inspecting the saved literals.** `S-2` is the only search ID without reader text. Its 47 search fragments had no reader body in the capture. The output includes a Summary of Changes heading and a coverage comment that records the reason.
- **Tested by inspecting reader node `4-1-3-0` and the app code.** The node has an empty body. The app fetches `/json/preRenderedTableOfAllocations-from-xml.html` and `/json/preRenderedChapter4Footnotes.html` separately. Those runtime files were outside the captured inputs. The bundled allocation notes were included.
- **Not tested.** Figure appearance, the separately fetched reader views, and Android library import. Inline image alternative text was included when present.

## Sampled comparisons

**Tested by the extractor using seed `120425`.** It compared 20 paragraphs sampled from 9,803 eligible reader paragraphs and five tables sampled from 308 top-level tables. Paragraph fingerprints cover visible non-whitespace text. Table fingerprints cover the ordered rows and cells after the same normalization. Each pair was checked for exact equality before printing its SHA-256 prefixes.

| Reader node | Paragraph | Characters | Source SHA-256 prefix | Output SHA-256 prefix |
| --- | ---: | ---: | --- | --- |
| `K-17` | 153 | 131 | `036612009510486e` | `036612009510486e` |
| `5-15` | 1 | 356 | `db8dd572e2b1835a` | `db8dd572e2b1835a` |
| `8-68` | 20 | 45 | `d6ed1b518e9f6223` | `d6ed1b518e9f6223` |
| `3-24` | 14 | 410 | `fa3aac5a9104b2ba` | `fa3aac5a9104b2ba` |
| `9-29` | 194 | 154 | `b0ad0ad072697c78` | `b0ad0ad072697c78` |
| `3-42` | 89 | 33 | `3898defcd1263436` | `3898defcd1263436` |
| `4-31` | 19 | 177 | `c1909f20aa2ea89f` | `c1909f20aa2ea89f` |
| `4-137` | 8 | 37 | `42e44c31cb1233b3` | `42e44c31cb1233b3` |
| `9-29` | 829 | 24 | `a5cc9eab22b8e96e` | `a5cc9eab22b8e96e` |
| `5-31` | 136 | 78 | `9e5eff324ea3d7ef` | `9e5eff324ea3d7ef` |
| `9-29` | 1577 | 112 | `84e4eb2958cd3d96` | `84e4eb2958cd3d96` |
| `3-42` | 52 | 24 | `c092cd6bcd860e6d` | `c092cd6bcd860e6d` |
| `8-86` | 3 | 56 | `533dbd6e9039f1b2` | `533dbd6e9039f1b2` |
| `4-839` | 8 | 242 | `33470ec7a58d138b` | `33470ec7a58d138b` |
| `4-499` | 1 | 239 | `0310850304fb7bb6` | `0310850304fb7bb6` |
| `9-26` | 4 | 14 | `7c7b325fd1aa9974` | `7c7b325fd1aa9974` |
| `9-29` | 643 | 40 | `590cc008fba60ebe` | `590cc008fba60ebe` |
| `A-2` | 17 | 389 | `e8623477c64ecbd1` | `e8623477c64ecbd1` |
| `8-20` | 6 | 38 | `07a2371604e791f8` | `07a2371604e791f8` |
| `4-31` | 5 | 117 | `17f1b6d6ab812f81` | `17f1b6d6ab812f81` |

| Reader node | Table | Format | Rows | Cells per row | Source SHA-256 prefix | Output SHA-256 prefix |
| --- | ---: | --- | ---: | --- | --- | --- |
| `3-37` | 6 | Pipe | 36 | 3 | `832ae7083f2ef6be` | `832ae7083f2ef6be` |
| `J-8` | 3 | HTML | 6 | 2–4 | `95adf01187ab172b` | `95adf01187ab172b` |
| `K-17` | 3 | Pipe | 12 | 3 | `1bccf5156b66eb8d` | `1bccf5156b66eb8d` |
| `3-35` | 4 | HTML | 6 | 1–4 | `f1e75e9b863fa1e6` | `f1e75e9b863fa1e6` |
| `7-26` | 1 | HTML | 11 | 3–4 | `ece44ea14dfbde05` | `ece44ea14dfbde05` |
