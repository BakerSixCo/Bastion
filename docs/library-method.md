# Library method: current sources, a section tree, the real page

Owner direction (2026-12-02): "find the most current reputable sources of truth. If we [have] multiple references
with overlapping material the latest wins and the only thing that would be included from the old are topics not in
anything else more recent … thousands of clipped sections … indexed in a tree type structure … present the document
and only that version." Then: "Make this idea … cutting edge do it right you're the expert."

Why: 46 of the 55 cards carry a source-conflict note. About 33 are real disagreements, mostly a 2026 clinical
guideline against an older or general manual (HHS *Ship's Medicine Chest* 2003 is named on 31 cards, Army ATP 3-50.21
2018 on 32), and many end with "the owner must choose". Cards were written from a mixed library and the conflicts were
pushed to reviewers. The order is reversed here: choose current sources first, then search and cards use them.

Reviewed 2026-12-02 against the established method for each problem; the changes are listed at the end.

## Where this departs from the owner's wording, and why

- **"The latest wins" is not the established rule.** The established order is: is the document still in force
  (its issuer says so), is it written for this situation and this reader, is it the issuer's dedicated publication
  on the subject, and only then its date. A 2026 general manual does not outrank a 2024 guideline written on the
  subject; a 2026 guideline for clinicians with drugs does not simply replace first aid written for lay people.
- **"Only topics not in anything more recent" is unsafe for medicine.** When a newer edition leaves something out,
  that is often because the advice was withdrawn (cutting a snakebite, inducing vomiting). Old-only material is
  kept and labelled, and it reaches a card only after review.
- **Clipped sections do not replace the files.** The sections are an index into the original documents, which stay
  whole on the phone (BASTION rule: preserve the original, cite real records).

## Standard methods this follows

