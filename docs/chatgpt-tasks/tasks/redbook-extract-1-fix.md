---
id: redbook-extract-1-fix
lane: C
status: done  # blessed 12-10 (Claude): merged 52904b3f
order: 1
branch: chatgpt/redbook-extract-1-wip
updated: 2026-12-10 15:10
---

# redbook-extract-1-fix: convert with Docling, from the reader tree (review of `redbook-extract-1`, Claude 12-10)

Your report (`130e93bf`) is useful: it found why the WIP stopped. Changes to the spec, from it:

1. **Converter:** use Docling's HTML backend, already in the WIP and in the read-only venv
   (`$HOME/StudioProjects/Bastion/tools/.venv-docling`). It is a maintained converter, so it meets the spec's rule in
   place of `markdownify` or Pandoc. Use bs4 (in the venv) only for Word-noise cleanup before conversion.
2. **Source of the text:** convert the reader tree's HTML (`rawContent` and node bodies). Use the 1,499 search sections
   and their fragments only as a coverage check: every section ID either has reader text or is listed with the reason.
3. **Order:** sort chapters and annexes by their numbers (the index's order is lexical: 1, 10, 11, 12, 2), then the
   S summary of changes.
4. **Text check:** measure "no text lost" against the visible text of the reader HTML you converted, not the search
   fragments; keep the 20 paragraph and 5 table comparisons.
5. **Report:** no absolute path under the user folder and no user name (the current report has one in its command
   block): write `$HOME`. Replace the report; the earlier one stays in the branch history.

Everything else in `redbook-extract-1` stands: the output `.md` is a managed asset (write it inside your worktree's
`tools/kit/library/files/...`, never commit it), unit tests for the span finder, one script and one report.
