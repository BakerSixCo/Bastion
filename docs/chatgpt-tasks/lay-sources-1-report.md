# lay-sources-1 report: public-facing federal sources for the source-card pilot

Branch `claude/lay-sources-1` (run by a Claude lane instead of ChatGPT; spec `docs/chatgpt-tasks/tasks/lay-sources-1.md`).

**How each result was obtained:**
- **Fetched** 2026-12-07 by plain HTTP GET: the first 13 requests used Python urllib's default user agent, the rest
  curl's default user agent. About 1.2 s between requests, 104 requests in all. No browser, no spoofed user agent, no
  retries around a refusal.
- **Snapshots** are the raw response bodies, exactly as received. Hashes, printed dates, audience quotes and rights quotes are **checked by
  code**: `python -I tools/knowledge/source-pilot/test_register.py` passes 7/7, and a mutation check fails it.
- **Topic coverage** ("full" or "partial") is my own reading of each page: **code-reviewed only**. No clinician has
  reviewed it.
- **The fit with html-tree-1** is code-reviewed only. I read `html_tree.py` on `claude/html-tree-1` but did not run it.
- **Not tested on device.**

## Summary

**Register:** 50 sources in `tools/knowledge/source-pilot/register.json`. Each snapshot sits in `files/`, which is
gitignored.

**Evidence pages:** 11, each the publisher's own rights or audience statement, snapshotted and quoted:
- 9 rights pages: CDC, MedlinePlus, NWS, NPS, EPA, FDA, USFS, FEMA, and the Ready.gov reprint terms;
- 2 audience pages: MedlinePlus "About" and the NWS lightning hub.

**Publishers (8):**

| Publisher | Sources |
|---|---|
| CDC, including NIOSH | 17 |
| NLM MedlinePlus (summaries only) | 11 |
| NPS | 9 |
| FEMA / Ready.gov | 6 |
| NOAA / NWS | 3 |
| USFS | 2 |
| EPA | 1 |
| FDA | 1 |

**Formats:** 48 HTML and 2 PDF. Both PDFs have no working HTML version:
- CDC's wound-care page only links to its PDF;
- Ready.gov's "Until Help Arrives" HTML page redirects to a host that does not resolve.

**Decisions applied (coordinator, 2026-12-07):**
- `recheckBy` is now `retrieved` + 12 months for every page; `lastReviewed` stays exactly as printed.
- Not carded: EPA (site terms) and Ready.gov burns (rights unverified).
- Independence follows the organization each page credits as its content source.

Counts below are **cardable** sources: any `flags`, or a `scope` that starts "Not carded:", withholds a source from the
card builder.

**Medical topics (31):**

| Result | Topics |
|---|---|
| A cardable lay source covers the whole topic | 18 of 31 |
| Only partial cardable sources | 10 |
| No cardable source | 3: `fracture-splinting`, `sucking-chest-wound`, and `burn-first-aid` (its only source, `ready-burns`, is withheld) |

Two independent sources fully cover 3 topics:
- `heat-exhaustion-treatment` and `heat-stroke-signs-treatment` (CDC and NPS);
- `potassium-iodide-radiation` (CDC and FDA).

The snakebite cards drop to CDC alone: the Yosemite page is withheld (flag `conflicts-with-newer-source`).

**Non-medical topics (24):**

| Result | Topics |
|---|---|
| Covered | 13 |
| Only partial | 3 |
| No cardable source | 8 |

`ground-to-air-signals` has only the Sequoia page. It is withheld (flag `medical-sections-outdated`) until the builder
honours its non-medical scope.

**Registered, counting withheld sources:**
- medical: 19 full, 10 partial, 2 none;
- non-medical: 13 full, 4 partial, 7 none.

All 50 sources are `audience: "lay"`. No clinician or health-care-provider page is registered.

**Independence rule** (confirmed by the coordinator): a source counts as the organization it credits as the
content's source (field `contentSource`):
- MedlinePlus summaries:
  - credited to CDC count as CDC;
  - credited to an NIH institute count as that institute (NINDS, NIDDK, NHLBI, NIAMS);
  - written by NLM count as NLM.
- NWS "Heat Cramps, Exhaustion, Stroke" says its list is CDC's, so it counts as CDC.

NIOSH counts as CDC.

## Coverage: topic, lay sources, publishers

In the tables:
- **(P)** marks a partial source. The register's `partial` field says what each one lacks.
- **(not carded)** marks a withheld source. It is listed but not counted.
- **Publishers** shows the credited content source.
- **Independent** counts cardable sources after the rule above: "full" counts only sources that cover the whole topic,
  "any" also counts partial ones.

