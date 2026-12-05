# Register audits: results and what was done (Claude 12-04)

| Audit | Reviewer | Sample | Items with a wrong value | Subjects wrong | Other fields |
|---|---|---|---|---|---|
| 1 (`audit-1-result.md`) | Claude, before double coding | 40, seed 20261205 | — | 10 of 40 | printed fields 0 wrong |
| 2 (`audit-2-result.md`) | Claude, after adjudication | 40 fresh, seed 20261206 | 6 of 40 | 2 of 40 | 4 values missed, none given wrong |
| GPT 1 (`audit-gpt-1.md`, Lane D) | GPT, blind | 60 fresh, seed 20261207 | 7 of 60 claimed, 3 accepted | 1 claimed, 0 accepted | class 5 claimed, 2 accepted; edition 1, accepted; audience 1, not |

Every fix is a patch (`tools/library/out/register/out5-*.jsonl`, applied by `register_read.py merge` and quote-checked
like every other value), so a rebuild keeps it.

## Audit 2: all six accepted

- Items 13 and 17: series numbers "Windows Number 4" and "Windows Number 11" added.
- Item 34: the edition is "Version 2.0 – 2022" from the title page; the auditor's body-text quote ("the 2022 update")
  was replaced with it.
- Item 3: List of Lights Pub. 113 "cancels the previous edition of Pub. 113" added.
- Item 31: rangeland manual gains `agriculture` (half of its title).
- Item 18: transitional settlement guide gains `building-repair` for reconstruction. Shelter has no area of its own:
  only one or two library documents are about it, so `camp-management` stays rather than a new area for one file.
- Because a preface supersession was missed, every registered document with supersede, cancel, rescind, replaces or
  obsolete in its pages and no supersedes value was swept (`SUPERSEDES.md`, 53 documents): 3 statements found (FGR 11
  supersedes FGR 10; the healthcare environmental infection control guideline supersedes sections of CDC 1985; a lead
  pamphlet supplement replaces three pages). Claude checked two of the negatives against the pages (a database
  version, not the document).

## GPT audit 1: three accepted, four not

- Accepted: item 5 (Green Book consent chapter: `law-civics` class 1, `infection` down to class 2, kept because
  vaccination is its setting); item 41 (Big Game: edition "Revised August 2022"; a review date is not an edition);
  item 49 (NPS "Legal Issues" chapter: `law-civics` class 1).
- Not accepted:
  - Items 11 and 57, Emergency War Surgery class 1 → 3. EWS is the Borden Institute's surgical handbook, not one of
    its "Textbooks of Military Medicine", and it issues management guidance, which the class rules put in class 1
    (official handbooks that issue guidance). Two Claude reviewers judged the same. In practice the newer JTS CPGs
    (also class 1) still win where they overlap, on date.
  - Item 46, a figure file's audience. Files of one source share its audience when their own pages state none; the
    evidence names the sibling file it came from. This is the register's series rule, not an error.
  - Item 54, CDC milestone checklists `education` class 1 → 3. The checklists are CDC's monitoring tool and issue
    guidance (class 1), not teaching material.

## What the audits say about the register

- Subjects: 10 of 40 wrong before double coding; 2 of 40 (Claude) and 0 of 60 (GPT, accepted) after.
- Authority class is the softest field: reviewers disagree on borderline publishers (Borden handbooks, chapters of
  larger books). The currency step uses class only after audience and setting, and a tie between class-1 sources
  stays neutral, so a borderline class cannot by itself make the phone call one source older guidance.
- Misses outweigh wrong values: values printed outside the title page (series numbers, preface supersessions) are
  the ones readers miss.
- A printed date can postdate the content (`register-findings.md`, "Dates"); the currency step uses the content date
  there (Lane B `lib-overlap-2`).
