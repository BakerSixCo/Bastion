---
id: lib-headings-4
lane: C
status: ready
order: 2
branch: chatgpt/lib-headings-4
updated: 2026-12-05 07:52
base: chatgpt/lib-headings-3
---

# lib-headings-4: wrong ancestors and false headings (Claude 12-05, after `lib-headings-3-fix`)

Tuning is 23/156 exact against a 95% gate. The largest class is now **2b ancestor** (58). The review found what drives it:
a document-title root ("HHS MATERNAL-CHILD..." on 17 passages; "Home Canning / Complete Guide to"), and missing
parents in USCG, Mending and Butter. Separately, 4 passages that were exact are lost (Planning p.8 twice, Analgesia p.9
twice) to false headings that both Docling and bold print flag: a bold callout sentence and the run-in label "Initial
drip dose:". The outline lists neither.

Standard method (`docs/library-method.md`): the document's own outline and the publisher's numbering decide the tree;
Docling proposes headings. So: (1) never make the document title a section ancestor unless the outline does;
(2) when the outline exists, a Docling or bold-print heading that the outline does not list and that has no publisher
number is not a heading (a run-in label ending in ":" never is); (3) find why parents go missing in USCG, Mending and
Butter (detection or selection) and fix the larger cause. Also: FM 3-25.26 "Chapter 4 / GRIDS" is still split into two
levels (the chapter title printed on two lines is one heading), and the hard-coded Home Canning path in
`heading_audit.py` goes (no per-document rules anywhere).

Tuning only, by class, before and after, 5 examples per class; tests for every rule; do not score the holdout. Branch
from your fixed `chatgpt/lib-headings-3`. FM 3-25.26 has no Docling cache: say what that costs, do not start a
conversion.