### Medical (31)

| Topic (card) | Lay sources | Publishers | Independent |
|---|---|---|---|
| altitude-illness-treatment | cdc-travel-high-altitudes, nps-romo-acute-mountain-sickness (P) | CDC, NPS | 1 full / 2 any |
| altitude-sickness-recognition | cdc-travel-high-altitudes, nps-romo-acute-mountain-sickness (P) | CDC, NPS | 1 full / 2 any |
| anaphylaxis-recognition-treatment | cdc-niosh-insects-scorpions (P), medlineplus-anaphylaxis | CDC, NLM | 1 full / 2 any |
| animal-bite-first-aid | cdc-rabies-prevention (P), medlineplus-animal-bites (P) | CDC | 0 full / 1 any |
| bleeding-severe-limb | ready-until-help-arrives (P) | FEMA | 0 full / 1 any |
| burn-first-aid | ready-burns (not carded) | - | 0 full / 0 any |
| carbon-monoxide-poisoning | cdc-carbon-monoxide-basics (P) | CDC | 0 full / 1 any |
| choking-adult | medlineplus-choking (P) | NLM | 0 full / 1 any |
| cpr-adult | medlineplus-cpr | NLM | 1 full / 1 any |
| dehydration-signs | medlineplus-dehydration | NLM | 1 full / 1 any |
| diarrhea-field-care | cdc-treating-cholera (P), medlineplus-diarrhea | CDC, NIDDK | 1 full / 2 any |
| drowning-rescue-care | noaa-rip-current-safety (P) | NOAA | 0 full / 1 any |
| eye-injury-first-aid | medlineplus-eye-injuries (P) | NLM | 0 full / 1 any |
| fracture-splinting | none | - | 0 full / 0 any |
| frostbite-treatment | cdc-preventing-frostbite | CDC | 1 full / 1 any |
| head-injury-warning-signs | cdc-concussion-signs (P), medlineplus-head-injuries | CDC, NINDS | 1 full / 2 any |
| heat-exhaustion-treatment | cdc-niosh-heat-related-illnesses, nws-heat-illness, nps-grca-summer-hike-smart | CDC, NPS | 2 full / 2 any |
| heat-stroke-signs-treatment | cdc-niosh-heat-related-illnesses, nws-heat-illness, nps-grca-summer-hike-smart | CDC, NPS | 2 full / 2 any |
| hypothermia-signs | cdc-preventing-hypothermia | CDC | 1 full / 1 any |
| hypothermia-treatment | cdc-preventing-hypothermia | CDC | 1 full / 1 any |
| insect-sting-bite-care | cdc-niosh-insects-scorpions | CDC | 1 full / 1 any |
| oral-rehydration-solution | cdc-treating-cholera (P), medlineplus-dehydration (P) | CDC, NLM | 0 full / 2 any |
| potassium-iodide-radiation | cdc-potassium-iodide, fda-ki-faq | CDC, FDA | 2 full / 2 any |
| shock-recognition-treatment | medlineplus-shock (P), ready-until-help-arrives (P) | FEMA, NHLBI | 0 full / 2 any |
| snakebite-do-not | cdc-niosh-venomous-snakes, cdc-animals-after-disaster, nps-yose-rattlesnakes (not carded) | CDC | 1 full / 1 any |
| snakebite-first-aid | cdc-niosh-venomous-snakes, cdc-animals-after-disaster, nps-yose-rattlesnakes (not carded) | CDC | 1 full / 1 any |
| spider-scorpion-bite-care | cdc-niosh-venomous-spiders (P), cdc-niosh-insects-scorpions (P), medlineplus-spider-bites (P) | CDC, NLM | 0 full / 2 any |
| sprain-strain-care | medlineplus-sprains-strains (P) | NIAMS | 0 full / 1 any |
| sucking-chest-wound | none | - | 0 full / 0 any |
| wound-cleaning | cdc-emergency-wound-care | CDC | 1 full / 1 any |
| wound-infection-signs | cdc-emergency-wound-care | CDC | 1 full / 1 any |

### Non-medical (24)

