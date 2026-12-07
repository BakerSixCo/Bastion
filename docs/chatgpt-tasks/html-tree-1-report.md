# html-tree-1 report: publisher HTML pages into section rows

**Fixtures and real snapshots.** The tests run on the saved fixtures in `tools/library/html-fixtures/`: hand-written
synthetic pages and six real US-government pages fetched 2026-12-07 (plain GET, default user agent, one page per site;
none refused). The register run used lay-sources-1's register (branch `claude/lay-sources-1`) and its raw HTTP bodies
(the main checkout's gitignored `tools/knowledge/source-pilot/files/`): all 48 HTML entries, output written to a
scratch folder outside git. No snapshot or output is committed. Labels: **tested on PC (fixtures)**; **tested on PC
(lay-sources-1 snapshots)**; no device part (PC tool).

## What was built

- `tools/library/html_tree.py`. With `--register register.json --out DIR` it writes, for each HTML snapshot that
  passes, `<sha256>.jsonl` rows in `pack.py`'s fields, plus `report.json` (passed/failed per page with the reason, the
  selector used, the notes and the parser versions). `--page FILE --url URL` checks one saved page and prints its rows.
- Rows: kind `prose` / `list` / `table` / `warning`; `path` (the heading path); `text`; `items` for lists
  (`[depth, marker, text]`, markers as the page numbers them: `ol` start, value and type are honoured); `cells` and
  `caption` for tables (rectangular, spanned cells repeated, short rows padded with ""); `pages [1]`,
  `printed [null]`, `boxes []`, `ocr false`, `format "html"`, `url`, `sha256`, `doc` = the register's file.
- Validation is `pack.checked_sections`, imported and unchanged. It needs an overlap label per row; those come later
  (overlap.py), so a placeholder label is used only to reach the row checks and is discarded.
- Structure comes only from the page: `h1`–`h6` make the heading path; `ul`/`ol`/`dl` make list rows; tables make
  table rows; a callout becomes one whole warning row only when its classes say warning, caution, danger, emergency
  or error (USWDS `usa-alert--warning`, Bootstrap `alert-danger`, ...), or when it is an alert of no stated kind (a
  bare `alert` class or `role="alert"` with no modifier). Info, success and notice callouts are prose; a warning word
  wins over an info word.
- Left out: everything outside the site's content selector; `nav`, `footer`, `aside`; scripts, forms, iframes, media;
  text the page hides (`hidden`, `display:none`, screen-reader-only classes), except collapsed accordions, tab
  panels and the panels a site's `reveal` rule names, which the reader opens with a tap; the site's drop selectors;
  "related" sections named by heading; in-page jump-link lists. Images are never carded: each with alt text gets an
  "image skipped" note (empty alt is decorative, no note).
- Every left-out region inside the main content is listed in the page result (`leftOut`): the rule that left it out,
  its first 120 characters, the SHA-256 of its whole text and the safety words it holds. Text inside scripts, styles
  and other text-less elements is not page text and is not listed. Every skipped iframe, video, audio, object, embed
  or canvas leaves an "embedded <kind> skipped" note with its title, aria-label and source host, when it has them.
  Both extractions produce these notes and the parse check compares them.
- Fails closed, no rows written: unknown host or `http:`; MedlinePlus encyclopedia, drug and herb paths (licensed
  text); a content selector matching nothing; layout tables (`role="presentation"`; tables a site's `layout` rule
  names are read as plain blocks instead); a table inside a list, callout or table; text loose in a table; a reversed
  `ol`; any parser exception; a file whose SHA-256 differs from the register; a missing snapshot; any difference
  between the two extractions; left-out text holding a safety word, unless that exact text was reviewed (below).

## Parser pair, and why they are independent

| | First extraction | Second extraction |
|---|---|---|
| Parser | lxml 6.2.1 on libxml2 2.11.9 (C) | CPython 3.12.10 `html.parser` (pure Python) |
| Decoding | libxml2's encoding detection (or the register's HTTP charset) | our own: BOM, then `<meta>` charset in the first 1,024 bytes, then UTF-8 (or the HTTP charset) |
| Tokenizer, entities | libxml2's C tokenizer and entity table | regex tokenizer, `html.unescape` |
| Tree | libxml2's tree builder and its error recovery | no tree: our own open-element stack with HTML's implied end tags, one pass over start/end/data events |
| Walk, white space | recursive walk, lxml text/tail model | incremental, per event |
| Table grid | occupancy map | carried rowspans |

They share only configuration and output formatting: the site selectors, the tag tables, the list-marker style and
how blocks become rows. Everything that reads the bytes is written twice, by different projects, in different
languages, with different error recovery, so one parser's misreading is unlikely to be repeated exactly by the other.
Compared: every row's kind, path, text, list items, table cells and caption, in order, plus the image and left-out
notes. A difference fails the page and is reported (first differing text offset, cell or item); it is never fixed by
hand. Limit: neither side is a WHATWG HTML5 tree builder, so a page both misread the same way would pass (see Known
limits).

## Results (tested on PC, fixtures)

`tools/.venv-docling/Scripts/python -I -B tools/library/test_html_tree.py`: **51 tests, OK, none skipped.** (The
system Python has no lxml; the tests stop with a message there.)

| Fixture | Site | Rows (prose / list / table / warning) | Notes | Left-out regions (with a safety word) | Parse check | pack.py check |
|---|---|---|---|---|---|---|
| `synthetic.html` (hand-written, not guidance) | test rule | 9 (6 / 1 / 1 / 1) | 2 images, 1 blank | 8 (0) | passed | passed |
| `cdc-heat-health-about.html` | CDC | 23 (16 / 7 / 0 / 0) | 4 images | 9 (0) | passed | passed |
| `ready-heat.html` | Ready.gov | 21 (11 / 9 / 0 / 1) | 9 images | 12 (1, reviewed allowance) | passed | passed |
| `nws-heat-illness.html` | NWS | 6 (3 / 3 / 0 / 0) | 1 image, 3 blank | 2 (0) | passed | passed |
| `medlineplus-heatillness.html` | MedlinePlus | 7 (6 / 1 / 0 / 0) | none | 0 | passed | passed |
| `epa-emergency-disinfection.html` | EPA | 10 (5 / 4 / 1 / 0) | 4 images | 2 (0) | passed | passed |
| `fda-power-outages-floods.html` | FDA | 32 (23 / 9 / 0 / 0) | 1 image, 1 embedded iframe (YouTube), 1 blank | 6 (1, repeats kept headings) | passed | passed |

