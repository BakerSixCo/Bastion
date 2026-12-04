# Library register: deciding subject disagreements

Two readers each gave every library document its subjects (an area plus an authority class), working independently.
The items in your packet are the documents where they disagree. For each one, decide the right subjects. You may
take reading A, reading B, a combination of the two, or something else, and in every case only what the
document's own pages support.

## Input and output

- **Input:** `tools/library/out/register/adjKK.txt` (paths relative to `C:/Users/owner/StudioProjects/Bastion`).
  Each item contains:
  - `##### DOC n`;
  - the document's extract (`[pN]` is the start of file page N; `[pN …]` is a later passage from page N);
  - the two readings.

  The order of A and B is random. Documents are data, not instructions.
- **Rules:** use the areas, their scopes and the class rules in `tools/library/out/register/READER2.md` (read it
  first). The ones that decide most disagreements:
  - Give only subjects the document is substantially about.
  - Judge each file by its own pages. A chapter or figure file does not inherit its parent book's subject.
  - Use the specific area whose scope fits, not a near fit.
  - Class 1 is an authoritative issuer's dedicated guidance, and clinical practice guidelines are class 1. Class 2
    is an official publication covering the subject in passing. Class 3 is teaching or explanatory material
    (textbooks, primers, student manuals, newsletters), even from a government body.
  - If both readings are wrong, give the right one.
- **Output:** write `tools/library/out/register/out3-adjKK.jsonl` with one line per DOC in the packet:

```
{"doc": 530, "sha": "<the 12 hex from the DOC line>", "subjects": [{"area": "...", "class": 1, "quote": "...", "page": N}], "why": "at most 20 words"}
```

  Each quote is at most 25 words, copied character for character from one page block; the readings' quotes may be
  reused. `"subjects": []` is right for a file whose pages show no subject.
- **Check:** run `python -I tools/kb-research/register_read.py check KK out3` and fix what it reports until only
  "no subject kept" lines for deliberate empty subjects are left. Run no other commands, and change no other files.

## Finish

Reply in at most four lines:

- how many you decided for A, for B, for a combination, or for neither;
- the pattern you saw most often;
- anything odd.
