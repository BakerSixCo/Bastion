# page-view-1 report: the original PDF page, highlighted only on the indexed copy

Done by Claude (the ChatGPT lane is parked), on branch `claude/page-view-1` from `claude/hello-e9r4rq` (e45045cf).
Spec: `docs/chatgpt-tasks/tasks/page-view-1.md`; library method design 5; pack format `docs/library-pack-format.md`.

## Result

| What | Status | How it was tested |
|---|---|---|
| Compile (app, JVM tests, device tests) | passes | Gradle `assembleDebug`, `assembleDebugAndroidTest`, `testDebugUnitTest` |
| Lint (`lintDebug`, warnings are errors) | no new issues; baseline unchanged | Gradle |
| Coordinate conversion (bottom-left points to top-left pixels, crop box, all four turns) | correct | JVM `PageTargetTest` (6 tests) **and** on the emulator against Android's own renderer (`OriginalPdfTest`) |
| Copy check: SHA-256, progress, cancel, cache by (path, size, modified time) | correct | JVM `PageHashesTest` (5 tests) |
| Zoom and pan maths | correct | JVM `PageLayoutTest` (4 tests) |
| Page view: match lights the boxes, mismatch says "This copy differs from the indexed one; highlight off" | correct | tested on emulator: `OriginalPdfTest` (4) and `OriginalPdfScreenUiTest` (2), 6/6 pass |
| "Show original page" in the Library reader | works | tested on emulator by hand (NOAA U.S. Chart No. 1, 109 MB, 134 pages) and by `OriginalPdfTest.libraryFindsTheOriginalOfAnImportedPdf` |
| App launch | launches | tested on emulator (AVD `Medium_Phone_API_37.0`) |
| `RetrievalEvalTest` | **13/13** | tested on emulator |
| `ZimRetrievalEvalTest` | **13/14**, unchanged from the base | tested on emulator; see below |
| All JVM tests | 457 run: 453 pass, 3 skipped, 1 fails for an outside reason | `PodLiveSimTest` needs the PC's mesh simulator, which another client held (see below) |
| Physical phone | not tested | |

## What was built

