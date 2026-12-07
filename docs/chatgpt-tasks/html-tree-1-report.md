# html-tree-1 report: publisher HTML pages into section rows

**Fixtures only.** lay-sources-1's snapshots (`tools/knowledge/source-pilot/files/`, `register.json`) are not on this
branch, so nothing here ran on them. Every result is on the saved fixtures in `tools/library/html-fixtures/`: one
hand-written synthetic page and six real US-government pages fetched 2026-12-07 (plain GET, default user agent, one
page per site; none refused). Labels: **tested on PC (fixtures)**; **not run on lay-sources-1 snapshots**; no device
part (PC tool).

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
  text the page hides (`hidden`, `display:none`, screen-reader-only classes), except collapsed accordions and tab
  panels, which the reader opens with a tap (USWDS marks them `hidden`); the site's drop selectors; "related"
  sections named by heading; in-page jump-link lists. Images are never carded: each with alt text gets an
  "image skipped" note (empty alt is decorative, no note).
- Every left-out region inside the main content is listed in the page result (`leftOut`): the rule that left it out,
  its first 120 characters, the SHA-256 of its whole text and the safety words it holds. Text inside scripts, styles
  and other text-less elements is not page text and is not listed. Every skipped iframe, video, audio, object, embed
  or canvas leaves an "embedded <kind> skipped" note with its title, aria-label and source host, when it has them.
  Both extractions produce these notes and the parse check compares them.
- Fails closed, no rows written: unknown host or `http:`; MedlinePlus encyclopedia, drug and herb paths (licensed
  text); a content selector matching nothing; layout tables (`role="presentation"`); a table inside a list, callout
  or table; text loose in a table; a reversed `ol`; any parser exception; a file whose SHA-256 differs from the
  register; a missing snapshot; any difference between the two extractions; left-out text holding a safety word,
  unless that exact text was reviewed (below).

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

`tools/.venv-docling/Scripts/python -I -B tools/library/test_html_tree.py`: **47 tests, OK, none skipped.** (The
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
role, info and warning together), `media.html` (iframe, audio, video, object, embed, canvas, one inside a hidden
region and one in a dropped section), `dropped-safety.html` (visually hidden "Never run a stove inside a tent.", fails)
and `dropped-allowed.html` (a related section holding "Carbon Monoxide Poisoning", passes only with its allowance).

**7 passed, 0 failed.** Each real fixture gives the same rows and notes as the full page it was cut from.

The synthetic page covers: headings with a skipped level; a nested `ul` inside an `ol` item with text after it; `ol`
with `value="5"` and `type="a"`; a table with caption, `colspan`, `rowspan` and a short row; a warning callout with
its own heading and list; images with and without alt text; share buttons; a related-pages block; a related section
by heading; an aside; a footer; hidden text; a collapsed accordion.

Register run (temporary register, fixtures stored by SHA-256 as lay-sources-1 stores them): 6 of 6 real pages
written and validated. Failures reported with no rows written: missing file, `nps.gov` (no selector), a MedlinePlus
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

## Per-site selectors

Selector syntax: one compound selector each (tag, `#id`, `.class`, `[attr]`, `[attr=value]`), no combinators. Main:
every selector must match; matches are read in document order. Drop: left out with everything inside.

| Host | Main | Drop | Sections left out (by heading) | Refused paths | Checked on |
|---|---|---|---|---|---|
| cdc.gov | `.syndicate` (CDC's own mark for syndicated content) | `.noindex`, `.page-mobile-bar`, `.related-pages`, `[data-journey-next]`, `.dfe-section__nav` | — | — | https://www.cdc.gov/heat-health/about/index.html |
| ready.gov | `#block-uswds-ready-page-title`, `#block-uswds-ready-ready2017-system-main` | `.fema-link` (jump links) | Additional Resources | — | https://www.ready.gov/heat |
| weather.gov | `h1.location-pagetitle`, `div.cms-content` | `.one-third-last` (side column) | — | — | https://www.weather.gov/safety/heat-illness |
| medlineplus.gov | `div.page-title`, `section#topsum_section` | — | — | `^/(spanish/)?(ency\|druginfo\|herb)/` | https://medlineplus.gov/heatillness.html |
| epa.gov | `article.article` | `.box--related-info` | — | — | https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water |
| fda.gov | `h1.content-title`, `div[role=main]` | `a.btn` (Print & Share, language) | Related Resources | — | https://www.fda.gov/food/buy-store-serve-safe-food/food-and-water-safety-during-power-outages-and-floods |

Not recorded, so they fail closed with "no content selector recorded": nps.gov, USFS (fs.usda.gov), fema.gov and
every other host. Each needs a look at a real page before it is added.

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
  in-page link list or "On this page" list) loses nothing and needs no allowance (`"repeats": "kept headings"`). One
  link that is not a kept heading and it fails (tested).
