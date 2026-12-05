---
id: lib-headings-3-fix
lane: C
status: fix
order: 1
branch: chatgpt/lib-headings-3
updated: 2026-12-05 07:52
---

# lib-headings-3-fix: the fixes from Claude's review of `lib-headings-3` (12-05)

`lib-headings-2` and its fix are blessed (merged `2ee05fcc`). `lib-headings-3` is real work: the independent review
reproduced tuning exact 16 -> 23 of 156, with no per-document rules and no sign the holdout was read. Four small fixes,
on your `chatgpt/lib-headings-3` branch (rebase it on `origin/claude/hello-e9r4rq` first):

1. **Remove the use of Docling's `level` above 1** (`tools/library/headings.py` ~lines 214-215). The method
   (`docs/library-method.md`, "The parser") treats layout-model levels as unreliable: the outline and the publisher's
   numbering build the tree. It never fires on the 12 cached tuning documents (every `section_header` is level 1)
   and has no test.
2. **Test the baseline-to-glyph-top offset** (`headings.py` ~lines 323-324): a printed 12-pt mark at its baseline
   wins a block whose top is about 9.6 pt higher; a top-aligned mark uses +3.
3. **Commit the selection/detection diagnosis script** that produced 69/12, 53/9 and 20/6, so those counts reproduce
   (the review's own leaf-key check got 66/15, 50/12, 19/7: same conclusion, different numbers; say which is right and
   why). Add 5 examples for "2b ancestor", now the largest class (58).
4. **2c must not call different numbers equal** (`tools/library/heading_audit.py` ~line 109): the `or ...spelling`
   clause makes "CHAPTER 3 GRIDS" vs "CHAPTER 4 GRIDS" and "4-1." vs "4-2." with the same title "2c spelling". Drop it,
   or allow it only when one side has no number; test both cases.

Tuning numbers must not change except through item 4 (report any change). Do not score the holdout.