| Topic (card) | Lay sources | Publishers | Independent |
|---|---|---|---|
| dangerous-animals-encounter | nps-7-ways-watch-wildlife | NPS | 1 full / 1 any |
| debris-shelter | none | - | 0 full / 0 any |
| edibility-test | none | - | 0 full / 0 any |
| emergency-food-supply | ready-food | FEMA | 1 full / 1 any |
| fallout-shelter-basics | cdc-radiation-get-inside, ready-radiation | CDC, FEMA | 2 full / 2 any |
| find-direction-sun-shadow | none | - | 0 full / 0 any |
| find-direction-watch | none | - | 0 full / 0 any |
| find-north-star | nps-ozark-night-sky (P) | NPS | 0 full / 1 any |
| fire-in-wet-conditions | none | - | 0 full / 0 any |
| fire-starting-methods | nps-campfires (P) | NPS | 0 full / 1 any |
| food-storage-animals-camp | nps-7-ways-watch-wildlife (P), nps-bear-safety-storing-food | NPS | 1 full / 1 any |
| go-kit-contents | ready-build-a-kit | FEMA | 1 full / 1 any |
| ground-to-air-signals | usfs-sequoia-brave-the-elements (not carded) | - | 0 full / 0 any |
| latrine-cat-hole | nps-olympic-wilderness-sanitation | NPS | 1 full / 1 any |
| lightning-safety | nws-lightning-outdoors, usfs-sequoia-brave-the-elements (not carded) | NOAA | 1 full / 1 any |
| lost-what-to-do | usfs-if-you-get-lost, usfs-sequoia-brave-the-elements (not carded) | USFS | 1 full / 1 any |
| nuclear-detonation-first-actions | cdc-radiation-get-inside, ready-radiation | CDC, FEMA | 2 full / 2 any |
| river-crossing | nps-safe-river-crossings | NPS | 1 full / 1 any |
| shelter-site-selection | none | - | 0 full / 0 any |
| snow-cave | none | - | 0 full / 0 any |
| tinder-kindling-fuel | nps-campfires (P) | NPS | 0 full / 1 any |
| water-bleach-dose | cdc-make-water-safe, ready-water, epa-emergency-disinfection (not carded) | CDC, FEMA | 2 full / 2 any |
| water-boil-time | cdc-make-water-safe, ready-water, nps-olympic-wilderness-sanitation (P), epa-emergency-disinfection (not carded) | CDC, FEMA, NPS | 2 full / 3 any |
| water-storage-emergency | cdc-emergency-water-supply, ready-water | CDC, FEMA | 2 full / 2 any |

## Topics with no lay source, and why

### Medical, no cardable source

**`fracture-splinting`.** No federal lay page found that gives splinting steps.
- MedlinePlus "Fractures" (checked) describes how to recognize a fracture and its treatment by professionals.
- That page has no splinting steps, so it is not registered.
- No CDC, Ready.gov or NPS page was found.

**`sucking-chest-wound`.** No federal lay page found.
- The MedlinePlus "Chest Injuries and Disorders" summary has no first aid.
- Open-chest-wound care appears only in trained or military material (TCCC, CERT), which is not lay.

**`burn-first-aid`.** Ready.gov "Preventing and Treating Burns" is registered but **not carded**.
- Flag `rights-unverified`; its scope starts "Not carded:" until the care text is shown to be FEMA's own.
- No other federal lay burn page was found. MedlinePlus "Burns" has no first-aid steps.

### Medical, partial only (what is missing)

- **Choking:** MedlinePlus names back blows and abdominal thrusts but gives no steps.
- **Oral rehydration solution:**
  - no home recipe on any federal lay page found;
  - CDC Cholera says "start drinking ORS";
  - MedlinePlus Dehydration mentions ORS for children.
- **Eye injury:** chemical burns only.
- **Sprain:** rest, ice, compression and medicines are named; no elevation and no how-to.
- **Shock:**
  - signs plus "get help" (MedlinePlus);
  - keep the person warm (FEMA).
  - There are no first-aid steps.
- **Carbon monoxide:**
  - CDC covers symptoms and prevention, but no what-to-do steps.
  - I found no USFA (FEMA) CO page with what-to-do steps by search.
- **Drowning:** the NOAA rip-current page covers getting help and throwing something that floats. Nothing on in-water
  rescue or first care (CPR comes from `medlineplus-cpr`).
- **Animal bite:** washing plus seeing a professional about rabies.
- **Spider and scorpion:** each source is partial, but two CDC NIOSH pages together cover both.
- **Severe limb bleeding:** the pressure steps and when to use a tourniquet are in the FEMA text. The step-by-step
  tourniquet list is a graphic, not in the text layer.

### Non-medical, no source

