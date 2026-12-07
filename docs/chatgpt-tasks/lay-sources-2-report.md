# lay-sources-2 report: publisher FAQ pages for the source-card pilot

Branch `claude/lay-sources-2` (run by a Claude lane). Base: fast-forwarded to `claude/hello-e9r4rq` (508d075f) first, because the
register, `html_tree.py` and the lay-sources-1 report were not in the worktree's starting commit.

**How each result was obtained** (labels):
- **Fetched** 2026-12-07 by plain `curl` GET, default user agent, about 1.2 s between requests; 178 page requests plus 8 `robots.txt`
  requests. No browser, no spoofed user agent, no retries. **Tested on PC.**
- **html_tree.py** (unchanged) run on every page before it was registered. **Tested on PC.** The final run over the whole register:
  62 passed, 0 failed (48 lay-sources-1 pages + 14 new; the 2 PDFs are skipped).
- **Question counts** are a simple code count over `html_tree` rows (see "Counting method"). **Tested on PC.** The "on-topic" column is a
  **crude keyword match** (code), not a reading: treat it as an estimate.
- Topic coverage, `partial` wording, audience and third-party notes are my reading: **code-reviewed only**. No clinician reviewed anything.
- `test_register.py`: 7/7 pass with the snapshots present (hashes, printed dates, audience quotes checked against the saved bytes).
  **Not tested on device.**

## Summary

| | Goal | Result |
|---|---|---|
| New pages registered | up to 60 | **14** |
| Publisher question items | 200+ | **368** items on the 14 pages (**148** match a topic keyword) |
| Publishers | same set, no EPA, no A.D.A.M. | CDC 3, NOAA/NWS 2, NPS 9 |

The goal of 60 pages was not reachable. Publisher FAQs on the pilot topics are rare on these hosts: CDC's topic pages (heat, carbon
monoxide, rabies, ticks, wildfire smoke, winter weather, water) carry no FAQ or question headings, NWS safety pages have two FAQ pages, and
Ready.gov and MedlinePlus summaries use no question headings. The count is larger because NPS park FAQ pages are long, but most of their
items are visitor logistics (fees, hours), so only 148 of 368 match a pilot topic keyword.

## Pages added, with question counts

"Items" = distinct publisher question items found by code; "on-topic" = keyword match (crude). All entries are `audience: "lay"`, none
flagged, `recheckBy` 2027-12-07. Each entry carries a `faq` field `{items, onTopic, method}`.

| Register id | Publisher | Topics (all `partial`) | Items | On-topic |
|---|---|---|---|---|
| `cdc-radiation-faq` | CDC | nuclear first actions, fallout shelter, KI | 40 | 34 |
| `cdc-dirty-bombs-faq` | CDC | fallout shelter, KI | 6 | 4 |
| `cdc-nuclear-blast-faq` | CDC | nuclear first actions, fallout shelter, KI | 4 | 4 |
| `nws-rip-current-faqs` | NOAA/NWS | drowning rescue | 23 | 19 |
| `nws-cold-faqs` | NOAA/NWS | hypothermia signs, hypothermia treatment, frostbite | 10 | 9 |
| `nps-grca-hiking-faq` (Grand Canyon) | NPS | boil water, snakebite first aid | 41 | 14 |
| `nps-noca-food-storage-requirements` | NPS | food storage in camp, dangerous animals | 8 | 7 |
| `nps-yell-backcountry-safety` | NPS | dangerous animals, food storage | 4 | 4 |
| `nps-grsm-faqs` (Great Smoky Mtns) | NPS | dangerous animals, food storage | 69 | 10 |
| `nps-deva-faqs` (Death Valley) | NPS | dangerous animals | 18 | 5 |
| `nps-jotr-faqs` (Joshua Tree) | NPS | dangerous animals, food storage | 59 | 12 |
| `nps-noca-faqs` (North Cascades) | NPS | dangerous animals, food storage | 51 | 8 |
| `nps-seki-faqs` (Sequoia/Kings Canyon) | NPS | dangerous animals | 34 | 9 |
| `nps-lavo-faqs` (Lassen) | NPS | dangerous animals, food storage | 64 | 9 |
| **Total** | | | **368** | **148** |

