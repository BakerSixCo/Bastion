---
id: page-view-1
lane: A
status: parked  # Claude is building this on claude/page-view-1 (owner 12-07: "as quickly and as accurately as possible")
order: 1
branch: claude/page-view-1
updated: 2026-12-07 06:55
---

# page-view-1: open the original PDF page with the passage highlighted (library method P4, Claude 12-04)

**Claude 12-06:** now on the critical path: every source card opens its original page with this view (`docs/source-cards-design.md`). Finish it from your WIP commit on `chatgpt/page-view-1` (rebase it on `origin/claude/hello-e9r4rq` first).

Library method, design 5: a result opens the **original page**, drawn by Android's `android.graphics.pdf.PdfRenderer`
(no new dependency), with the passage's boxes highlighted **only if the file's SHA-256 matches the pack's**; otherwise
the page opens with no highlight and says "This copy differs from the indexed one; highlight off". Today BASTION has
no page view (it shows extracted text), so this is new.
- Input: `PageTarget(path, sha256, page, boxes)`. `page` is the 1-based page of the file; each box is
  `[page, l, t, r, b]` in PDF points with the origin at the **bottom left** (Docling's `BOTTOMLEFT`, which Lane B's
  pack writer keeps). Convert with the page's height; a box may sit on the next page (a passage that runs over).
- Hash off the main thread with progress and cancel; cache the verified hash by (path, size, modified time) so a
  2,000-page PDF is hashed once, not on every open.
- Render at screen density into a pooled bitmap; pinch zoom and pan; previous/next page; keep memory bounded (one
  page plus neighbours; `PdfRenderer` allows one open page at a time). Show the printed page number when known.
- Wire it from the Library reader for kit PDFs with a "Show original page" action (page from the passage's existing
  page data if it has one; otherwise page 1). The search results are not changed in this task.
- Tests: JVM test for the coordinate conversion (bottom-left points to top-left pixels, rotated pages too);
  instrumented test that opens a 3-page fixture PDF, matches and mismatches the hash, and checks the highlight state.
  `RetrievalEvalTest` 13/13 and `ZimRetrievalEvalTest` 14/14 unchanged. Report what was tested on the emulator.

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)