- Of the six real fixtures, **one needed an allowance**: Ready's "Additional Resources" section, a list of links to
  other publications whose last title is "Warning Signs and Symptoms of Heat-Related Illness" (CDC). FDA's jump list
  holds "emergencies" but every link repeats a heading kept below (exempt). CDC, NWS, MedlinePlus and EPA leave out
  no text with a safety word.

## Rows of three pages, in full

Made by `html_tree.py` from the fixtures at this commit. Text is verbatim, including the publishers' own slips
(EPA's "paperboiling water towel" and "cleaners.If" are in the page's HTML) and no-break spaces (U+00A0, invisible
here).

### NWS: Heat Cramps, Exhaustion, Stroke (weather.gov)

**1. prose** — path: Heat Cramps, Exhaustion, Stroke

```text
During extremely hot and humid weather, your body's ability to cool itself is challenged. When the body heats too rapidly to cool itself properly, or when too much fluid or salt is lost through dehydration or sweating, body temperatures rise and you or someone you care about may experience a heat-related illness. It is important to know the symptoms of extreme heat exposure and the appropriate responses. The Centers for Disease Control and Prevention (CDC) provides a list of warning signs and symptoms of heat illness, and recommended first aid steps. Some of these symptoms and steps are listed below.
```

**2. prose** — path: Heat Cramps, Exhaustion, Stroke › Heat Cramps

```text
Heat cramps may be the first sign of heat-related illness, and may lead to heat exhaustion or stroke.
```

**3. list** — path: Heat Cramps, Exhaustion, Stroke › Heat Cramps

```text
• Symptoms: Painful muscle cramps and spasms usually in legs and abdomen. Heavy sweating.
• First Aid: Apply firm pressure on cramping muscles or gently massage to relieve spasm. Give sips of water unless the person complains of nausea, then stop giving water. 

Seek immediate medical attention if cramps last longer than 1 hour.
```

**4. list** — path: Heat Cramps, Exhaustion, Stroke › Heat Exhaustion

```text
• Symptoms: Heavy sweating; weakness or tiredness; cool, pale, clammy skin; fast, weak pulse; muscle cramps; dizziness, nausea or vomiting; headache; fainting.
• First Aid: Move person to a cooler environment, preferably a well air-conditioned room. Loosen clothing. Apply cool, wet cloths or have person sit in a cool bath. Offer sips of water. 

Seek immediate medical attention if the person vomits, symptoms worsen or last longer than 1 hour
```

**5. list** — path: Heat Cramps, Exhaustion, Stroke › Heat Stroke

```text
• Symptoms: Throbbing headache; confusion; slurred speech; nausea; dizziness; body temperature above 103°F; hot, red, dry or damp skin; rapid and strong pulse; fainting; loss of consciousness.
• First Aid: Call 911 or get the victim to a hospital immediately. Heat stroke is a severe medical emergency. Delay can be fatal. Move the victim to a cooler, preferably air-conditioned, environment. Reduce body temperature with cool cloths or bath. Use fan if heat index temperatures are below the high 90s. A fan can make you hotter at higher temperatures. Do NOT give fluids.
```

**6. prose** — path: Heat Cramps, Exhaustion, Stroke › Heat Stroke

```text
Using a fan to blow air in someone’s direction may actually make them hotter if heat index temperatures are above the 90s. For more information on all of these heat related illnesses, see the Centers for Disease Control and Prevention (CDC) site.
```

Notes:
- no words, left out (kind 'prose', text '\xa0') — under Heat Cramps, Exhaustion, Stroke
- image skipped (alt 'heat') — under Heat Cramps, Exhaustion, Stroke
- no words, left out (kind 'prose', text '\xa0') — under Heat Cramps, Exhaustion, Stroke
- no words, left out (kind 'prose', text '\xa0') — under Heat Cramps, Exhaustion, Stroke › Heat Stroke

### MedlinePlus: Heat Illness (medlineplus.gov)

**1. prose** — path: Heat Illness

```text
Also called: Heat exhaustion, Heat stroke, Sunstroke
```

**2. prose** — path: Heat Illness › Summary

