# source-list-phone-1 report: Ask lists source cards and the user picks

Done by Claude (the ChatGPT lane is parked), on branch `claude/source-list-phone-1` from `claude/page-view-1`
(e84ad5bb). Spec: `docs/chatgpt-tasks/tasks/source-list-phone-1.md`. Design: `docs/source-cards-design.md`, "On the
phone: the user chooses". Card format: `source-cards-1`.

There was one change from the main session on 12-07. The single "Current as of <lastReviewed>" line became two dates:
- "Checked current <retrieved>";
- "Publisher last reviewed <lastReviewed>", shown only when the page prints one.

The stale banner reads "Not checked as current since <retrieved>" once `recheckBy` (`retrieved` plus 12 months) has
passed.

## Result

| What | Status | How it was tested |
|---|---|---|
| Compile (app, JVM tests, device tests) | passes | Gradle `assembleDebug`, `assembleDebugAndroidTest`, `testDebugUnitTest` |
| Lint (`lintDebug`, warnings are errors) | no new issues; baseline unchanged | Gradle |
| No candidate is ever opened automatically, even when only one is left | correct | JVM `SourceCardsTest` and tested on emulator (`SourceListUiTest`, and by hand in Ask) |
| No-match state: "No matching source found" with the library results below | correct | JVM; tested on emulator (UI test and by hand) |
| Stale banner, around its date boundary | correct | JVM: none on `recheckBy`, the banner from the day after; tested on emulator: on the entry and on the card |
| Two dates; no "Publisher last reviewed" line when the page prints none | correct | JVM and tested on emulator |
| A non-lay medical card is never listed | correct | JVM (through the store and directly), tested on emulator (UI test, and by hand: refused and named) |
| Opened card: banner, inherited block under its own heading path, rows verbatim, table whole | correct | tested on emulator (UI test and by hand) |
| "Open the page": PDF page with the section highlighted / saved web page with its headings | works | tested on emulator (UI test and by hand) |
| Airplane mode | works | tested on emulator by hand: list, card and both page views with airplane mode on |
| App launch | launches | tested on emulator (AVD `Medium_Phone_API_37.0`) |
| `RetrievalEvalTest` | **13/13** | tested on emulator |
| `ZimRetrievalEvalTest` | **13/14**, unchanged from the base | tested on emulator; see below |
| All JVM tests | 475 run: 472 pass, 3 skipped, 0 fail (a second run: 1 fail, `PodLiveSimTest`, for an outside reason) | Gradle; includes `MeshAutoResponderTest` and the radio card evals (radio code untouched); see below |
| Physical phone | not tested | |

## What was built