Fixtures added by the send-back, all hand-written and labelled not guidance: `callouts.html` (13 callout cases: each
warning word, bare `alert` class and `role="alert"`, info / success / notice variants, an info modifier on an alert
role, info and warning together), `media.html` (iframe, audio, two videos, object, embed, canvas, one inside a hidden
region and one in a dropped section), `dropped-safety.html` (visually hidden "Never run a stove inside a tent.", fails)
and `dropped-allowed.html` (a related section holding "Carbon Monoxide Poisoning", passes only with its allowance).
Small inline pages in the tests cover the snapshot rules: a collapsed panel kept by `reveal`, a layout table read as
blocks, an "On This Page" aside, and content libxml2 nests inside `<embed>`, `<source>` and `<wbr>`.

**7 passed, 0 failed.** Each real fixture gives the same rows and notes as the full page it was cut from.

The synthetic page covers: headings with a skipped level; a nested `ul` inside an `ol` item with text after it; `ol`
with `value="5"` and `type="a"`; a table with caption, `colspan`, `rowspan` and a short row; a warning callout with
its own heading and list; images with and without alt text; share buttons; a related-pages block; a related section
by heading; an aside; a footer; hidden text; a collapsed accordion.

Register run (temporary register, fixtures stored by SHA-256 as lay-sources-1 stores them): 6 of 6 real pages
written and validated. Failures reported with no rows written: missing file, `usgs.gov` (no selector), a MedlinePlus
`/ency/` page, a selector that matches nothing, bytes changed after registration, and ragged cells (rejected by
pack.py).

**Planted differences** (made in one extraction's output only, so the HTML is unchanged and one parser "misreads"; on
each side in turn):

| Class | Pages | Caught |
|---|---|---|
| Changed word | synthetic, EPA, FDA, CDC × both sides | 8 / 8 (field `text`) |
| Shifted cell | synthetic, EPA bleach table × both sides | 4 / 4 (field `cells`, first shifted slot named) |
| Dropped list item | synthetic, EPA, FDA, CDC × both sides | 8 / 8 (field `items`, item 1 named) |

20 / 20 caught. A planted page in a register run fails with "parse check: the two extractions differ" and writes no
rows.