```text
Your body normally cools itself by sweating. During hot weather, especially when it is very humid, sweating just isn't enough to cool you off. Your body temperature can rise to dangerous levels and you can develop a heat illness.
```

**3. prose** — path: Heat Illness › Summary

```text
Most heat illnesses happen when you stay out in the heat too long. Exercising and working outside in high heat can also lead to heat illness. Older adults, young children, and those who are sick or overweight are most at risk. Taking certain medicines or drinking alcohol can also raise your risk.
```

**4. prose** — path: Heat Illness › Summary

```text
Heat-related illnesses include:
```

**5. list** — path: Heat Illness › Summary

```text
• Heat stroke - a life-threatening illness in which body temperature may rise above 106 °F (41 °C) in minutes. Symptoms include dry skin, a rapid, strong pulse, dizziness, nausea, and confusion. If you see any of these signs, get medical help right away.
• Heat exhaustion - an illness that can happen after several days of exposure to high temperatures and not enough fluids. Symptoms include heavy sweating, rapid breathing, and a fast, weak pulse. If it is not treated, it can turn into heat stroke.
• Heat cramps - muscle pains or spasms that happen during heavy exercise. You usually get them in your abdomen, arms, or legs.
• Heat rash - skin irritation from excessive sweating. It is more common in young children.
```

**6. prose** — path: Heat Illness › Summary

```text
You can lower your risk of heat illness by drinking fluids to prevent dehydration, replacing lost salt and minerals, and limiting your time in the heat.
```

**7. prose** — path: Heat Illness › Summary

```text
Centers for Disease Control and Prevention
```

Notes: none.

### EPA: Emergency Disinfection of Drinking Water (epa.gov)

**1. prose** — path: Emergency Disinfection of Drinking Water

```text
In an emergency situation where regular water service has been interrupted – like a hurricane, flood, or water pipe breakage – local authorities may recommend using only bottled water, boiled water, or disinfected water until regular water service is restored. The instructions below show you how to boil and disinfect water to kill most disease-causing microorganisms that may be present in the water. However, boiling or disinfection will not destroy other contaminants, such as heavy metals, salts, and most other chemicals. 
```

**2. prose** — path: Emergency Disinfection of Drinking Water

```text
Print Emergency Disinfection of Drinking Water document.
```

**3. prose** — path: Emergency Disinfection of Drinking Water

```text
ONLY USE WATER THAT HAS BEEN PROPERLY DISINFECTED FOR DRINKING, COOKING, MAKING ANY PREPARED DRINK, WASHING DISHES AND FOR BRUSHING TEETH.
```

**4. list** — path: Emergency Disinfection of Drinking Water

```text
• Use bottled water or water you have properly prepared and stored as an emergency water supply.
• Boil water, if you do not have bottled water. Boiling is sufficient to kill pathogenic bacteria, viruses and protozoa (WHO, 2015).
  • If water is cloudy, let it settle and filter it through a clean cloth, paperboiling water towel, or coffee filter.
  • Bring water to a rolling boil for at least one minute. At altitudes above 5,000 feet (1,000 meters), boil water for three minutes.
  • Let water cool naturally and store it in clean containers with covers.        
  • To improve the flat taste of boiled water, add one pinch of salt to each quart or liter of water, or pour the water from one clean container to another several times.
• Disinfect water using household bleach, if you can’t boil water. Only use regular, unscented chlorine bleach products that are suitable for disinfection and sanitization as indicated on the label. The label may say that the active ingredient contains 6 or 8.25% of sodium hypochlorite. Do not use scented, color safe, or bleaches with added cleaners.If water is cloudy, let it settle and filter it through a clean cloth, paper towel, or coffee filter.
  • Locate a clean dropper from your medicine cabinet or emergency supply kit.
  • Locate a fresh liquid chlorine bleach or liquid chlorine bleach that is stored at room temperatures for less than one year.
  • Use the table below as a guide to decide the amount of bleach you should add to the water, for example, 8 drops of 6% bleach, or 6 drops of 8.25% bleach, to each gallon of water. Double the amount of bleach if the water is cloudy, colored, or very cold. 
  • Stir and let stand for 30 minutes. The water should have a slight chlorine odor. If it doesn’t, repeat the dosage and let stand for another 15 minutes before use.
  • If the chlorine taste is too strong, pour the water from one clean container to another and let it stand for a few hours before use.
```

**5. table** — path: Emergency Disinfection of Drinking Water