**Bushcraft topics** (`debris-shelter`, `snow-cave`, `shelter-site-selection`, `fire-in-wet-conditions`,
`find-direction-sun-shadow`, `find-direction-watch`):
- Federal lay pages do not teach them. NPS and USFS pages tell visitors to plan and carry gear, not to improvise.
- These live in trained or military manuals (FM 3-05.70, ATP 3-50.21), which non-medical cards may use with a label,
  per the design.

**`edibility-test`:** decided, **no card**. Such a question will get "No matching source found" plus library results.
No federal lay source teaches the test.

**`tinder-kindling-fuel`:** a clear tinder/kindling/fuel breakdown exists at
https://www.fs.usda.gov/r09/huron-manistee/fire/prevention. It is **not registered** because:
- it is introduced as "tips from Smokey Bear";
- the Smokey Bear campaign is run with the Ad Council and the National Association of State Foresters;
- the name and character are protected by federal law (18 U.S.C. 711);
- the text's rights are unverified.

The coordinator confirmed that it stays out.

**`ground-to-air-signals`:** only `usfs-sequoia-brave-the-elements`, which is withheld (see above).

## Blocked and failed URLs

| URL | Result | Tool |
|---|---|---|
| https://www.ready.gov/about-us | **403 blocked** (Akamai "Access Denied") | Python urllib default UA; not retried with another tool |
| https://www.usda.gov/policies-and-links | **403 blocked** | curl default UA |
| https://community.fema.gov/until-help-arrives | **unreachable**: host name does not resolve | curl |
| https://www.ready.gov/you-are-help-until-help-arrives | 301 to community.fema.gov (above), so **unreachable** | curl |

**Disclosed deviation (accepted by the coordinator, 2026-12-07):**
- After the ready.gov/about-us 403, the other ready.gov pages were fetched with curl's default user agent. Each
  answered 200 to a first plain GET.
- The refused URL was not retried.
- curl sent its own, true user agent; nothing was spoofed.
- Ready.gov's robots.txt allows these paths (checked by the coordinator, not by this lane).

Not blocked, but no page (404, wrong guess or moved; not used):
- https://medlineplus.gov/altitudesickness.html
- https://medlineplus.gov/snakebites.html
- https://www.cdc.gov/chemical-emergencies/response/get-clean.html
- https://www.cdc.gov/niosh/eye-safety/about/index.html
- https://www.cdc.gov/niosh/outdoor-workers/about/insects-scorpions.html (the right URL is `insects-and-scorpions.html`)

https://www.cdc.gov/extreme-heat/signs-symptoms/index.html is a meta-refresh stub to CDC's heat-health pages (not
used).

## Exact rights and audience wording for 5 sources

All quotes are verbatim from the snapshots, after whitespace normalization. `test_register.py` checks each one.

### 1. `cdc-niosh-venomous-snakes`

https://www.cdc.gov/niosh/outdoor-workers/about/venomous-snakes.html

**Rights** (`cdc-agency-materials`, https://www.cdc.gov/other/agencymaterials.html):
> Most of the information on the CDC and ATSDR websites is not subject to copyright, is in the public domain, and may
> be freely used or reproduced without obtaining copyright permission.

> 1) Attribution to the agency that developed the material must be provided in your use of the materials. Such
> attribution should clearly state the materials were developed by CDC ATSDR and/or HHS (e.g., “Source: CDC”;
> “Materials developed by CDC”);

> 3) You may not change the substantive content of the materials; and 4) You must state that the material is
> otherwise available on the agency website for no charge.

Condition 2 requires a non-endorsement disclaimer; it is recorded in `rights.attribution`.

**Third party:** the snake photographs are credited "courtesy of Sean P. Bush", "courtesy of Sean P. Bush and Frederick
S. Boyce" and "courtesy of Mike Cardwell and Elda Sánchez".

**Audience:** CDC's own page label, in the title bar: "For Everyone Sept. 23, 2026" (kind `label`).

**Printed date:** "Reviewed: September 23, 2026".

### 2. `medlineplus-cpr`

https://medlineplus.gov/cpr.html (summary only)

