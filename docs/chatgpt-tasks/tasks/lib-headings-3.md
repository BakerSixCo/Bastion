---
id: lib-headings-3
lane: C
status: ready
order: 2
branch: chatgpt/lib-headings-3
updated: 2026-12-05 06:45
base: chatgpt/lib-headings-2
---

# lib-headings-3: fix the largest heading miss (Claude 12-05, after `lib-headings-2-fix`)

**Claude:** Branch from your fixed `chatgpt/lib-headings-2`.

The method needs at least 95% exact heading paths end to end; tuning is at 16/156. After the fix, the review's recount
puts **different heading** (81 of 156) first. Find why on the tuning split only: for each miss, is the right heading
in the Docling tree or the outline but not chosen (selection), absent from both (detection), or a gold problem (say
which, with the page)? Fix the largest cause in `headings.py` (Docling's tree first, the outline and the publisher's
numbering as checks; known methods, no per-document rules), and report tuning exact end to end by class, before and
after, with 5 examples per class. Tests for every rule you add. Do not score the holdout: Claude scores it once, as
the repaired second look named in `lib-headings-2-fix`. Python only; read cached Docling output, never start a
conversion.

(Moved from `lane-c-queue.md` on 2026-12-05; this file is the spec now.)
