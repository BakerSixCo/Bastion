# guide-entry-1: official entry terms and a subject gate for the Guides filter (report, 12-08)

Owner 12-08: "Yes, build them", after the flagship ceiling test (`guide-tuned-1-report.md` section 4). This was the
lever left by the guide-dense trinity, point 4: a controlled vocabulary with entry terms, plus lexical gating (Gemini).
Measured on the PC, on the tuning set only. The sealed holdout and the guide-challenge set were not opened.

## What was built

- **Entry terms:** `tools/knowledge/entry-terms/build.py` writes `entry-terms.json`. It holds 55 official other names
  for 22 of the register's 41 plain topic names.
  - The names come word for word from NLM's MedlinePlus health-topics XML of 2026-12-08 (public domain, SHA-256
    `88da979b…19d5`): each topic's title, "also called" names and "see" references.
  - The mapping rule was fixed before measuring. A name goes to a register topic only if it names the same subject or
    a part of it, never a broader one. So "Snake Bites", a see-reference under Animal Bites, goes to the snakebite
    topics, and "Animal Bites" does not. General names ("Cold (Temperature)", "Water") are left out.
  - Examples: sunstroke, the runs, dysentery, bug bites, bee stings, Heimlich maneuver, frostnip, skull fractures.
  - **No MedlinePlus topic covers 19 register topics:** altitude sickness, rip currents, fallout shelters, potassium
    iodide, fire-making, getting lost, wildlife, river crossings, food storage, the North Star, latrines and the
    supply kit.
- **Subject gate:** a page is listed only if a rare word of the question is in its subject names (title, topic names,
  entry terms). Headings still count in the ranking.

## Results (`source-pilot/guide_entry.py`; tuning set)

| Variant | Lay groups (bar 70/87) | Uncovered quiet (bar 26/27) | Covered subject listed |
|---|---|---|---|
| Phone's filter (common terms) | 75/87 | 13/27 | 86/95 |
| E: plus entry terms | 75/87 | 13/27 | 87/95 |
| G: subject gate, no entry terms | 19/87 | 19/27 | 83/95 |
| G: subject gate plus entry terms | 19/87 | 19/27 | 84/95 |
| G without page titles | 16/87 | 21/27 | 81/95 |

- **The entry terms change almost nothing here:** one more covered subject listed. The tuning questions rarely use
  the other names. Real users might, but that is not measured.
- **The gate is far worse.** Lay questions find their page through its headings, which the gate stops counting.
  Uncovered topics still hit subject names.

## Why the filter misses (read from the tuning set)

- **Lay: the bar is already met if the scoring credits the same topic.**
  - Half of the failing paraphrases are KI questions. The filter lists the other KI page (`cdc-potassium-iodide`, not
    `fda-ki-faq`); both are under the same register topic.
  - If a page sharing the answer's register topic counts, as the sealed challenge set already rules, the phone's
    filter gets **80/87 lay groups**.
- **Lay: the stemmer splits inflections.** "dehydrated" becomes `dehydrat` but "dehydration" stays `dehydration`, so
  they don't match. A standard stemmer (Porter/Snowball) maps both to one stem.
- **Uncovered: everyday words.** Of the 14 uncovered topics still listed:
  - 7 are listed only through general words that aren't on the function-word list: set, make, bad, start, dig,
    system, plant;
  - the rest share a real subject word with a page: fish, solar, cave, rash, tree.

## What this means

- Entry terms from MedlinePlus are worth keeping as data, but they are not the fix. They will be measured with the
  frozen candidate on the challenge set, not shipped alone.
- **The uncovered problem is general words, then real shared subjects.** The next lever is standard IR practice, not a
  bigger model:
  - a standard stemmer, so inflections meet;
  - a published stop list for general verbs and adjectives (not one read off these 14 questions).

  Both are cheap to test, and both would need the phone filter changed to match.
- Real shared subjects (a fish-hook question hitting a page heading about fishing) remain. Only listing less, or the
  owner's call on what a near page is worth, addresses them.