**Rights** (`medlineplus-using-content`, https://medlineplus.gov/about/using/usingcontent/):
> Works produced by the federal government are not copyrighted under U.S. law. You may reproduce, redistribute, and
> link freely to non-copyrighted content, including on social media.

The same page lists, as public domain: "Summaries on health topic pages". It names as copyrighted: "Any content from
the A.D.A.M. Medical Encyclopedia, including but not limited to articles and videos". The attribution it asks for:
> Please acknowledge MedlinePlus as the source of the information by including the phrase "Courtesy of MedlinePlus
> from the National Library of Medicine" or "Source: MedlinePlus, National Library of Medicine."

**Audience** (`medlineplus-about`, kind `site`):
> MedlinePlus is an online health information resource for patients and their families and friends.

**Printed date:** "Last updated July 28, 2026".

### 3. `nws-lightning-outdoors`

https://www.weather.gov/safety/lightning-outdoors

**Rights** (`nws-disclaimer`, https://www.weather.gov/disclaimer):
> The information on National Weather Service (NWS) Web pages are in the public domain, unless specifically noted
> otherwise, and may be used without charge for any lawful purpose so long as you do not: 1) claim it is your own
> (e.g., by claiming copyright for NWS information -- see below), 2) use it in a manner that implies an endorsement or
> affiliation with NOAA/NWS, or 3) modify its content and then present it as official government material.

**Audience** (`nws-lightning-hazards`, kind `site`):
> They provide easy-to-understand infographics, educational materials, and social media content to help the public
> better prepare for and understand the impacts of lightning.

**Printed date:** none (NWS pages print none).

### 4. `nps-safe-river-crossings`

https://www.nps.gov/articles/safe-river-crossings.htm