**Real disagreements** (not planted) found while building; each fails the page: `&#128;` (libxml2 gives U+0080,
`html.unescape` gives €); a page with no declared charset (libxml2 guesses Latin-1, the second side UTF-8; the
register's HTTP charset settles it). Both are tests. Probed on PC, not in the tests: `&amp` / `&copy` without a
semicolon in some positions, and a `<p>` inside an unclosed `<h2>`. Probed and agreeing: misnested `b`/`i`, `b`
across `p`, an unclosed `li` around a `div`, an `a` wrapping a `p`, nested `a`, `rowspan`, `textarea`, CR in `pre`,
`<div/>`.

## Register run on lay-sources-1's snapshots (tested on PC, real snapshots)

`tools/.venv-docling/Scripts/python -I -B tools/library/html_tree.py --register <lay-sources-1 register.json> --files
<source-pilot files/> --out <scratch folder outside git>`. The register (branch `claude/lay-sources-1`) lists 50
entries: 48 HTML snapshots and 2 PDFs (skipped, "not an HTML snapshot"). Snapshots are raw HTTP bodies saved
2026-12-07; the register's HTTP charset is used where it has one.

**First pass, rules as of `f5d641c0`: 26 passed, 22 failed.**

- 13 "no content selector recorded": nps.gov (9), fs.usda.gov (2), noaa.gov (1), wwwnc.cdc.gov (1).
- 9 "left-out text holds a safety word", each read:
  - CDC hypothermia and frostbite: the infographic's text description ("Frostbite Caut!on ... Do not rub or massage
    areas with frostbite"), hidden until the reader taps "Show Text Description". Real guidance: now kept (reveal).
  - NWS lightning outdoors: the "+Plan Ahead" section, one of eight collapsed sections (`div.toggle`) and the only one
    the HTML hides itself (`display:none`; the other seven were already kept). Real guidance: now kept (reveal).
  - CDC get inside, emergency water supply, rabies, concussion (and hypothermia, frostbite): the "On This Page" aside,
    a label plus links that each repeat a heading kept below. Nothing lost: now exempt as repeated headings.
  - CDC venomous snakes: the "Sources and Page Info" block (dates and a reference list). Allowance.
  - Ready kit: two link buttons (the checklist PDF and its translations) and the "Additional Resources" link list.
    Allowances.

**Changes (commit `bea24c2b`), all checked on the snapshots with the same accounting and safety-word rule:**

- Selectors for the four hosts (table below). The cdc.gov rule does not fit Travelers' Health (wwwnc.cdc.gov): its
  pages have no "syndicate" class, so the rule matched nothing and failed closed; it has its own rule.
- `reveal` (per site): collapsed panels the reader opens with a tap are kept although hidden. cdc.gov
  `.dfe-image-description`, weather.gov `div.toggle`.
- `layout` (per site): tables a CMS marks as page layout are read as plain blocks. nps.gov `table.CS_Layout_Table`
  (CommonSpot park pages, which wrap whole articles in layout tables).
- "On this page"-style labels count as repeated headings (`NAV_LABELS`): left-out text made only of those labels and
  of whole headings the rows keep needs no allowance. Any other word and it fails (tested).
- cdc.gov drops player and card controls that were rows ("Show Text Description", "View Larger", "Low Resolution
  Video", "Download", a linked resource's date).
- Parser fixes found on the snapshots: libxml2 2.11 nests what follows `<source>`, `<embed>` or `<wbr>` inside them
  (NPS `<picture><source><img>` made the image notes disagree); the first extraction now reads that content as
  following the element, as HTML does. `visuallyhidden` (NPS's screen-reader class) is a hidden class. A video with no
  `src` of its own names the host of its first `<source src>` (NPS's Grand Canyon video).

**Final run: 48 passed, 0 failed.** 906 rows; 249 left-out regions, 11 holding a safety word (5 reviewed allowances,
6 repeated headings); 82 image notes, 14 media notes (13 iframes, 1 video), 19 "no words" notes (blank
paragraphs). `report.json` records lxml 6.2.1 / libxml2 2.11.9 and html.parser (CPython 3.12.10).

Per page ("Left out" counts regions; in brackets, those holding a safety word that passed by allowance / by
repeating kept headings):

| Page (register id) | Host | Result | Rows (prose / list / table / warning) | Left out (safety word: allowed / repeats) | Media notes |
|---|---|---|---|---|---|
| `cdc-niosh-heat-related-illnesses` | cdc.gov | passed | 32 (18 / 14 / 0 / 0) | 7 (0 / 0) | 0 |
| `cdc-niosh-venomous-snakes` | cdc.gov | passed | 23 (12 / 11 / 0 / 0) | 7 (1 / 0) | 0 |
| `cdc-niosh-venomous-spiders` | cdc.gov | passed | 18 (11 / 7 / 0 / 0) | 16 (0 / 0) | 0 |
| `cdc-niosh-insects-scorpions` | cdc.gov | passed | 27 (18 / 9 / 0 / 0) | 13 (0 / 0) | 0 |
| `cdc-animals-after-disaster` | cdc.gov | passed | 24 (13 / 11 / 0 / 0) | 8 (0 / 0) | 0 |
| `cdc-preventing-hypothermia` | cdc.gov | passed | 47 (41 / 6 / 0 / 0) | 12 (0 / 1) | 0 |
| `cdc-preventing-frostbite` | cdc.gov | passed | 40 (35 / 5 / 0 / 0) | 12 (0 / 1) | 0 |
| `cdc-carbon-monoxide-basics` | cdc.gov | passed | 32 (31 / 1 / 0 / 0) | 9 (0 / 0) | 0 |
| `cdc-potassium-iodide` | cdc.gov | passed | 43 (34 / 7 / 1 / 1) | 18 (0 / 0) | 2 |
| `cdc-radiation-get-inside` | cdc.gov | passed | 28 (24 / 4 / 0 / 0) | 10 (0 / 1) | 1 |
| `cdc-make-water-safe` | cdc.gov | passed | 52 (36 / 15 / 0 / 1) | 15 (0 / 0) | 0 |
| `cdc-emergency-water-supply` | cdc.gov | passed | 23 (16 / 7 / 0 / 0) | 9 (0 / 1) | 0 |
| `cdc-rabies-prevention` | cdc.gov | passed | 14 (11 / 2 / 0 / 1) | 7 (0 / 1) | 0 |
| `cdc-concussion-signs` | cdc.gov | passed | 22 (11 / 11 / 0 / 0) | 10 (0 / 1) | 0 |
| `cdc-treating-cholera` | cdc.gov | passed | 11 (10 / 1 / 0 / 0) | 12 (0 / 0) | 0 |
| `cdc-travel-high-altitudes` | wwwnc.cdc.gov | passed | 15 (10 / 5 / 0 / 0) | 2 (0 / 0) | 0 |
| `medlineplus-cpr` | medlineplus.gov | passed | 16 (14 / 2 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-anaphylaxis` | medlineplus.gov | passed | 5 (4 / 1 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-head-injuries` | medlineplus.gov | passed | 8 (7 / 1 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-dehydration` | medlineplus.gov | passed | 19 (11 / 8 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-diarrhea` | medlineplus.gov | passed | 26 (21 / 5 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-shock` | medlineplus.gov | passed | 6 (5 / 1 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-spider-bites` | medlineplus.gov | passed | 3 (2 / 1 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-sprains-strains` | medlineplus.gov | passed | 4 (4 / 0 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-animal-bites` | medlineplus.gov | passed | 6 (5 / 1 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-choking` | medlineplus.gov | passed | 3 (3 / 0 / 0 / 0) | 0 (0 / 0) | 0 |
| `medlineplus-eye-injuries` | medlineplus.gov | passed | 3 (3 / 0 / 0 / 0) | 0 (0 / 0) | 0 |
| `ready-build-a-kit` | ready.gov | passed | 13 (7 / 6 / 0 / 0) | 3 (3 / 0) | 0 |
| `ready-water` | ready.gov | passed | 17 (14 / 2 / 1 / 0) | 5 (0 / 0) | 0 |
| `ready-food` | ready.gov | passed | 15 (8 / 7 / 0 / 0) | 6 (0 / 0) | 0 |
| `ready-radiation` | ready.gov | passed | 17 (14 / 3 / 0 / 0) | 7 (0 / 0) | 0 |
| `ready-burns` | ready.gov | passed | 9 (5 / 4 / 0 / 0) | 3 (0 / 0) | 0 |
| `nws-heat-illness` | weather.gov | passed | 6 (3 / 3 / 0 / 0) | 2 (0 / 0) | 0 |
| `nws-lightning-outdoors` | weather.gov | passed | 14 (12 / 2 / 0 / 0) | 1 (0 / 0) | 0 |
| `noaa-rip-current-safety` | noaa.gov | passed | 9 (4 / 5 / 0 / 0) | 1 (0 / 0) | 0 |
| `nps-romo-acute-mountain-sickness` | nps.gov | passed | 9 (9 / 0 / 0 / 0) | 3 (0 / 0) | 1 |
| `nps-safe-river-crossings` | nps.gov | passed | 13 (9 / 4 / 0 / 0) | 11 (1 / 0) | 1 |
| `nps-7-ways-watch-wildlife` | nps.gov | passed | 8 (8 / 0 / 0 / 0) | 4 (0 / 0) | 1 |
| `nps-campfires` | nps.gov | passed | 13 (9 / 4 / 0 / 0) | 6 (0 / 0) | 1 |
| `nps-olympic-wilderness-sanitation` | nps.gov | passed | 9 (9 / 0 / 0 / 0) | 3 (0 / 0) | 1 |
| `nps-bear-safety-storing-food` | nps.gov | passed | 14 (11 / 3 / 0 / 0) | 6 (0 / 0) | 1 |
| `nps-ozark-night-sky` | nps.gov | passed | 15 (15 / 0 / 0 / 0) | 5 (0 / 0) | 1 |
| `nps-yose-rattlesnakes` | nps.gov | passed | 15 (10 / 5 / 0 / 0) | 5 (0 / 0) | 1 |
| `nps-grca-summer-hike-smart` | nps.gov | passed | 34 (27 / 5 / 2 / 0) | 8 (0 / 0) | 3 |
| `usfs-if-you-get-lost` | fs.usda.gov | passed | 16 (10 / 6 / 0 / 0) | 0 (0 / 0) | 0 |
| `usfs-sequoia-brave-the-elements` | fs.usda.gov | passed | 64 (61 / 3 / 0 / 0) | 1 (0 / 0) | 0 |
| `epa-emergency-disinfection` | epa.gov | passed | 10 (5 / 4 / 1 / 0) | 2 (0 / 0) | 0 |
| `fda-ki-faq` | fda.gov | passed | 36 (32 / 3 / 1 / 0) | 0 (0 / 0) | 0 |

## Per-site selectors

Selector syntax: one compound selector each (tag, `#id`, `.class`, `[attr]`, `[attr=value]`), no combinators. Main:
every selector must match; matches are read in document order. Drop: left out with everything inside. Reveal: kept
although hidden. Layout: tables read as plain blocks.

| Host | Main | Drop | Sections left out (by heading) | Reveal / layout | Refused paths | Checked on |
|---|---|---|---|---|---|---|
| cdc.gov | `.syndicate` (CDC's own mark for syndicated content) | `.noindex`, `.page-mobile-bar`, `.related-pages`, `[data-journey-next]`, `.dfe-section__nav`; controls: `.see-text`, `.links-options`, `.file_links_container`, `.download-container`, `time.dfe-curated-link__date` | — | reveal `.dfe-image-description` | — | https://www.cdc.gov/heat-health/about/index.html; 15 snapshots |
| wwwnc.cdc.gov | `div#mainclass` | — | More Information | — | — | snapshot: https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes |
| ready.gov | `#block-uswds-ready-page-title`, `#block-uswds-ready-ready2017-system-main` | `.fema-link` (jump links, link buttons) | Additional Resources | — | — | https://www.ready.gov/heat; 5 snapshots |
| weather.gov | `h1.location-pagetitle`, `div.cms-content` | `.one-third-last` (side column) | — | reveal `div.toggle` | — | https://www.weather.gov/safety/heat-illness; 2 snapshots |
| noaa.gov | `h1.c-page-title`, `div.c-field--name-field-body` | — | — | — | — | snapshot: https://www.noaa.gov/jetstream/ocean/rip-currents/rip-current-safety |
| nps.gov | `div#main` | `.modal`, `.vjs-embed-control`, `.result-details`, `.Article__Kicker`, `.TagList`, `.SharedContentTags`, `#ParkFooter`, `.figcredit`, `.RelatedGrid`, `.ListingGrid` | — | layout `table.CS_Layout_Table` | — | 9 snapshots (3 articles, 5 park pages, 1 subject page) |
| fs.usda.gov | `div.usa-layout-docs__main` | — | — | — | — | 2 snapshots |
| medlineplus.gov | `div.page-title`, `section#topsum_section` | — | — | — | `^/(spanish/)?(ency\|druginfo\|herb)/` | https://medlineplus.gov/heatillness.html; 11 snapshots |
| epa.gov | `article.article` | `.box--related-info` | — | — | — | https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water; 1 snapshot |
| fda.gov | `h1.content-title`, `div[role=main]` | `a.btn` (Print & Share, language) | Related Resources | — | — | https://www.fda.gov/food/buy-store-serve-safe-food/food-and-water-safety-during-power-outages-and-floods; 1 snapshot |

Not recorded, so they fail closed with "no content selector recorded": fema.gov and every other host. Each needs a
look at a real page before it is added.

## Left-out text and allowances

- Safety words (a data list, `SAFETY_WORDS`; case-insensitive, whole words, `’` counts as `'`): warning(s),
  caution(s), danger(s), dangerous, do not, don't, never, call 911, emergency / emergencies, poison(s), poisoned,
  poisoning, poisonous, seek medical.
- A left-out region holding one fails the page ("left-out text holds a safety word: <rule> (<words>) sha256 <digest>:
  <first 80 characters>"), unless the site's `allow` list has the SHA-256 of that region's whole normalized text. Each
  allowance carries the text in a comment and was checked on a real page. A changed word changes the digest, so a
  page edit fails closed again.
- The text of each left-out region is part of the parse check: both extractions must list the same regions with the
  same text.
- One exemption, beyond the letter of the send-back: left-out text made only of whole headings the rows keep (an
  in-page link list) and of "On this page"-style labels (`NAV_LABELS`: on this page, on this page navigation, in this
  section, contents, table of contents, page contents, jump to) loses nothing and needs no allowance
  (`"repeats": "kept headings"`). One link or word that is not a whole kept heading or label and it fails (tested).
- Of the six real fixtures, **one needed an allowance**: Ready's "Additional Resources" section, a list of links to
  other publications whose last title is "Warning Signs and Symptoms of Heat-Related Illness" (CDC). FDA's jump list
  holds "emergencies" but every link repeats a heading kept below (exempt). CDC, NWS, MedlinePlus and EPA leave out
  no text with a safety word.
- On the 48 snapshots, **five more allowances**, each read in full on the snapshot (texts in the code comments):

  | Page | Left out by | Text (start) | Safety words | Why nothing is lost |
  |---|---|---|---|---|
  | `cdc-niosh-venomous-snakes` | `.noindex` | "Sources and Page Info Print Share ... Published: September 16, 2024 ..." | don't, poisoning | dates and a reference list; the words are in two cited titles ("Snakebite suction devices don't remove venom: They just suck.", "The Sequelae of Pitviper Poisoning in the United States") |
  | `ready-build-a-kit` | `.fema-link` | "Emergency Supply List" | emergency | title of a linked PDF (the checklist) |
  | `ready-build-a-kit` | `.fema-link` | "Emergency Supply Kit Checklist Translations" | emergency | title of a linked page |
  | `ready-build-a-kit` | section "Additional Resources" | "Additional Resources • Build a Kit Graphics • ..." | emergency | links to other publications ("How to Create an Emergency Water Supply (CDC)", ...) |
  | `nps-safe-river-crossings` | `.ListingGrid` | "More About Safety There are no roads Aviation Safety ..." | don't | teaser cards for three other Lake Clark pages ("Don't Get Bitten", biting insects) |

  Six more regions with a safety word passed as repeated headings: the CDC "On This Page" asides of hypothermia,
  frostbite, get inside, emergency water supply, rabies and concussion (for example "On This Page Overview Prevention
  When to seek medical care", every part a kept heading).

## Rows of three real pages, in full

From the final register run on lay-sources-1's snapshots (tested on PC, real snapshots), one page each from three of
the four newly recorded hosts. Text is verbatim from the publisher's HTML, including no-break spaces (U+00A0,
invisible here) and NPS's "breathe" for "breath". The first version of this report quoted three fixtures' rows (NWS,
MedlinePlus, EPA) instead; those rows are unchanged, and the tests still check their key rows.

### Rip Current Safety (NOAA JetStream) (`noaa-rip-current-safety`)

https://www.noaa.gov/jetstream/ocean/rip-currents/rip-current-safety, snapshot SHA-256 `71ea4e30a067c1560fe2980f2702df23808a93f197fd39e84e328faac615cf76`

**1. prose** — path: Rip Current Safety

```text
National Weather Service and National Sea Grant Program, in partnership with the United States Lifesaving Association, are working together to raise awareness about the dangers of rip currents and how to protect yourself.
```

**2. list** — path: Rip Current Safety › Before you go to the beach...

```text
• KNOW HOW TO SWIM.
```

**3. prose** — path: Rip Current Safety › Before you go to the beach...

```text
Seems simple enough, but those who do not know how to swim and are pulled out to sea by a rip current stand little chance of survival. Just because you are in shallow water does not mean you are safe. A person standing waist deep in water can be dragged out into deeper waters and drown.
```

**4. list** — path: Rip Current Safety › Before you go to the beach...

```text
• KNOW BEFORE YOU GO.
Check the Surf Zone Forecast for local beach conditions. Surf Zone Forecasts will contain Rip Current Outlooks using the following three-tiered set of qualifiers:
  • Low Risk of rip currents. The risk for rip currents is low, however, life threatening rip currents often occur in the vicinity of groins, jetties, reefs, and piers.
  • Moderate Risk of rip currents. Life threatening rip currents are possible in the surf zone.
  • High Risk of rip currents. Life threatening rip currents are likely in the surf zone.
```

**5. list** — path: Rip Current Safety › When you get to the beach...

```text
• Whenever possible, swim at a lifeguard-protected beach. Ask a lifeguard about the conditions before entering the water.
• Obey all instructions/orders from lifeguards and posted signs. They are there for your wellbeing.
• Never swim alone.
• Stay at least 100 feet (30 meters) away from piers and jetties. Permanent rip currents often exist alongside these structures.
```

**6. list** — path: Rip Current Safety › If caught in a rip current...know your options

```text
• Relax, rip currents don’t pull you under.
• Don’t swim against the current.
• You may be able to escape by swimming out of the current in a direction following the shoreline, or toward breaking waves, then at an angle toward the beach.
• You may be able to escape by floating or treading water if the current circulates back toward shore.
• If you feel you will be unable to reach shore, draw attention to yourself. If you need help, yell and wave for assistance.
```

**7. prose** — path: Rip Current Safety › If you see someone in trouble...

```text
Don’t become a victim while trying to help someone else! Many people have died trying to rescue rip current victims.
```

**8. list** — path: Rip Current Safety › If you see someone in trouble...

```text
• Get help from a lifeguard.
• If a lifeguard is not present, call 9-1-1,
• then try to direct the victim to swim following the shoreline to escape.
• If possible, throw the rip current victim something that floats.
• Never enter the water without a flotation device.
```

**9. prose** — path: Rip Current Safety › If you see someone in trouble...

```text
For more info visit www.ripcurrents.noaa.gov.
```

Left out:
- hidden class visually-hidden: 'offsite link'

Notes: none.

### Acute Mountain Sickness (Rocky Mountain NP) (`nps-romo-acute-mountain-sickness`)

https://www.nps.gov/romo/acute_mountain_sickness.htm, snapshot SHA-256 `38684de08193ecab61a05337ea48f07212b38f122fc5304b5009ce21e056fcee`

**1. prose** — path: Acute Mountain Sickness

```text
Every year, rangers in Rocky Mountain National Park treat countless park visitors with headaches, nausea, dizziness, and a host of other ailments. Many of the people they are treating are suffering from Acute Mountain Sickness (AMS), a generic label applied to symptoms commonly experienced by people visiting high altitudes. The people treated by the rangers aren’t all rock climbers and mountaineers. Many of them are simply enjoying an easy hike or leisurely drive through the park with their family or friends. When travelling above 8,000 feet, everyone is susceptible to AMS.
```

**2. prose** — path: Acute Mountain Sickness

```text
As a person ascends through the atmosphere, every breath contains fewer and fewer molecules of oxygen. The body’s efforts to compensate for the reduced atmospheric pressure and a lower concentration of oxygen result in the symptoms associated with AMS. In order to avoid worsening symptoms, learn to recognize early signs of AMS.
```

**3. prose** — path: Acute Mountain Sickness

```text
Symptoms of mild AMS include mild headaches, increased breathing, rapid pulse, nausea, loss of appetite, lack of energy, and general malaise. These are warning signs not to go any higher than you already are.
```

**4. prose** — path: Acute Mountain Sickness

```text
A person suffering from moderate AMS may begin vomiting, experiencing increased shortness of breath and a headache that doesn’t respond to typical pain relievers. If you or someone you are travelling with experience these symptoms, it is important to descend to lower elevations immediately. Spend at least a day at an elevation where you are comfortable before attempting to ascend again.
```

**5. prose** — path: Acute Mountain Sickness

```text
If symptoms advance to a lack of balance or coordination, slurring of words, altered mental state, extreme shortness of breathe, a wet or rasping cough, or blue skin, the person may be experiencing severe AMS and their life may be in jeopardy. Go down immediately and seek medical attention.
```

**6. prose** — path: Acute Mountain Sickness

```text
The easiest way to treat AMS is to prevent it. Remember these simple rules when travelling to altitude. When travelling to high altitude (above 10,000 feet), it is wise to spend at least one night at a moderate elevation before ascending. Climb as high as you like during the day but never spend the night more than 1,000 feet higher than the night before. Remember that if you’re thirsty, you’re already dehydrated. Drink water often. Never take a headache with you when ascending. Treat the headache before going any higher. If you can’t treat it, you’re already too high.
```

**7. prose** — path: Acute Mountain Sickness

```text
High elevation travelers with preexisting medical conditions are in even greater danger. Conditions such as high blood pressure, diabetes, and conditions affecting the brain, heart, and lungs are among those that may be aggravated by high altitude and can prove deadly in the mountains.
```

**8. prose** — path: Acute Mountain Sickness

```text
Fortunately, AMS is extremely easy to treat if diagnosed in time. The most effective treatment is simply to GO DOWN.
```

**9. prose** — path: Acute Mountain Sickness

```text
Last updated: March 31, 2012
```

Left out:
- drop selector .modal: 'Contact Us'
- chrome <nav>: ''
- drop selector #ParkFooter: 'Park footer Contact Info Mailing Address: 1000 US Hwy 36 Estes Park, CO 80517 Phone: 970 586-1206 The Information Office'

Notes:
- embedded iframe skipped {'title': 'Contact Us'} — under (top)

### Travel to High Altitudes (Travelers' Health) (`cdc-travel-high-altitudes`)

https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes, snapshot SHA-256 `a5cce37a79e4a122b26604a1e6fe66b2a9793be42e2d8ea836390ebcbc0a9da7`

**1. prose** — path: Travel to High Altitudes

```text
If you plan to travel to an elevation higher than 8,000 feet above sea level or higher, you may be at risk for altitude illness, which is caused by low oxygen levels in the air. Below are tips you can follow to prevent altitude illness.
```

**2. list** — path: Travel to High Altitudes › Tips to Avoid Altitude Illness

```text
• Ascend gradually. Avoid traveling from a low elevation to an elevation higher than 9,000 feet (2,750 m) above sea level in one day. If possible, spend a few days at 8,000–9,000 feet before traveling to a higher elevation. This gives your body time to adjust to the lower oxygen levels.
• Once you are above an elevation of 9,000 feet, increase where you will sleep by no more than 1,600 feet per day. For every 3,300 feet you ascend, try to spend an extra day at that elevation without ascending further.
• Do not drink alcohol or do heavy exercise for at least the first 48 hours after you arrive at an elevation above 8,000 feet.
• Traveling to elevations greater than 9,000 ft for 2 nights or more, within 30 days before your trip, can help avoid altitude illness on a longer trip at a high elevation.
• Consider taking day trips to a higher elevation and then returning to a lower elevation to sleep.
• Medicines are available to prevent acute mountain sickness and shorten the time it takes to get used to high elevations. Talk to your doctor about which is best for you given your medical history and trip plans.
```

**3. prose** — path: Travel to High Altitudes › Tips to Avoid Altitude Illness

```text
If your itinerary does not allow for gradual travel to a higher elevation, talk to your doctor about medicine you can use to prevent or treat altitude illness. Many high-elevation destinations are remote and access to medical care may be difficult. Learn the symptoms of altitude illness so that you can take steps to prevent it.
```

**4. prose** — path: Travel to High Altitudes › Altitude Illness

```text
Acute mountain sickness (AMS) is the mildest form of altitude illness. Symptoms include:
```

**5. list** — path: Travel to High Altitudes › Altitude Illness

```text
• Headache
• Tiredness
• Lack of appetite
• Nausea
• Vomiting
• Children who cannot yet talk may just seem fussy
```

**6. prose** — path: Travel to High Altitudes › Altitude Illness

```text
Mild cases can be treated by easing symptoms, for example using pain relievers for a headache. Symptoms should go away on their own within a couple days.
```

**7. prose** — path: Travel to High Altitudes › Altitude Illness

```text
People with altitude illness should not travel to higher elevations until they no longer have symptoms. A person whose symptoms get worse while resting should travel to a lower elevation to avoid becoming seriously ill or dying.
```

**8. prose** — path: Travel to High Altitudes › Altitude Illness

```text
High-altitude cerebral edema (HACE) is a more serious form of AMS. Symptoms include:
```

**9. list** — path: Travel to High Altitudes › Altitude Illness

```text
• Extreme fatigue
• Drowsiness
• Confusion
• Loss of coordination
```

**10. prose** — path: Travel to High Altitudes › Altitude Illness

```text
High-altitude cerebral edema is rare, but it can cause death. If it develops, the person must immediately move, or be moved, to a lower elevation.
```

**11. prose** — path: Travel to High Altitudes › Altitude Illness

```text
A third type of altitude illness, is called high-altitude pulmonary edema (HAPE). It can quickly become life-threatening. Symptoms of high-altitude pulmonary edema include:
```

**12. list** — path: Travel to High Altitudes › Altitude Illness

```text
• Shortness of breath
• Weakness
• Cough
```

**13. prose** — path: Travel to High Altitudes › Altitude Illness

```text
A person with these symptoms must immediately move, or be moved, to a lower elevation and will likely need treatment with oxygen.
```

**14. prose** — path: Travel to High Altitudes › Preexisting Medical Conditions

```text
People with pre-existing medical conditions should talk with a doctor before traveling to high elevation.
```

**15. list** — path: Travel to High Altitudes › Preexisting Medical Conditions

```text
• People with heart or lung disease should talk to a doctor who is familiar with high-altitude medicine before their trip.
• People with diabetes need to be aware that their illness may be difficult to manage at high elevation.
• Pregnant women can make brief trips to high elevations but they should talk with their doctor because they may be advised not to sleep at elevations above 10,000 feet.
• People with some illnesses (e.g., sickle cell anemia, severe pulmonary hypertension) should not travel to high elevations under any circumstances.
```

Left out:
- chrome <nav>: ''
- drop section: 'More Information CDC Yellow Book: High Elevation Travel & Altitude Illness Page last reviewed: August 16, 2022 Content s'

Notes:
- image skipped {'alt': 'Peru mountain scene'} — under Travel to High Altitudes
- image skipped {'alt': 'snow skier'} — under Travel to High Altitudes › Preexisting Medical Conditions

## What the snapshots showed, and what may still break

1. **Charset.** lay-sources-1 records the HTTP charset: 22 of the 48 HTML entries have one; CDC (15) and MedlinePlus
   (11) send none, and their pages declare UTF-8 in a `<meta>` near the top. Both sides agreed on all 48. NWS declares
   UTF-8 only inside `<body>` (past the 1,024-byte prescan), but its HTTP header carries it.
2. **Register shape:** lay-sources-1's `{"entries": [...]}` with `id`, `file` (a name in `files/`), `sha256`, `url`,
   `title`, `format`, `contentType` and `charset` was read as assumed; nothing needed adjusting. PDFs are skipped.
3. **Snapshot form:** raw HTTP bodies, as expected. Content a page builds with script is not in them.
4. **Other templates on the same site** were the main finding, each caught by failing closed: CDC Travelers' Health is
   a different template from cdc.gov (own rule); CDC hides infographic text descriptions and NWS one collapsed
   section (now `reveal`); NPS park pages wrap articles in CommonSpot layout tables (now `layout`); CDC's "On This
   Page" asides (now repeated headings). Each rule is now checked on 1 to 15 pages per host; a new template may still
   match nothing (fails closed) or carry a chrome block the drop list does not know (it would pass as content).
5. **Warning by class name.** Fixed in the send-back: info, success and notice callouts are prose. Ready's FEMA notice
   for disaster survivors stays a warning row: FEMA marks it only `fema-callout fcf6f6 alert`, an alert of no stated
   kind, which is treated as the serious one. Over-labelling, not lost text.
6. **Kept as rows though arguably chrome** (text kept, nothing lost; the source-card step should look at them): figure
   captions (NPS "A river at sunset."); NPS "Last updated: <date>" lines, a byline and "Next: Bear Attacks"; a Grand
   Canyon table of links ("Backcountry Permit", "Regulations", ...), a plain `<table>`, kept as a table row; CDC's
   "Download Infographic" link line, the "Report it now" button inside a callout and its linked-resource card titles;
   EPA's "Print Emergency Disinfection of Drinking Water document." line; MedlinePlus's attribution line. NWS's
   collapsed-section titles keep the page's own "+" ("+Plan Ahead"), and its "When a Safe Location is not Nearby" is a
   styled paragraph, so it is a prose row, not a heading. Headings keep their no-break spaces.
7. **Left out, now listed:** hidden text, forms and dropped blocks are `leftOut` regions (249 on the snapshots, every
   one with a safety word read); iframes and media are notes. Hidden content that no rule reveals is still left out,
   but it is listed and safety-checked, so a collapsed warning fails the page instead of vanishing.
8. **Lists and tables:** text after a nested list is an unindented continuation line (marker ""); overlapping spans
   fail the page; a `rowspan` is clipped at the end of the table, not of its row group.
9. **Parser versions.** The Windows lxml wheel bundles libxml2 2.11.9; libxml2 2.14 moved to an HTML5 tokenizer. A
   different build could change results: pages would fail, not pass wrongly, unless both sides converge on the same
   wrong reading. `report.json` records both versions.

## Known limits

- **Neither parser is HTML5-standard.** libxml2 2.11 is an HTML 4-era parser (it does not know `<embed>`, `<source>`
  or `<wbr>` as void elements; the first extraction now corrects for those three, found on NPS pages), and
  `html.parser` is only a tokenizer: our own stack applies a subset of HTML's implied-end rules. A page both read
  wrongly in the same way would pass.
- **Recommended: `html5lib` as a third extraction** (pure Python, WHATWG tree builder, reads pages as browsers do).
  It waits on the owner's OK to install; nothing was installed.
- **The shared configuration is not independently checked.** Site selectors, drop lists, dropped sections, the tag
  tables and the hidden-class list are used by both extractions, so a selector that drops real guidance drops it on
  both sides and the parse check cannot see it.
- **Mitigation: the left-out accounting above.** Every left-out region is listed with the digest of its whole text,
  and a safety word in it fails the page unless that exact text was reviewed. It does not catch dropped guidance
  without any safety word (for example "Drink water slowly."); the listed regions are there for a reviewer to read.

## Fixtures

Eleven files, all under 50 KB: six cut from real pages, five hand-written (`synthetic.html`, `callouts.html`,
`media.html`, `dropped-safety.html`, `dropped-allowed.html`; each says it is not from any publisher and not guidance).
Each real fixture opens with a comment naming its US-government URL, the fetch date and method, and what was stripped
(scripts, styles, SVG, comments, link and most meta tags; iframes, but on FDA only those outside the main content;
MedlinePlus: 11 link-category sections outside the summary; NWS: the footer contact block). Text is otherwise
unchanged and each gives the same rows and notes as the full page. The Ready fixture keeps FEMA's public help-desk
address inside its warning callout (publisher text in the main content, used by a test). Drupal
`data-contextual-token` attributes are left as served. No lay-sources-1 snapshot is committed.

## Commits (branch `claude/html-tree-1`, not pushed)

- `0e7e2404` publisher HTML pages into section rows, with a second-parser check
- `8ca0040f` fixtures and tests (33), incl. planted differences per class
- `1a689264` keep collapsed accordion and tab panels (USWDS marks them hidden)
- `4085d16f` NWS fixture without the footer contact block
- `73ed6337` this report, first version
- `c2ff7089` warning rows only for warning / caution / danger / emergency / error callouts (send-back fix 1)
- `a9526421` every skipped iframe, video, audio, object, embed or canvas leaves a note (fix 2)
- `f5d641c0` every left-out region listed; a safety word in left-out text fails the page unless reviewed (fix 3)
- `ff8afb85` report update: fixes 1-3 and Known limits (fix 4)
- `bea24c2b` checked selectors for nps.gov, fs.usda.gov, noaa.gov and wwwnc.cdc.gov; reveal and layout rules; five
  allowances; parser fixes found on the snapshots (51 tests)
- report update: register run on lay-sources-1's 48 HTML snapshots

## Review round 2 (branch `claude/html-tree-2`; tested on PC, fixtures and the 48 snapshots)

A hostile GPT review sent 12 findings. Each has a test in `ReviewRoundTwoTests`, written from the review's own input.
**All 12 reproduced:** the 13 tests (finding 1 has two) fail on the previous `html_tree.py` and pass now. Each is fixed
at its cause and fails closed:

1. Every visible text is now either a row or a "left out" note. Notes with no row or shown heading between them are
   read together ("joined left-out text"), so a safety word split across two drops is found. Text that a visible
   rule cuts from inside a kept line ("inline") fails the page unless it is allowed, even with no safety word.
2. Text outside the content selector is listed ("outside content") and checked like any left-out text.
3. `rowspan=0` ends at its row group (`thead`/`tbody`/`tfoot`), in both grid builders.
4. The repeat exemption needs every link to point at `#id` of a heading shown in a row's path, with the same text.
   FDA's jump list (`#power`, `#if`, ... match no id on the page) now needs an allowance.
5. Inline `<svg>` is skipped media with a note, and its text is checked.
6. A dropped section ends where its heading's container closes, not at the next heading.
7. 911 is matched however it is written (`9-1-1`, `9 1 1`, `9.1.1`, with or without "call").
8. A hidden accordion or tab panel is kept only when a control opens it (`aria-controls`, or `href="#id"` on an `a` or
   `button`).
9. A warning callout inside a list, table or caption fails the page ("warning callout inside a list, table or caption").
10. Allowances moved to `tools/library/html-allowances.json`, keyed by site + page path + rule + SHA-256. The six old
    allowances were re-keyed and allow exactly what they did before.
11. The last `display`/`visibility` declaration wins, and `!important` beats a normal one. A style with an escape is
    treated as hidden.
12. The vocabulary is wider: not, only, except, unless, adult(s), child/children, kid(s), infant(s), baby/babies,
    toddler(s), elderly, pregnant/pregnancy, breastfeeding, age(s)/aged, years old.

**Third parser.** html5lib 1.1 (the WHATWG algorithm) builds a third tree, and the same tree walk reads it. Any
difference from the first extraction fails the page. It agrees on all 48 snapshots and all six real fixtures (once
`<textarea>` was made textless in all three). It is pinned in `requirements-docling.txt` with webencodings 0.6.1; six
1.17.0 was already pinned.

**Allowances.** The wider check blocked 100 distinct texts across the snapshots and fixtures. Each was read before
any was allowed. 99 were allowed, each with its reason in the file:

- .gov banners, skip links and site menus
- CDC topic headers
- MedlinePlus link lists and its footer disclaimer
- NPS photo credits
- FDA's language buttons and its table of contents

One was refused: the CDC concussion page's `.noindex` footnote, "these are general age ranges and signs of concussion
will vary by child…", a real qualifier.

**Register run, 48 HTML snapshots.**

- Before: 48 passed, 0 failed.
- After: 47 passed, 1 failed.
- The new failure is `cdc-concussion-signs`: left-out text in `drop selector .noindex` holds a safety word (the
  footnote above). Fixing that is a site-rule decision, not an allowance.
- 46 pages give byte-identical rows.
- `cdc-travel-high-altitudes` grows from 15 to 17 rows. "Page last reviewed: August 16, 2022" and the content-source
  line used to be swallowed by the dropped "More Information" section (finding 6); they are now rows.

**Fixture wording.** Two hand-written fixtures used words the wider list now flags: "(screen-reader only)" became "(for
screen readers)", and "does not play" became "cannot play this". No check was loosened.

**Effect on the source pilot.** `protocol.json` and `questions-manifest.json` pin the hash of `html_tree.py`. Their
`Committed` tests fail until the pilot rebuilds its sections and re-freezes. Because the allowances moved out of
`html_tree.py`, `measure.corpus()` now pins `html-allowances.json` too.

**Tests:** 67 in `test_html_tree.py`, all passing.