- `data/PageTarget.kt`: `PageTarget(path, sha256, page, boxes, printed)`, `PageBox` (the pack's `[page, l, t, r, b]`),
  `PageGeometry` (crop box clipped to the media box, `/Rotate`), and `PageBox.toDisplay`: move to the crop box's
  top-left corner (flipping y), turn clockwise by `/Rotate`, scale. These are the same steps as pdfium's display matrix, so
  the box lands where Android draws the text. `PageHighlights.on` returns boxes **only** for a verified copy whose
  page geometry is known. `continuesOn` finds a passage that runs onto the next page.
- `data/PageHashes.kt`: SHA-256 in 256 KB blocks on `Dispatchers.IO`, at most 200 progress steps, cancellable at every
  block. It rejects a file that changed while it was being read. Results are cached by `FileFingerprint(path, size,
  modified)`. A `Matches` result holds only while the file keeps that fingerprint, and the screen checks this again on
  every page.
- `data/OriginalPdf.kt`:
  - `OriginalPdf` wraps `android.graphics.pdf.PdfRenderer`, so no new dependency. It keeps one open page at a time,
    and every call is synchronized. It renders a whole page at screen size into a pooled bitmap (capped at 8 MP), or
    the part of a zoomed page that a viewport shows, so zoomed text stays sharp without a page-sized bitmap.
  - `PdfFacts` reads, with PdfBox (already in the APK; 8 MB in memory, the rest in a temp file), each page's crop box
    and `/Rotate` and the PDF's printed page labels. PdfRenderer gives neither.
  - `StoredHashCache` keeps digests across restarts in the private prefs file `page_hashes`. That file is not on
    `AppLock.KEEP_PREFS`, so the wipe PIN erases it.
- `ui/OriginalPdfScreen.kt`:
  - The page opens at once. The copy check runs beside it with a progress bar and a "Stop check" button, and only the
    highlight waits for the check.
  - Each other outcome has its own line:
    - a mismatch: "This copy differs from the indexed one; highlight off";
    - a stopped check: "Copy not checked; highlight off";
    - a file that cannot be read: "This copy could not be checked; highlight off";
    - a file that changed after the check: "This copy changed after it was checked; highlight off";
    - an unreadable page layout: "Highlight off: this PDF's page layout could not be read".
  - Pinch zoom (1 to 8x, about the fingers), drag, and double tap. Previous and Next buttons.
  - "Page n of N · printed page x": the pack's label, otherwise the PDF's own.
  - "The passage continues on page n." and "Go to the passage (page n)".
  - Memory stays bounded: the page and its two neighbours at screen size, plus two screen-sized bitmaps for the sharp
    zoomed view. All renderer work runs in one coroutine.
  - The page's content description says how many areas are highlighted, so the state is announced and testable.
- `ui/PageLayout.kt`: the zoom and pan arithmetic. The page stays centred while it fits the screen, and can never be
  dragged off it.
- `LibraryStore.originalPage(id)` and `ReaderScreen` "Show original page", for:
  - kit PDFs in a docs folder or its `reference/` subfolder;
  - the preserved original of a PDF imported with the file picker.

  Notes, text files and PDFs read from inside a ZIM bundle have no file on disk and get no button. Library passages
  carry no page data yet, so the reader opens page 1 with no boxes, as the spec says. The search results are not
  changed.

## What was reused from the WIP (e8cf0297) and what changed

Kept:
- the rotation maths (it was right);
- the `(path, size, mtime)` fingerprint;
- the PdfBox source of crop box, rotation and page labels;
- the pooled bitmap;
- the fingerprint re-check at render time;
- the reader wiring.

Fixed:
- **`originalPage` never matched.** It compared the whole provenance string with `DOCS_PROVENANCE`, but stored
  provenance is "From BASTION's docs folder · PDF text layer extracted · date · SHA-256 …". It now compares the prefix.
- **The crop-box origin was ignored.** The pack's boxes are native points; the format says "The page viewer uses the
  source PDF's own transform for crop and rotation". A page whose crop box does not start at (0, 0) would have been
  highlighted off target.
- **The cache was memory-only, and the page waited for the hash.** A 109 MB PDF was hashed on every open before
  anything showed. Now the page shows first and the digest is stored.

Added: zoomed rendering and neighbour pages.

## Tested on the emulator

- **`OriginalPdfTest`** uses a made-up 3-page PDF (`FixturePdf`, written byte by byte, black rectangles only):
  - page 1 is plain;
  - page 2 has crop box [20 30 180 280] inside a [0 0 200 300] media box;
  - page 3 has `/Rotate 90`;
  - the printed labels are i, ii and 7.

  What it checks:
  - On each page, the converted box's centre and inside corners are on the black rectangle that **PdfRenderer drew**,
    and the pixels 3 px outside each edge are white. It checks this at fit size, and at 4x through the zoomed
    `renderView` on the turned page.
  - The hash matches, so pages 2 and 3 of a passage that runs over are both highlighted. A wrong digest gives
    `Differs` and no highlight.
  - An imported PDF's original is found and matches its digest. A note and an unknown id get none.
- **`OriginalPdfScreenUiTest`** (Compose) runs on the same fixture:
  - Matching copy:
    1. The page is announced "Page 2 of 3, 1 highlighted area(s)", with "The passage continues on page 3." and
       "Page 2 of 3 · printed page ii".
    2. Next: page 3 is highlighted, "printed page 7".
    3. Previous twice: page 1, no highlight.
    4. "Go to the passage (page 2)" goes back to page 2.
  - Wrong digest: the exact mismatch sentence shows, and pages 2 and 3 say "no highlight".
- **By hand.** The screenshots were taken with `adb screencap`, checked, and not committed.
  1. Library, then NOAA U.S. Chart No. 1 (109 MB, 134 pages), then the reader. Its header shows the provenance line
     with "Show original page" under it.
  2. Tapping it opened "Original page" with the document title, and page 1 of the landscape chart, fitted and centred
     on a grey background.
  3. The title bar read "Checking this copy against the indexed one… 36%" with "Stop check". About 5 s later the line
     disappeared: the copy matched, and with no boxes there is nothing more to say.
  4. The bottom row read "Previous" (disabled), "Page 1 of 134" and "Next".
  5. Double tap zoomed to 2.5x about the tap. The text was sharp at that zoom (the zoomed view is rendered, not a
     stretched bitmap).
  6. A drag moved the page and stopped at its left edge.
- **Defect found by hand and fixed before commit.** For a moment after the check finished, the screen said "This copy
  changed after it was checked". The page state had not caught up with the check yet. The status now waits until the
  page was worked out against the same check.

## Evals and other suites

- `RetrievalEvalTest`: SUMMARY hits=13/13.
- `ZimRetrievalEvalTest`: SUMMARY hits=13/14, avgChars=2259, on `wikipedia_en_medicine_nopic_2026-10.zim`. The miss
  is "What is the compression rate for CPR". The base branch has the same result: the same miss, the same avgChars
  and the same article and section lists are recorded on this ZIM in `zim-mirror-parity-1-report.md` and
  `zim-articles-1-report.md`. This task changes no retrieval code, so the eval is unchanged. 14/14 is not reached on
  this ZIM by the base either.
- JVM tests: everything passes except `PodLiveSimTest.aChannelMessageReachesTheOtherRadioWithTheSendersNodeNumber`
  ("simulator closed the link"). The PC's simulated radio on port 4403 already had another client connected, and
  meshtasticd serves one client at a time. No mesh code was touched.

## Seen while testing (not caused by this task)

The emulator was under heavy load and swapping: about 270 MB free of 4 GB, load average about 10, and system_server
skipping frames. During the manual tests BASTION showed "isn't responding" several times:
- once in the existing reader laying out the Chart's text (up to 400,000 characters in one `Text` on the main thread);
- once at app start, with the main thread in `kotlin.random.Random.<clinit>` under the swapping emulator.

None of the stacks were in the page-view code. Laying out a 400,000-character reader text on the main thread is a
known risk worth its own task: a lazy or paged reader.

## Gaps (not done here)

- Library passages have no page or box data yet, so the reader cannot open the passage's own page. That needs the
  pack: `source-list-phone-1` uses `PageTarget` with the card's `pages`, `printed` and `boxes`.
- No jump to a page number, no thumbnails, no search inside the page.
- The physical phone (S24+) is not tested. The hash speed and the memory figures there are not measured.
