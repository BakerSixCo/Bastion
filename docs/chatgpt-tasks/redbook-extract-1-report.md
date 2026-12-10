# redbook-extract-1 report

**Blocked.** The spec requires `markdownify` or Pandoc for HTML conversion. Both were absent from the supplied Python environments and the local paths searched. The existing WIP uses Docling. The HTML in the saved bundle lives in a separate reader tree with partial ID overlap with the 1,499 search sections. The WIP extractor is unchanged and the managed Markdown file was not generated.

## Verification

| Check | Status | Evidence |
| --- | --- | --- |
| Captured inputs | Tested with `Get-FileHash -Algorithm SHA256` | The 76,008,468-byte `index-WCdN65AX.js` matches `f101aa90f5490c5e4acd28c85d871471912fdef9820e6696c62c81a2a010a762`. The companion `index.html` hashes to `30951592c22c37d49bf200e705d74c6e1edd5f524c7542e1255f71a9af10373b`. |
| Converter availability | Tested with `importlib.util.find_spec` and `shutil.which` under `python -I` and the read-only Docling venv, plus a filename search under the user profile, Program Files and ProgramData and a check of accessible pip archives | Both interpreters lacked `markdownify`. Pandoc was absent from PATH. The local search found only Vim's Pandoc syntax and compiler definitions. The pip cache search returned no matching archive. The venv had Beautiful Soup, markdown-it and Docling. |
| Compile | Tested with `python -I` and `compile(Path(...).read_bytes(), ..., "exec")` | `tools/kb-research/redbook.py` compiled in memory on Python 3.12.10. |
| Tokenizer span finder | Tested with four temporary `unittest` cases piped to `python -I -` using `runpy.run_path` | All four passed. They covered bracket-like HTML and escaped delimiters, an exact exclusive end, escaped UTF-16 pairs and CRLF continuation, rejection of malformed or interpolated templates, and rejection of ambiguous or nonliteral `JSON.parse` arguments. |
| CLI run | Tested using the command below | The WIP parsed the bundle and exited 1 with `unexpected indexed chapter/annex order` before conversion. The index starts with chapters `1, 10, 11, 12, 2` while the reader's chapter objects occur in numeric order. |
| Source section coverage | Tested with `python -I -`, `runpy.run_path` and the WIP's `locate_sections`, `html_sections` and `raw_attachments` | The search array contained 1,499 distinct section IDs and 19,565 distinct fragment IDs, with no overlap between those sets. The reader trees returned 1,749 unique node IDs, 556 of which matched search section IDs. There were 1,140 additional reader nodes with a body, all assigned an indexed ancestor by the WIP. |
| Output correctness | Not tested | No Markdown asset was generated. Output section and fragment uniqueness, heading order, visible-character parity, footnote preservation, table formats, and the 20 paragraph and 5 table comparisons remain unverified. |

```powershell
& 'C:/Users/ccie5/StudioProjects/Bastion/tools/.venv-docling/Scripts/python.exe' -I `
  tools/kb-research/redbook.py `
  'C:/Users/ccie5/StudioProjects/Bastion/tools/kit/library/incoming/redbook/index-WCdN65AX.js' `
  'tools/kit/library/files/Electronics, radio & computing/NTIA Redbook (June 2025 Edition).md'
```

**Tested by inspecting the decoded literals.** Only one of the 19,565 search fragments starts with `<` after trimming leading whitespace. Section `1-2`, for example, has plain-text search fragments and a separate 35,943-character `rawContent` string in the reader tree. Chapter 4 accounts for 971 search records, with only 29 exact section ID matches in its reader tree. A conversion needs to account for these two representations when measuring text preservation.

**Tested by searching the bundle for the June 2025 summary and fragment IDs.** `S-2` is the only indexed section under the `S-1` heading and contains 47 plain-text fragments. Two sampled summary fragment IDs, `S-2-250` and `S-2-73`, occurred only in the search array. The separately named Summary of Changes PDF in the bundle is the January 2023 revision. The saved input did not establish the original June 2025 summary layout, so its table structure and footnotes remain unverified.

**Tested with `git status` and an output path check.** This report is the only delivered change. The extractor remains at the handed-off WIP, and the managed Markdown path is absent. `git add` received a permission error on the linked worktree's `index.lock`, so the report commit uses a temporary index and an update to the lane branch ref.