Pages by topic (all partial; the `partial` field says what each lacks):

| Topic | New partial pages |
|---|---|
| Nuclear attack first actions | CDC radiation FAQ, CDC nuclear blast FAQ |
| Fallout shelter basics | the three CDC FAQs |
| Potassium iodide | the three CDC FAQs |
| Drowning rescue and first care | NWS rip current FAQ |
| Hypothermia signs / what to do, frostbite | NWS wind chill FAQ |
| Boil time, snakebite first aid | Grand Canyon hiking FAQ |
| Dangerous animals | 9 NPS pages |
| Storing food in camp | NPS North Cascades food storage, Yellowstone, Smokies, Joshua Tree, North Cascades FAQ, Lassen |

**Park-wide FAQ pages** (Smokies, Death Valley, Joshua Tree, North Cascades, Sequoia, Lassen, Grand Canyon): `scope` limits cards to the
on-topic question items; fees, hours and services are never carded. The question count of such a page is mostly not on a pilot topic.
Their value here is test questions, not card sources. The card builder must honour `scope`; it is the coordinator's call whether to keep
these as card sources or only as question sources.

**Rights and third party:** each entry cites the existing policy evidence (CDC agency materials, NWS disclaimer, NPS disclaimer), so no
new evidence page was needed. Third-party lists: the three CDC pages list their graphic conservatively (no credit printed); North Cascades
food storage lists photos credited to two named people; Yellowstone lists an embedded NPS video; Grand Canyon lists an embedded NPS
audio clip. NWS pages have none.

**Printed dates:** CDC `lastReviewed` follows lay-sources-1's rule (the later of `cdc:last_reviewed` and `cdc:last_updated`, kind set to
match): radiation FAQ April 12, 2024 (updated), dirty bombs and nuclear blast April 10, 2024 (reviewed). NPS pages print "Last updated".
NWS prints none (null).

## Counting method

Code in my scratch folder (not committed): for each page's `html_tree` rows, count distinct question items:
- a heading whose last path element ends with "?" (CDC, Smokies, Death Valley, North Cascades accordions);
- a one-line prose row ending with "?" or beginning "Q:" (Grand Canyon);
- a list item or prose row that starts with a bold, definition-term or heading element that ends with "?" in the raw HTML (NWS rip
  current, Yellowstone, Big Bend style, Joshua Tree);
- numbering ("5.") and the "Q:" prefix are stripped, so a question repeated in a list and a heading counts once.

It never reads answers or uses a model. Known limits: a question in plain text that is not bold, a heading or a "Q:" line is missed; a
bold sentence ending in "?" that is not a question is counted; the keyword filter over-counts (it matches words like "water", "safe",
"weather").

## Pages that failed html_tree (not registered; `html_tree.py` not edited)

| Page | Items it would add | Reason |
|---|---|---|
| https://www.noaa.gov/jetstream/lightning/frequently-asked-questions | 13 FAQ items (dt, in the raw page) | `table inside a list, callout or table` |
| https://www.nps.gov/yose/faqs.htm (Yosemite) | 25 headings | `left-out text holds a safety word: chrome <aside> (do not)` ("You do ..." text, sha256 321fdc2e5c2f9591...) |
| https://www.nps.gov/shen/faqs.htm (Shenandoah) | 39 | `left-out text holds a safety word: drop selector #ParkFooter (emergency)` (sha256 0f7deeea35294...) |

## Pages checked with html_tree that passed but were not registered

- Park-wide FAQs with items but at most 1 to 4 on-topic by keyword, left out rather than add pages that cover a pilot topic by one or
  two answers (items / on-topic): Yellowstone 15/2, Glacier 16/3, Mount Rainier 22/3, Acadia 35/4, Grand Teton 22/4, Big Bend 27/8,
  Arches 38/2, Canyonlands 42/6, Glacier Bay 13/1, Crater Lake 4/0, Blue Ridge 9/1, Grand Canyon general FAQ 21/1. (Big Bend's 8 are
  campfires, swimming, springs and weather answers, not card topics.) All passed html_tree. Together they hold 264 more publisher
  questions that could serve as test questions only (not registered, so not counted above).