| Problem | Standard method | Where it comes from |
|---|---|---|
| Old and new versions side by side | Document control: current versions available where used; obsolete documents kept out of use and **identified** if retained | ISO 9001 (2008 §4.2.3 g; 2015 §7.5.3) |
| Is a document still current | Status is declared by the issuer (active, superseded, rescinded), not inferred from the date | Issuer indexes: Army Publishing Directorate, the JTS guideline list, eCFR |
| Which source wins | Appraise scope first (who it is for, what setting), then the issuer's authority on the subject, then date; guidelines are compared question by question, not document by document | AGREE II (scope and purpose); GRADE (indirectness); ADAPTE (comparing guidelines) |
| When guidance is stale | Reassess about every 3 years; half of guidelines were outdated within about 6 years; a guideline not reviewed in 5 years counts as due for review | Shekelle et al., *JAMA* 2001;286:1461; AHRQ National Guideline Clearinghouse inclusion rule |
| Turning PDFs into sections | Use the structure the publisher put in the file first (outline, page labels, text layer); a layout model for reading order, tables and boxes where that is missing | PDF outline and page labels (ISO 32000); Docling (LF AI & Data; MIT licence; arXiv 2408.09869) |
| Cutting passages | Cut on structure, not on length: a table, a list with its lead-in, a warning with its step are never split | Structure-aware chunking, standard in retrieval systems |
| Small pieces vs. readable context | Hierarchical ("small-to-big") retrieval: search small passages, show the section they belong to | Parent-document retrieval, standard in retrieval systems |
| Passages that lose their context | Each passage is indexed with its document, edition and heading path, written by code. (Anthropic's "Contextual Retrieval", 2024, uses a model to write the context; the code-written header is the older, plainer form and its gain is measured here, not assumed.) | Chunk headers, standard in retrieval systems |
| Showing the source | Show the original page, not re-typed text; tables and doses exactly as published; cite the page number printed on the page | Provenance; BASTION rule "preserve original … cite real records" |
| Measuring a parser or a label | A hand-marked sample fixed in advance, scored, with a pass mark set before the run | BASTION practice (MapLibre spike, planted-error test) |

## Design

1. **Source register** (in `tools/kit/sources.json`, schema extended, checked by `test_kit.py`). Per document, read
   from the document itself:
   - `pubNumber` (TB MED 508), `editionPrinted` (the date as printed, with its page), `supersedes` (quoted, with its
     page), `audience` (lay, trained, clinician, official), and `subjects`.
   - Each subject has an **authority class**: **1** the issuer's dedicated publication on that subject (JTS Snakebite
     guideline for envenomation, TB MED 508 for cold injury, ATP 4-02.11 for first aid, EPA and CDC for emergency
     drinking water, 47 CFR for radio law); **2** an official publication that covers the subject in passing or for
     another setting (ATP 3-50.21 for first aid, FEMA P-2064 for first aid); **3** teaching or community material.
   - **Currency is separate from authority.** A subject entry is marked `outdated` only with evidence (the issuer's
     own notice, the register's `historic` flag, or a named contradiction with a current class 1 source). Age alone
     gives "review due" (clinical content older than 5 years), computed from the date, not stored.
   - Rules, in order. Same publication, newer edition: the old edition is not shipped. Different publications:
     audience and setting first, then class, then date. A source that is review-due does not win on class alone.
     Two current class 1 sources that disagree, or sources written for different audiences, are shown side by side
     and never decided silently.
   - Still to do (P1b): each document's status in its issuer's index, checked on the PC when the kit is built and
     recorded with the date checked. The phone never checks.
2. **Section tree** (PC, like map packs).
   - Structure comes from the file where the publisher supplied it: the PDF outline (78 of the kit's 159 own-tier
     PDFs have one) and the numbering in the text (Chapter, Section, paragraph numbers such as 4-21). A layout
     parser supplies reading order, tables kept as tables, and a box for every paragraph, and the headings for the
     81 PDFs with no outline.
   - Words come from the PDF's text layer. Text that had to be read by OCR (the scanned historic bulletins) is
     marked as OCR and is never quoted on a card without a check against the page image. A page whose text layer
     is unreadable is detected and marked (ATP 3-50.21's cover date extracts as "6(37(0%(5 2018").
   - Each section records the file's SHA-256, the page of the file, and the page number printed on the page.
   - Passages are cut on structure (about 700 characters where prose allows; a table, list or warning box stays
     whole) and indexed with a header: title, edition, heading path.
3. **Overlap map** (PC). Sections that answer the same question in different sources are grouped (shared key terms
   plus embedding similarity, already computed on the NPU). The map separates a fact from a judgement:
   - `see-also` (machine): another source covers this; the result links to it with its date and audience. True by
     construction, needs no review.
   - `current` / `older-guidance` (rule plus review): set from the register rules above. On medical sections the
     `older-guidance` banner is shown only after review; until then the section shows the neutral see-also link.
   - `only-source`: nothing else in the library covers it. If the source is old it is labelled "older source;
     nothing newer in the library". Being absent from newer documents is not a sign the advice still holds.
   - `historic`: shown labelled, never quoted on a card.

   **The machine only labels; it never removes.** Removal is limited to superseded editions of the same
   publication, on the issuer's own statement. The 33 known card conflicts are the test set: the map must group
   every one of them.
4. **Library pack** (PC → phone). The kit's documents arrive pre-cut, with the original files. The phone indexes them
   as it does today. Documents the user imports on the phone keep the current path.
5. **Phone.**
   - A result shows source, edition date, audience, status and heading path.
   - Opening it draws the original PDF page (Android's `PdfRenderer`, no new dependency) with the passage's box
     highlighted, only if the file's SHA-256 matches the pack; otherwise the page opens without a highlight.
   - Search ranks by relevance. Within one overlap group the current section is listed first and the older ones
     are folded under it with their banner; they are never listed above it.
6. **Cards** quote only `current` sections, or `only-source` after review. A card for lay use that rests on a
   clinician guideline says so. Conflict notes are recomputed and should mostly disappear; what remains is a real
   disagreement between current sources or between audiences.

Later, measured before it ships: hybrid search (passage embeddings alongside today's BM25) and the on-device
reranker lane B measured (`context-rerank-1`).

## The parser: Docling, adopted on evidence

Docling is the right first candidate, for stated reasons: it runs locally with no cloud call, its code is MIT, it
keeps a page and box for every element, and its table model keeps rows and columns. The alternatives fail on a
BASTION rule or are weaker here: Marker (GPL code, model weights under a licence with use limits), MinerU (AGPL), PyMuPDF4LLM (AGPL; headings guessed from font size, no table model), GROBID (built for
scientific papers), Unstructured (weaker tables), cloud document services (the kit build would send documents out).
Licences are re-read at install time, since they change.

It is not adopted on reputation. Known limits to measure on our documents: heading *levels* from a layout model
are unreliable for PDFs (headings are found, their depth often is not), which is why the outline and the numbering
build the tree; table structure can be wrong on merged cells; its models are separate downloads with their own
licences, to be recorded like any kit asset.

Order of work: the baseline that needs nothing new (outline and page labels with the pinned `pypdf` that `kit.py`
already uses for trimming; words and boxes with `pdftotext -bbox-layout`) and Docling are scored on the same sample
below, and each part of the tree comes from whichever wins. Docling was installed on the owner's OK before this
review (2026-12-02: docling 2.150.1, pinned in `tools/library/requirements-docling.txt`, models offline), and
`tools/library/convert.py` is converting the whole kit. Its output is used only where it beats the baseline.

## Measurement (fail-closed)

- `RetrievalEvalTest` stays 13/13 and `ZimRetrievalEvalTest` 14/14. The header's effect on them is reported.
- **Parse sample**, fixed before any parser runs: 60 pages across the document families (Army, JTS, WHO, FEMA,
  scanned historic), hand-marked for heading path, table cells and warning boxes. Pass: every dose and table cell
  on the sample exact; heading path right on at least 95% of passages; no table or warning split.
- **Currency eval** (JVM + device). About 30 questions where sources disagree, from the cards' conflict notes (CPR
  ratio, snakebite band, rewarming, boil time, altitude…), split into a tuning set and a frozen holdout. A pass
  needs both:
  - the top result is the current section for the asker's setting;
  - no older-guidance passage appears above it, and none appears without its banner.
- **Label check.** The overlap map groups all 33 known conflicts; every `older-guidance` label on a medical section
  is in the review report before it is shown.
- `python -I tools/kit/currency_review.py` lists the cards that rest on an outdated, older or lower-class source.

## Phases

| | Work | Needs |
|---|---|---|
| P1 | Source register: fields, schema, tests, filled for the 190 own-tier documents | done 2026-12-02 |
| P1 (new library) | 1,609 of 1,660 library documents registered from their own pages; every quote checked by code (`register_read.py`, `register-report.md`); subject list widened to 107 areas. Audit 1 of 40: printed fields right, 10 of 40 subject sets wrong, so subjects were double-coded: a second independent pass agreed on 852 documents, the other 808 were adjudicated blind from the pages, and an audience pass filled 26 medical documents. Not registered: 26 files with no subject (figures, indexes, dividers), 23 scans awaiting OCR, 2 with no stated audience. After adjudication, subjects were wrong on 2 of 40 (Claude audit 2) and 0 of 60 (blind GPT audit, Lane D, after review); misses (series numbers, preface supersessions) were fixed and a supersession sweep of 53 documents added 3 (`register-audit/audit-decisions.md`) | audited 2026-12-04 |
| P1b | Issuer status of each document, checked on the PC; reference-tier documents classified | PC network access to the issuers' indexes |
| P2 | Parse sample; baseline tree (outline, numbering, `pdftotext` boxes) and Docling scored against it | Docling installed (owner OK 2026-12-02); full conversion running (243 PDFs, 22,438 pages, about 10 h) |
| P3 | Overlap map and labels; review report for medical labels | P2 |
| P4 | Library pack, phone section search, page view, banners; currency eval | P3 |
| P5 | Cards re-based on current sections; conflict notes recomputed; review through the card pipeline | P4 |
| — | Newer editions where ours are old | owner OK per document (kit content) |

## Findings so far (2026-12-02)

- **No superseded edition of the same publication is in the kit.** Every conflict is between *different*
  publications, so "latest wins" has to be judged per subject.
- 39 own-tier documents state what they supersede or replace; the statements are recorded with their pages (TB MED
  508 2026 supersedes the 2005 edition; JTS Snakebite 2026 supersedes 2020). ATP 3-50.21 says it comes from "the
  revision of FM 3-05.70, Survival" (not FM 21-76); its own supersession line and cover date cannot be read from
  the text layer.
- 146 of 190 own-tier documents print an edition date that could be recorded; 44 do not (14 are chapters of one
  Forest Service manual; most others are one-page sheets and web copies).
- 6 documents print a date that differs from the register's `edition` and are flagged `edition-printed-differs`
  (ATP 4-02.85 Change 1 of 2019 under "2016"; FM 7-22 Change 2 of 2025 under "2020"; USCG Navigation Rules prints
  September 2020 under "2022"; Chart No. 1 prints 2019 under "2025"; CPSC 513 prints 2008 under "2015"; the Defra
  goat code prints 1989 under "2023").
- Several class 1 clinical guidelines are themselves old: JTS Burn, Frostbite, Wound Management, Crush,
  TBI and Ocular (2016-2017), TB MED 577 (2010), TB MED 593 (2006), FDA potassium iodide (2001, 2002). They are
  review-due, and a newer edition should be looked for before cards rest on them.
- The PC has `pdftotext` (words and boxes) and the pinned `pypdf` (outline, page labels). 81 of 159 own-tier PDFs
  have no outline, so a layout parser is still likely to be needed; that is what P2 measures.
- Docling on the 2026 JTS snakebite guideline (136 pages): 3.5 minutes on the CPU, 19 tables with page and box. As
  expected, every heading came out at level 1, and some Army PDFs leak hidden bookmark codes into headings
  ("239BOVERVIEW OF HEAD INJURIES"): the tree takes levels from the outline and numbering, and strips those codes.

## Changes made in the 2026-12-02 review

| Change | Why |
|---|---|
| Authority class is 1 to 3; "historic" is no longer class 4 | Age and authority are different facts. ORNL 1979 was authoritative; its age is what disqualifies it. Document control keeps status apart from document type. |
| Added audience and setting, ahead of class and date | A clinician guideline and a lay first-aid manual answer different questions (AGREE II scope, GRADE indirectness). The frostbite, epinephrine and tourniquet conflicts are of this kind. |
| "Evidence hierarchy" replaced by guideline appraisal | Evidence hierarchies rank study designs, not documents. |
| Added issuer status (P1b) | A document is current because its issuer says so. A 2010 bulletin still in force is current; date alone cannot show that. |
| Added the 5-year review-due rule; a review-due source does not win on class alone | Otherwise a 2017 class 1 guideline silently beats a 2026 manual. |
| Overlap map split into see-also (fact) and older-guidance (judgement, reviewed for medicine) | Similar text is not disagreement. A wrong "older guidance" banner on medical text misleads; a see-also link cannot be wrong. |
| "Only source" no longer implies the advice holds | Publishers drop advice because it was wrong. |
| Tree built from the PDF outline and numbering first; layout model second | The publisher's own structure is exact where present; layout models find headings but not reliably their depth. |
| Text layer first; OCR text marked; unreadable text layers detected | Doses must be the publisher's characters. ATP 3-50.21 shows a text layer can be garbage. |
| Passages cut on structure | A dose table or a warning split across passages is a known way to retrieve half an instruction. |
| Docling: kept, but after a baseline and only if it wins on a fixed sample | Project rule: replace only on measured evidence. The earlier note that the PC had no outline reader was wrong (`pypdf` is already pinned for `kit.py`). |
| Page view tied to the file's SHA-256; printed page number recorded | Boxes drawn on a different file would highlight the wrong text; people cite the printed page. |
| Ranking: current first within an overlap group | The old wording ("relevance first, then status") contradicted the currency eval. |
| Parse sample and label check added; currency eval split into tuning and holdout | A parser and a labeller are measured like everything else here. |
| "Contextual Retrieval" citation corrected | That method uses a model; what is used here is the plain code-written header. |
