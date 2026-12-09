# Guide tags: writing spec (owner's design, build-sheet decision 21)

BASTION is an offline phone app for emergencies outdoors. Its Guides screen shows 57 official pages (CDC, NIOSH, NPS,
NWS, MedlinePlus, FEMA, FDA, US Army) word for word. Search today matches only page names, so a person who types
"my buddy got bit by a rattler" or "grandma swallowed meat and her lips are blue" finds nothing. The owner's design:
"Each article could have a dozen or so tags based on key words that would be used." The phone compares the user's
words with each page's tags (by meaning, with a small embedding model) and lists the pages with the most matches
first. Tags are never shown to anyone. A wrong tag sends a frightened person to the wrong page, so every tag must be
true to the page.

## For each page you are given, write

- **tags**: 12 to 20 items, each 1 to 3 words, lowercase. The words a worried person with no training would type or
  say when they need this page. Mix these kinds:
  - everyday names for the problem, including common slang ("rattler", "passed out", "heatstroke");
  - signs a bystander would notice ("lips blue", "can't talk", "slurring words", "not sweating");
  - what happened or the cause ("swallowed food", "fell in river", "generator indoors");
  - who or where, when the page is specifically about them ("baby", "at work", "in a tent");
  - things involved ("bleach", "creek water", "fallout").
- **situations**: 6 to 10 short descriptions (5 to 15 words) in that person's own words, as they would type or say
  them: "my buddy got bit by a rattler on the hike".
- Every item carries **support**: a snippet of 4 to 15 words copied exactly, character for character, from this
  page's text, showing that the page covers it. If you cannot find such a snippet, do not write the item.

## Rules

1. Only what this page covers: its subject, the signs and situations it describes, the people it addresses. Not a
   word that appears once in a list of unrelated examples.
2. Tags describe the problem or situation, never the fix: no advice, no actions, no doses, no numbers.
3. No generic words that would fit most pages: help, emergency, first aid, safety, what to do, injury, hurt, sick,
   ill, signs, symptoms, treatment, care, outdoors, camping, hiking, prevention, danger.
4. Prefer words NOT already in the page's title and topic names (those are searchable already). A few overlaps are
   fine.
5. Where pages are close (heat exhaustion vs heat stroke, the two hypothermia pages, frostbite, the snake and bite
   pages, the radiation pages), include the signs and situations this page itself uses to tell them apart.
6. Do not invent facts. Plain everyday English, correctly spelled. No brand names.

## Output

Write one JSON file (path given in your task), an object keyed by page id:

```json
{"<page id>": {"tags": [{"t": "rattler", "s": "<exact snippet>"}],
               "situations": [{"t": "my buddy got bit by a rattler", "s": "<exact snippet>"}]}}
```

The snippets are checked by code against the page text, and an item whose snippet is not found exactly is dropped.
Copy snippets from the page files exactly, including punctuation; do not include the "##" heading markers.
