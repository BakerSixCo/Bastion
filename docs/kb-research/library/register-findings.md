# What the register readers found in the files (Claude 12-04)

While filling the register (`register_read.py`, `register-report.md`), the 16 readers read the front pages of all
1,660 library documents. They found files that are not what the catalog says. Each item below was reported by a
reader from the document's own pages. Claude checked the "partial" items against the manifest; three that turned out
to be separate files of one source were dropped. Nothing here is fixed yet, and the next step is in the last column.

## A file that is a different publication

| Source | File | What it is | Next |
|---|---|---|---|
| F0397 | Medical Consequences of Radiological and Nuclear Weapons (2012), 30 files | the older *Medical Consequences of Nuclear Warfare* (Textbooks of Military Medicine); 24 files are one figure or table each | fetch the 2012 Borden volume |
| F0647 | Energy units and calculators explained | EIA *Monthly Energy Review*, Nov 2026 | fetch the EIA page (web capture) |
| F1030 | IS-244.b … - 03 | the IS-700.b student manual | fetch IS-244.b |
| F0370 | Effects of Nuclear Weapons, Chapter XI | the whole book | keep; fix the name |
| F0707 | How to Make Tools (R-35) | *Handbook for Building Homes of Earth* (Peace Corps R-34) | fetch R-35 |
| F0721 | Inks (1932) | Circular C426 (1940), which supersedes C413 | keep; fix the name and edition |
| F0384 | Sandbagging Techniques … (2004) | *Flood Fight Handbook*, 2022 Edition | keep; fix the name |
| F0139 | Dietary Supplement Fact Sheets | NIH's "My Dietary Supplement and Medicine Record" form | fetch the fact sheets |
| F0168 | Hospital Corpsman (Rate Training Manual) | NAVEDTRA 43699-2A qualification standard, not NAVEDTRA 14295B | fetch 14295B |
| F0197 | WHO Child Growth Standards – arm circumference | 2006 *Acta Paediatrica* supplement 450 | fetch the charts |
| F0531 | Wood-Frame House Construction (1989) | Agriculture Handbook 73, February 1955 | fetch the 1989 edition |
| F0589 | Earthquake Safety at Home (FEMA P-530) | FEMA P-787 publications catalog | fetch P-530 |
| F0304 | Boat Crew Handbook, Rescue and Survival | BOAT Manual Vol. I, COMDTINST 16114.32H | fetch BCH 16114.2 |
| F0522 | INFOODS uPulses 1.0 (I8542EN) | PhyFoodComp 1.0 phytate user guide | fetch uPulses |
| F0517 | Soil Quality Test Kit Guide (2001) - 01 | the 2019 NRCS soil health test bucket checklist | fetch the 2001 guide |
| F0787 | Light List … - 01 ATON Plates | colour plates of aids to navigation, not a Light List volume | check the other files |
| F0120 | WHO guidelines for malaria | the 4-page list of version updates | fetch the guideline |

Also from the subject adjudication: F1014 (NPS Museum Handbook) carries the same "Mandates and Standards" appendix as
both Part I App A and Part II App A (different bytes); the phone will show it twice in search. Next: keep one.

## Only the first of the works the catalog names

F0644 Transformers (2 of 3 manuals missing) · F0368 (only CPG 101) · F0375 (only the Fire Weather Cloud Chart) ·
F1029 (only the NQS QRB guide) · F0873, F0878, F0880 DOE Fundamentals Handbooks (volume 1 of 2) · F0279 DVEPs (one
region, Caribbean) · GF-wedc-latrine-guides (only Guide 28) · F0234 (no tick prevention pages) · F0191 CBR guidelines
(introductory booklet of seven) · F0380 (no Rescue FOG US&R-23-FG) · F0699 (no Blueprint Reading manual) ·
GF-usda-container-tree-nursery-manual (volume 7 of 7) · F0320 FSH 6709.11 (opening chapter only) ·
GF-uaf-ces-alaska-berry-factsheets (1 of 14) · F0566 (Earth Manual Part 1 only) · F0568, F0598, F0604 (first work
only) · F0432 (FM 3-11 without TM 3-11.32) · F0101 (PMS 560 without PMS 551) · F0442 (FGR 11 only) · F0546 (Concrete
Manual Part 1 only) · F0798 (space-weather poster only).

The common cause is that a catalog entry naming several works got one file. Next: give each of these entries one file
per work in `overrides.json` (`files`, `names`).

## Not for release, or a licence problem

- F0342 *Builder's Guide to Construction in Wildfire Zones* (FEMA P-737) and F0422 *Planning Considerations: Hazardous
  Materials Incidents* are both marked "PRE-DECISIONAL DRAFT – Not for Public Distribution or Release". Drop them, and
  look for the published versions.
- F0684 *Care and Handling of CDs and DVDs* (NIST/CLIR) says it may not be reproduced without permission, which fails
  the free-to-share rule. Drop it.
- F0015, F0016, F0025, F0032 (Borden Institute) say their copyrighted parts are all rights reserved; the government
  text is free. Check which parts are copyrighted (figures) before the pack is shared between phones. F0025 *Prolonged
  Care* states the authors' views, not doctrine.
- Non-commercial licences, which go on the build sheet's licensing watchlist: the OpenStax books (CC BY-NC-SA) and F1023
  *Camp Management Toolkit*.

## Text the phone cannot search (needs OCR)

There is no usable text layer in F0964 *Guiding Principles on Internal Displacement*, F0557 *Appropriate Community
Technology*, F0597 *Fences*, F0302 *Jungle Operations* (letters shifted), F0805 *Marine Safety*, F0842 *U.S.
Standard Atmosphere 1976*, F0674 *Frequency Allocation Chart*, F0513 *Homemaking Handbook*, and 17 scans that are mostly National
Agroforestry Center newsletters (1992-1998). The Docling conversion OCRs them; the register entries follow once it
has.

## Dates that differ from the file name

These are flagged `edition-printed-differs` where the register has an edition (67 entries). Notable ones:

- 47 CFR Parts 15, 95 and 97 are the 10-1-25 editions.
- The National Agroforestry Center collection is dated 1996-2023, not 1992.
- Coast Pilot 2 is the 2027 (56th) Edition.
- FM 4-0 cites two different dates for the edition it supersedes.

Content older than its printed date (audit 2): *Geology* (2013) says on page 1 that its content is TM 5-545 of 1971
with no changes since, and *Facility Sanitation Controls and Inspections* (1 March 2019) carries a 2025 administrative
language update. The register records the printed edition, which is right, but a currency label must not let such a
date win on recency. Next: the P3 labels use the content date where a document says its content is unchanged from an
earlier edition (Lane B, `lib-overlap-2`).