- **`ai/SourceCards.kt`.**
  - **`SourceCard`** has `source-cards-1`'s fields: `id, doc, sha256, edition, audience, rights, path, pages, printed,
    boxes, words, inherited, rows, label, see_also, asks`.
    - **Fields added from the register.** It also carries `publisher`, `document`, `subjects`, an optional
      `audienceStated` (for example "soldiers") and the three dates `retrieved`, `lastReviewed` (nullable) and
      `recheckBy`. The builder (`source-cards-2`) needs to write these.
    - **`doc`.** This is the file's path inside BASTION's media folder: the pack's `docs/...pdf`, or a saved
      `.html` page.
  - **`SourceCardRules`** is the phone's own fail-closed re-check. Any problem refuses the card, and the reason is
    shown in debug builds. It refuses a card when:
    - the source audience is `clinician`;
    - the card is medical (by the register's subject areas, the same set as `tools/library/overlap.py`, which a test
      keeps equal) and the source is not lay. Unknown subjects count as medical;
    - the rights basis is missing;
    - the label is not `current` or `only-source`;
    - `recheckBy` is before `retrieved` or more than 12 months after it, or `lastReviewed` is after `retrieved`;
    - the SHA-256 is not 64 hex digits;
    - the path is not a plain path inside the folder;
    - the file is neither a PDF nor an HTML page;
    - the rows are empty;
    - an inherited row has no path;
    - `printed` is not parallel to `pages`, or a box is on a page the card does not list;
    - the id is a duplicate.
  - **`SourceShortlist`** uses the existing `CardRouter.candidates` (BM25 over the title and `asks`) and then
    `CardRouter.subjectMatches(useListedQuestions = true)`. It keeps at most 5, with lay sources listed first. It uses
    code only, no model, so it works on every phone.
  - **`SourceView`** holds the list and the card the user opened. `search` always starts with nothing open; only
    `open(id)` from a tap opens a card, and only a listed card or one the open card names under `see_also`.
  - **`SourceText`** holds every line exactly as shown.
  - **`SourceCardStore`** works in debug builds only (`SourceCardPolicy.enabled = BuildConfig.DEBUG`, like
    `AiAnswerPolicy`). It reads `.json` cards from `Android/media/com.bastion.terminal/source-cards-test/`, fresh on
    each search, and marks them "TEST SOURCE CARD — NOT A REAL SOURCE". Release builds read nothing. No card file
    ships.
- **`ui/SourceCardViews.kt`.**
  - **`SourceChoices`** shows the list. Each entry has its title, publisher, audience ("For the public" or "Written
    for soldiers"), "Edition …", "Checked current …", "Publisher last reviewed …" when known, and the stale banner.
  - **`SourceCardScreen`** shows the opened card:
    - the stale banner;
    - the heading path and title;
    - the banner "From <publisher>, <document>, <edition>, page <n>. The publisher's text, unchanged.";
    - the audience, edition, dates and credit;
    - "Open the page";
    - the inherited rows in a separate outlined block labelled with their own heading path;
    - every row verbatim.

    A table is drawn as a grid only when its cells say exactly what its text says. Otherwise the text is shown as it
    is, and nothing is cut either way. The card's file is found off the main thread. A missing file says so instead of
    offering the button.
  - **`SavedPageScreen`** shows a saved web page's whole text with its headings, opened at the card's heading. It
    checks the copy's SHA-256 against the card's ("This copy is the one the card was made from." / "This copy differs
    from the indexed one."). Back and the check stay in view while the page scrolls.
- **PDF pages** use `page-view-1`'s `OriginalPdfScreen`. It opens a `PageTarget` with the card's first page, its boxes
  and its printed labels, so the section is highlighted only on a verified copy.
- **`kiwix/HtmlText.extract(html, whole = true)`** keeps everything a saved page says. The default, used for ZIM
  indexing, is unchanged.
- **Ask.** `AskSession.search` builds the list after the library search. `AskScreen` shows it above the library
  results. An opened card takes Ask's place until Back, which returns to the list where it was. The radio responder,
  `CardRouter`'s defaults and the verified-card path are not touched.

## Tested on the emulator

- **`SourceListUiTest`** (Compose, 4/4 pass) uses 3 made-up fixtures:
  - a lay first-aid card from the 3-page fixture PDF of `page-view-1`, pages 2–3, with an inherited warning and a
    table;
  - a stale trained-audience card ("soldiers") from a saved web page, with no `lastReviewed`;
  - a trained-audience medical card.

  What it checks:
  1. "how do I cool a burn" lists one card with all five lines. Its text and banner are absent until it is tapped,
     and the medical trained card is absent.
  2. The tapped card shows the exact banner, the inherited block's path label, the warning, the row and the table.
  3. "Open the page" shows "Page 2 of 3, 1 highlighted area(s)" and "printed page ii". Back returns to the card, then
     to the list.
  4. The fire question shows "Written for soldiers", "Checked current 1 October 2025", the stale banner and no
     "Publisher last reviewed" line, on the entry and the card. Its page opens as the saved page, checked against its
     digest, with the heading and text and without the site chrome.
  5. A question nothing covers, and the tourniquet question that only the trained medical card's asks match, both
     show "No matching source found".
- **By hand in the real Ask tab.** The fixtures were pushed to the test folder, checked with `adb screencap` and
  `uiautomator`, and removed afterwards. No screenshots were committed.
  1. "how do I cool a burn" showed a red line, "1 test source card(s) refused: fx-tq-trained.json: fx-tq-trained:
     medical, but not a lay-audience source". Under it came "Sources that may cover this. Open the one that fits your
     situation:" and a single grey entry: the red TEST line, "1-2 Cooling a fake burn" in green, "Fixture Agency
     (fake)", "For the public", "Edition 2026-01-15", "Checked current 2 November 2026" and "Publisher last reviewed
     1 June 2025". Below it was the existing answer button and "Sources (5)" from the real library, WikiMed's Burn
     article first. Nothing was opened.
  2. Tapping the entry opened the card. "← Back to the list" was at the top, then the TEST line, "Chapter 1 Fake
     fixture chapter" and the title. A green banner read "From Fixture Agency (fake), Fixture Handbook (fake),
     2026-01-15, pages ii–7. The publisher's text, unchanged.", followed by the audience, edition, the two dates and
     "Credit: Fixture Agency (fake)". Then came "Open the page", an outlined grey block headed "Chapter 1 Fake fixture
     chapter › 1-0 Fake general warnings" with the fake warning, the row, and a two-column table with borders.
  3. "Open the page" showed "Original page / Fixture Handbook (fake)" with "The passage continues on page 3.". The
     cropped page 2 showed its rectangle highlighted in amber with an orange edge, above "Page 2 of 3 · printed page
     ii". The first render took about 4 s on the loaded emulator.
  4. System Back went to the card, then to the list at the same scroll position.
  5. **Airplane mode on** (the status bar showed the plane). "how do I build a signal fire" listed "3-1 Building a fake
     signal fire", "Fixture Service (fake)", "Written for soldiers", "Edition 2025-09-30", "Checked current 1 October
     2025" and a peach banner "Not checked as current since 1 October 2025", with no "Publisher last reviewed" line.
     The card showed the same banner above its title. "Open the page" showed "Saved page" and "This copy is the one
     the card was made from.", then the page's headings and text. Airplane mode was turned off again afterwards.

## Evals and other suites

- `RetrievalEvalTest`: SUMMARY hits=13/13, avgChars=793.
- `ZimRetrievalEvalTest`: SUMMARY hits=13/14, avgChars=2259, on `wikipedia_en_medicine_nopic_2026-10.zim`. The miss
  is "What is the compression rate for CPR". The base, and `page-view-1`, show the same miss and the same avgChars on
  this ZIM (see `page-view-1-report.md`). The source list runs after retrieval and changes none of it, so the eval is
  unchanged. 14/14 is not reached on this ZIM by the base either.
- `OriginalPdfTest` (4) and `OriginalPdfScreenUiTest` (2) were run again after the change: all 6 pass, 10/10 together
  with `SourceListUiTest`.
- JVM: 475 tests, including the 17 new tests in `SourceCardsTest`, the new whole-page test in `HtmlTextTest`, and the
  radio responder's suites, which pass unchanged.
  - The first full run passed everything: 0 failures, 3 skipped.
  - A second run on the final commit failed only
    `PodLiveSimTest.aChannelMessageReachesTheOtherRadioWithTheSendersNodeNumber`, with "simulator closed the link".
    That is the same message as in `page-view-1`. The test needs the PC's simulated radio, and meshtasticd serves one
    client at a time; the cause on this run was not traced further. The first run passed, and no mesh code was
    touched.

## Choices and why

- **The list never opens a card**, even with one candidate (design: "BASTION never shows one card as the answer").
  The state type makes it structural: a search result has nothing open.
- **No model in the list**, so it works on phones under 12 GB, with no model installed, and in airplane mode.
  `CardRouter.candidates` and the subject check are the existing, measured code.
- **The phone re-checks every card** and refuses on any doubt, like `FlowStore` re-checks flows. A card the PC
  builder wrongly passed still cannot be listed: a non-lay medical card, a clinician source, unknown rights, a stale
  label, or a recheck date more than 12 months out.
- **Exact text only.** Tables become a grid only when the cells equal the text, word for word. Everything else
  shows the row text unchanged.

## Gaps and open questions

- **The builder must add fields.** `source-cards-1`'s field list does not include `publisher`, `document`,
  `subjects`, `audienceStated`, `retrieved`, `lastReviewed` or `recheckBy`. The phone needs them, from the register;
  `source-cards-2` should add them, or ship a register file the phone joins on `doc`.
- **Where saved HTML pages live on the phone** is not decided. The card's `doc` is any plain path inside BASTION's
  media folder (phone or SD card).
- **A debug build with no cards in the test folder** says "No matching source found" on every search, which is true
  but noisy. Release builds show nothing.
- **Only fixtures exist.** The list's recall and false-match measures (design: "Measuring the list") need real cards
  and the sealed question sets from `source-cards-2`.
- **Not done:** side-by-side display of a known conflict between current sources (design: "Known conflicts are shown
  side by side"); jumping to a section inside a long PDF unit other than its first page.
- The physical phone (S24+) is not tested.