- `weather.gov/safety/lightning-sports` (5 h2, no question headings), `nps.gov/articles/hiking-safety` (7 items, 2 on-topic), NWS lightning
  FAQ index (the questions are links to separate pages without question headings), the NWS wind chill chart page (6 items; not registered
  because it carries no audience sentence addressed to the reader).

## Blocked, not found, or not fetched

- **Blocked (403/bot wall): none.** No refusal this run.
- **robots.txt (checked once per host):** cdc.gov (`/travel/` and a few paths only), medlineplus.gov, ready.gov, nps.gov, noaa.gov,
  fs.usda.gov: none of the paths used are disallowed. weather.gov has no robots.txt (404). **fda.gov: `Crawl-Delay: 30`** for all agents, so
  no FDA page was fetched (30 s per page would not fit the 1.2 s rule); the existing `fda-ki-faq` entry was not affected.
- **Not found (404), 44 URLs** (not retried): guessed CDC FAQ and topic URLs (`heat-health/faq`, `carbon-monoxide/faq`, `rabies/faq`,
  `ticks/faq`, `wildfires/faq`, `winter-weather/faq`, `lyme/removal`, `disasters/...` and others), NWS `safety/<topic>-faqs` for
  heat, winter, tornado, flood, hurricane, tsunami, wildfire, thunderstorm, beach, airquality, fog, wind, drought, `ready.gov/extreme-heat`,
  and NPS `faqs.htm` for romo, olym, brca, whsa. The full list is in the scratch fetch log; none was a refusal.
- **Pilot hosts with no FAQ-shaped content found:** MedlinePlus health-topic summaries (summaries have no question headings; not
  fetched in this run), Ready.gov hazard pages (18 fetched, only earthquakes had 2 question headings), USFS safety pages (6 fetched,
  none), CDC topic pages (rabies, ticks, wildfires, winter weather, drinking water, carbon monoxide, extreme heat; none, one h3 or h4
  each).

## Coverage before and after (cardable lay sources)

Counting the lay-sources-1 rules (a withheld source is not counted). Because every new page is `partial`, **no topic changed class** (no
topic went none to partial or partial to full).

| Topic | Before | After |
|---|---|---|
| Drowning rescue and first care | partial (NOAA JetStream) | partial (adds NWS, same publisher family) |
| Hypothermia signs, hypothermia treatment, frostbite | full (CDC) | full (CDC) + partial NWS, a second publisher |
| Snakebite what to do | full (CDC) | full (CDC) + partial NPS |
| Boil time | full (CDC, Ready.gov) | unchanged + partial NPS |
| KI, nuclear first actions, fallout shelter | full (2 publishers) | unchanged + 3 partial CDC pages (same publisher as the full CDC source) |
| Dangerous animals, food storage in camp | full (NPS) | unchanged + 9 partial NPS pages (same publisher) |
| Still **none** | fracture splinting, sucking chest wound, burn first aid (withheld), 8 non-medical topics | unchanged |

The new pages therefore add test questions and, for a few topics, a second partial publisher. They do not close any coverage gap. The 3
medical topics with no cardable source and the 8 non-medical topics with none stay open.

## What I did not do

- No MedlinePlus, FDA, EPA or USFS page was added.
- No change to `html_tree.py`, to `tools/kit/`, or to any lay-sources-1 entry.
- The 148 on-topic count and the topic and `partial` wording were not read by anyone but me.
- Not pushed, not merged.

## Files

- `tools/knowledge/source-pilot/register.json`: 14 new entries (64 sources in all).
- `tools/knowledge/source-pilot/test_register.py`: size bound 20 to 110; checks the new `faq` field; plants one more bad entry.
- Snapshots (14 raw HTML bodies, named by SHA-256) are in the main checkout's gitignored `tools/knowledge/source-pilot/files/`
  (61 existing files untouched, none overwritten).