```text
Volume of Water | Amount of 6% Bleach to Add* | Amount of 8.25% Bleach to Add*
1 quart/liter | 2 drops | 2 drops
1 gallon | 8 drops | 6 drops
2 gallons | 16 drops (1/4 tsp) | 12 drops (1/8 teaspoon)
4 gallons | 1/3 teaspoon | 1/4 teaspoon
8 gallons | 2/3 teaspoon | 1/2 teaspoon
```

cells:

| Volume of Water | Amount of 6% Bleach to Add* | Amount of 8.25% Bleach to Add* |
|---|---|---|
| 1 quart/liter | 2 drops | 2 drops |
| 1 gallon | 8 drops | 6 drops |
| 2 gallons | 16 drops (1/4 tsp) | 12 drops (1/8 teaspoon) |
| 4 gallons | 1/3 teaspoon | 1/4 teaspoon |
| 8 gallons | 2/3 teaspoon | 1/2 teaspoon |

**6. prose** — path: Emergency Disinfection of Drinking Water

```text
*Bleach may contain 6 or 8.25% sodium hypochlorite.
```

**7. list** — path: Emergency Disinfection of Drinking Water › Additional Water Guidance

```text
• Prepare and store an emergency water supply. Visit the Federal Emergency Management Agency (FEMA) Website for additional guidance on preparing and storing an emergency water supply.
• Look for other sources of water in and around your home. Although bottled water is your best choice, you may be able to find other sources of water by melting ice cubes or draining your hot water tank or pipes. You can also use river or lake water. It is generally better to use flowing water than still, stagnant water. However, do not use water with floating material in it or water that has a dark color or questionable odor. Regardless of the source, treat the water by following the instructions on the main page above. If you have a well on your property that has been flooded, make sure to disinfect and test the well water after the flood. Contact your state or local health department for advice or review our "What to do With Your Private Well After a Flood" document. 
• Consider how the water looks and how to filter it if needed. Disinfection does not work as well when water is cloudy or colored. If water is cloudy, let it settle. Then filter the water through a clean cloth, paper towel, or coffee filter. Store the settled and filtered water in clean containers with covers.
```

**8. prose** — path: Emergency Disinfection of Drinking Water › Other Disinfection Methods

```text
If you don’t have liquid bleach, you can use one of the other disinfection methods described below.
```

**9. list** — path: Emergency Disinfection of Drinking Water › Other Disinfection Methods

```text
• Granular calcium hypochlorite. The first step is to make a chlorine solution that you will use to disinfect your water. For your safety, do it in a ventilated area and wear eye protection. Add one heaping teaspoon (approximately ¼ ounce) of high-test granular calcium hypochlorite (HTH) to two gallons of water and stir until the particles have dissolved. The mixture will produce a chlorine solution of approximately 500 milligrams per liter. To disinfect water, add one part of the chlorine solution to each 100 parts of water you are treating. This is about the same as adding 1 pint (16 ounces) of the chlorine solution to 12.5 gallons of water. If the chlorine taste is too strong, pour the water from one clean container to another and let it stand for a few hours before use. CAUTION: HTH is a very powerful oxidant. Follow the instructions on the label for safe handling and storage of this chemical.
• Common household iodine (or “tincture of iodine”). You may have iodine in your medicine cabinet or first aid kit. Add five drops of 2% tincture of iodine to each quart or liter of water that you are disinfecting. If the water is cloudy or colored, add 10 drops of iodine. Stir and let the water stand for at least 30 minutes before use.
• Water disinfection tablets. You can disinfect water with tablets that contain chlorine, iodine, chlorine dioxide, or other disinfecting agents. These tablets are available online or at pharmacies and sporting goods stores. Follow the instructions on the product label as each product may have a different strength.
```

**10. list** — path: Emergency Disinfection of Drinking Water › More Information

```text
• World Health Organization (WHO), 2015. Technical Briefing on Boil Water
• Safe Drinking Water Hotline 1-800-426-4791
```

Notes:
- image skipped (alt 'A pot of boiling water') — under Emergency Disinfection of Drinking Water
- image skipped (alt 'A bottle of bleach') — under Emergency Disinfection of Drinking Water
- image skipped (alt 'Glass containers') — under Emergency Disinfection of Drinking Water
- image skipped (alt 'Water being poured through a filter/') — under Emergency Disinfection of Drinking Water › Additional Water Guidance

## What a real snapshot might break

1. **Charset.** NWS declares UTF-8 only inside `<body>` (about 18 KB in, past the 1,024-byte prescan). The two sides
   agree here, but a different snapshot or libxml2 build could split them; the page would then fail (closed).
   lay-sources-1 should record the HTTP `Content-Type` charset; html_tree reads `charset` or `contentType` from the
   register entry.