**Rights** (`nps-disclaimer`, https://www.nps.gov/aboutus/disclaimer.htm):
> material created by the National Park Service and presented on this website, unless otherwise indicated, is
> generally considered in the public domain. It may be distributed or copied as permitted by applicable law.

**Audience** (page, kind `page`):
> Knowing how to cross rivers safely is an essential skill to master for wilderness travel in many national parks like
> Lake Clark National Park and Preserve.

**Printed date:** "Last updated: April 30, 2024".

### 5. `epa-emergency-disinfection`

https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water

**Rights** (`epa-disclaimers`, https://www.epa.gov/web-policies-and-procedures/epa-disclaimers):
> Copyright Status The U.S. Government retains a nonexclusive, royalty-free license to publish or reproduce these
> documents, or allow others to do so, for U.S. Government purposes. These documents may be freely distributed and
> used for non-commercial, scientific and educational purposes. Commercial use of the documents available from the EPA
> websites may be protected under the U.S. and Foreign Copyright Laws. Individual documents on the EPA website may have
> different copyright conditions, and that will be noted in those documents.

**Audience** (page, kind `page`):
> The instructions below show you how to boil and disinfect water to kill most disease-causing microorganisms that may
> be present in the water.

**Printed date:** "Last updated on February 24, 2026".

**Not carded** (coordinator decision): its "non-commercial, scientific and educational" terms conflict with GPL
redistribution, and CDC and Ready.gov cover the same water steps. The entry is kept for the record.

## Register notes

**Audience evidence kinds:**
- `label`: the publisher's own audience label on the page. That is CDC's "For Everyone" title-bar chip or the "For
  Everyone" group of its topic navigation, as opposed to "Health Care Providers" and "Public Health".
- `page`: the page's own wording to its reader.
- `site`: a publisher statement on an evidence page.

**Printed dates:**
- Some CDC pages print only an unlabeled date in the title bar. For each one, `lastReviewed.note` says which metadata
  field it equals:
  - it is the later of `cdc:last_reviewed` and `cdc:last_updated`;
  - `kind` is set to match that field.
- `edition` is the printed date, or null when nothing is printed.
- `recheckBy` is `retrieved` + 12 months for every page: 2027-12-07 for all 50 (coordinator decision). On that day each
  publisher served the page as current.
  - The printed date stays in `lastReviewed`, and the phone shows both.
  - By printed date, 32 of 50 would already have been past due; the oldest is the NPS Rocky Mountain page (2012).

**No printed date (4 sources):**
- `ready-until-help-arrives`: only "Version 1.0"; the 2020-07 in its URL is an upload folder.
- `nws-heat-illness`
- `nws-lightning-outdoors`
- `usfs-if-you-get-lost`

**Charset fields, for html-tree-1:** `contentType` is the HTTP header verbatim, and `charset` is its parameter (null
when absent). CDC and MedlinePlus send `text/html` with no charset. NWS sends `text/html; charset=UTF-8`.

**Withheld from the card builder (4).** The builder fails closed on any flag it does not know. The test
keeps the flag vocabulary (`FLAGS`) and checks that these four stay withheld.

| Entry | Flag | Scope |
|---|---|---|
| `ready-burns` | `rights-unverified` | "Not carded: until the care text is shown to be FEMA's own…" |
| `epa-emergency-disinfection` | none | "Not carded: EPA's site terms … conflict with GPL redistribution…" |
| `nps-yose-rattlesnakes` | `conflicts-with-newer-source` | default; the currency step decides first |
| `usfs-sequoia-brave-the-elements` | `medical-sections-outdated` | only 'Lost or Injured' and the lightning advice; medical sections never carded |

The NOAA rip-current page no longer carries the earlier `policy-page-indirect` flag. Its basis is 17 U.S.C. 105, and
noaa.gov's missing copyright statement is recorded in `notes`. A flag there would have withheld a sound source.

**MedlinePlus scope:** the summary section only. The Topic Image, the encyclopedia box and all linked material are
listed as third party.

**Rights shape, for the card builder (source-cards-1):**
- `rights` holds exactly `{basis, attribution, thirdParty}`.
- Each `thirdParty` item is `{kind, path}`: `kind` is `image`, `video`, `text` or `link`, and `path` is a CSS-free
  description that includes the credit line as printed.
- The evidence page behind the rights is `rightsPolicy`, at entry level, next to `scope` (what may be carded).

**Third-party check:** every entry records `thirdPartyChecked`. It notes that the snapshot's images, embeds, credit and
caption lines, and quoted partner text were read on 2026-12-07.
- 20 entries have an empty `thirdParty` list.
- Conservative choice: CDC photographs with no credit line are listed too. CDC says images outside its Public Health
  Image Library may be licensed stock, and some file names say "GettyImages".
- Not listed:
  - photographs credited to NPS staff or to the U.S. Fish and Wildlife Service, which are federal;
  - the DHS advisory widget on Ready.gov's kit page, which is federal (noted on the entry).

## Conflicts between sources (for the currency step, not resolved here)

**Boil time at altitude:**
- CDC: 3 minutes above 6,500 feet.
- EPA: 3 minutes above 5,000 feet.
- Ready.gov and NPS Olympic: one minute, with no altitude rule.

**Bleach dose:**
- CDC and EPA give drops by bleach strength (table).
- Ready.gov gives 1/8 teaspoon per gallon.

**Snakebite:**
- NPS Yosemite (2023) advises a cold, wet cloth, and a bandage 2-4 inches above the bite when care is over 30 minutes
  away.
- CDC NIOSH (reviewed 2026-09-23) says "Do not apply a tourniquet" and "Do not apply ice or immerse the wound in
  water".

**Altitude ascent:** the NPS Rocky Mountain page (2012) and CDC Travelers' Health (2022) differ on daily ascent advice.

## html-tree-1 compatibility (code-reviewed only, not run)

`html_tree.py` has content selectors for cdc.gov, ready.gov, weather.gov, medlineplus.gov, epa.gov and fda.gov. It
matches the exact host after stripping `www.`.

**Hosts in this register that need a selector** (they fail closed today):

| Host | Entries | Note |
|---|---|---|
| nps.gov | 9 | They give the second publisher for heat and altitude (and for snakebite once the currency step clears Yosemite), and the only lay pages for river crossing, wildlife, latrine, campfires, bear food storage and the North Star. Covered hosts have no equivalent pages. |
| fs.usda.gov | 2 | |
| noaa.gov | 1 | JetStream rip currents |
| wwwnc.cdc.gov | 1 | Travelers' Health. Not matched because the host is not `cdc.gov`. The page does carry CDC's `syndicate` class, so the CDC rule may fit, untested. |

The two PDFs (`cdc-emergency-wound-care`, `ready-until-help-arrives`) need the PDF path.

## Decisions on the open questions (coordinator, 2026-12-07)

1. **`recheckBy`:** `retrieved` + 12 months for every page; `lastReviewed` stays as printed. Applied.
2. **Ready.gov after the 403:** accepted as a disclosed deviation. robots.txt allows the paths, curl sent its true
   user agent, and the refused URL was not retried. Applied (see Blocked and failed URLs).
3. **EPA:** not carded (scope), kept for the record. Applied.
4. **Independence:** the organization credited as the content's source. Confirmed and applied to the tables.
5. **NIOSH "For Everyone":** lay. Confirmed.
6. **Ready.gov burns:** not carded until the text is shown to be FEMA's own; flag `rights-unverified`. Applied.
7. **Edibility test:** no card. Smokey Bear's tinder page stays out (18 U.S.C. 711).

No open questions remain from this task.