2. **Register shape** is assumed: a list (or `{"entries": [...]}`) with `id`, `file` (relative to the register, or a
   name in `files/`), `sha256`, `url`, `title` (pack.py needs it), and optional `format` / `contentType` / `charset`.
   Other field names need `snapshot()`, `is_html()` and `charset_of()` adjusted.
3. **Snapshot form.** A raw HTTP body is expected. A browser "save page" or a script-rendered DOM differs (content
   built by script may be missing or extra); MHTML and WARC are not read.
4. **Other templates on the same site.** Each selector was checked on one page. Another template (older CDC pages,
   Ready landing pages, other NWS sections, FDA consumer updates, other EPA layouts) may match nothing (fails
   closed) or carry a chrome block the drop list does not know (it would pass as content). Look at each new template.
5. **Warning by class name.** Fixed in the send-back: info, success and notice callouts are prose. Ready's FEMA notice
   for disaster survivors stays a warning row: FEMA marks it only `fema-callout fcf6f6 alert`, an alert of no stated
   kind, which is treated as the serious one. Over-labelling, not lost text.
6. **Kept as prose though arguably chrome:** figure captions, EPA's "Print Emergency Disinfection of Drinking Water
   document." link line, MedlinePlus's "Centers for Disease Control and Prevention" attribution line. Headings keep
   their no-break spaces (Ready's "Summer Break" heading ends in two).
7. **Left out, now listed:** hidden text, forms and dropped blocks are `leftOut` regions; iframes and media are
   notes. Hidden content that is not a USWDS accordion or tab panel (another framework's collapsed panel) is still
   left out, but it is listed and safety-checked, so a collapsed warning fails the page instead of vanishing.
8. **Lists and tables:** text after a nested list is an unindented continuation line (marker ""); overlapping spans
   fail the page; a `rowspan` is clipped at the end of the table, not of its row group.
9. **Parser versions.** The Windows lxml wheel bundles libxml2 2.11.9; libxml2 2.14 moved to an HTML5 tokenizer. A
   different build could change results: pages would fail, not pass wrongly, unless both sides converge on the same
   wrong reading. `report.json` records both versions.

## Known limits

- **Neither parser is HTML5-standard.** libxml2 2.11 is an HTML 4-era parser (it does not know `<embed>`, `<source>`
  or `<wbr>` as void elements), and `html.parser` is only a tokenizer: our own stack applies a subset of HTML's
  implied-end rules. A page both read wrongly in the same way would pass.
- **Recommended: `html5lib` as a third extraction** (pure Python, WHATWG tree builder, reads pages as browsers do).
  It waits on the owner's OK to install; nothing was installed.
- **The shared configuration is not independently checked.** Site selectors, drop lists, dropped sections, the tag
  tables and the hidden-class list are used by both extractions, so a selector that drops real guidance drops it on
  both sides and the parse check cannot see it.
- **Mitigation: the left-out accounting above.** Every left-out region is listed with the digest of its whole text,
  and a safety word in it fails the page unless that exact text was reviewed. It does not catch dropped guidance
  without any safety word (for example "Drink water slowly."); the listed regions are there for a reviewer to read.

## Fixtures

Seven files, all under 50 KB. Each real fixture opens with a comment naming its US-government URL, the fetch date and
method, and what was stripped (scripts, styles, SVG, iframes, comments, link and most meta tags; MedlinePlus: 11
link-category sections outside the summary; NWS: the footer contact block). Text is otherwise unchanged and each gives the same rows
and notes as the full page. The Ready fixture keeps FEMA's public help-desk address inside its warning callout
(publisher text in the main content, used by a test). Drupal `data-contextual-token` attributes are left as served.

## Commits (branch `claude/html-tree-1`, not pushed)

- `0e7e2404` publisher HTML pages into section rows, with a second-parser check
- `8ca0040f` fixtures and tests (33), incl. planted differences per class
- `1a689264` keep collapsed accordion and tab panels (USWDS marks them hidden)
- `4085d16f` NWS fixture without the footer contact block
- `73ed6337` this report, first version
- `c2ff7089` warning rows only for warning / caution / danger / emergency / error callouts (send-back fix 1)
- `a9526421` every skipped iframe, video, audio, object, embed or canvas leaves a note (fix 2)
- `f5d641c0` every left-out region listed; a safety word in left-out text fails the page unless reviewed (fix 3)
- report update: fixes 1-3 and Known limits (fix 4)
