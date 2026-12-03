# Library method: current sources, a section tree, the real page

Owner direction (2026-12-02): "find the most current reputable sources of truth. If we [have] multiple references
with overlapping material the latest wins and the only thing that would be included from the old are topics not in
anything else more recent … thousands of clipped sections … indexed in a tree type structure … present the document
and only that version." Then: "Make this idea … cutting edge do it right you're the expert."

Why: 46 of the 55 cards carry a source-conflict note. About 33 are real disagreements, mostly a 2026 clinical
guideline against an older or general manual (HHS *Ship's Medicine Chest* 2003 is named on 31 cards, Army ATP 3-50.21
2018 on 32), and many end with "the owner must choose". Cards were written from a mixed library and the conflicts were
pushed to reviewers. The order is reversed here: choose current sources first, then search and cards use them.

## Standard methods this follows

| Problem | Standard method | Where it comes from |
|---|---|---|
| Old and new versions side by side | Document control: current versions available where used; obsolete documents kept out of use and **identified** if retained | ISO 9001 (2008 §4.2.3 g; 2015 §7.5.3) |
| Which source wins | Authority for the subject first, then recency; equal current authorities shown side by side | Evidence hierarchies in clinical guideline practice |
| When guidance is stale | Reassess about every 3 years; half of guidelines were outdated within about 6 years | Shekelle et al., *JAMA* 2001;286:1461 (AHRQ guidelines) |
| Turning PDFs into sections | Layout-aware conversion: reading order, heading tree, table structure, and page + box for every element | Docling (IBM Research, LF AI & Data; MIT licence; arXiv 2408.09869) |
| Small pieces vs. readable context | Hierarchical ("small-to-big") retrieval: search small passages, show the section they belong to | Parent-document retrieval, standard in retrieval systems |
| Passages that lose their context | Contextual chunk headers: each passage is indexed with its document, edition and heading path | Anthropic, "Contextual Retrieval" (2024); here written by code, never by a model |
| Showing the source | Show the original page, not re-typed text; tables and doses exactly as published | Provenance; BASTION rule "preserve original … cite real records" |

## Design

1. **Source register** (in `tools/kit/sources.json`, schema extended, checked by `test_kit.py`). Per document:
   publication number (e.g. TB MED 508), full edition date, what it supersedes (quoted from the document itself),
   subject areas, and authority class for each subject.
   - Authority classes, per subject: **1** current specialist guideline for that subject (JTS clinical practice
     guidelines, ATP 4-02.11 first aid 2026, TB MED 507/508 heat and cold, EPA/CDC for drinking water, FCC rules for
     radio law); **2** official manual or public guidance on that subject (ATP 3-50.21 for survival, FEMA); **3**
     reference (WikiMed, MedlinePlus); **4** historic (HHS 2003 for medicine, SOF 2001, ORNL 1979).
   - Same publication, newer edition: the old edition is not shipped. Different publications: class first, then
     edition date. A real tie between current class-1 sources is shown side by side, never decided silently.
2. **Section tree** (PC, like map packs). Docling converts each PDF to a tree: document › chapter › section, with page
   ranges, tables kept as tables, and a box for every paragraph. The PDF's own outline, where it has one, cross-checks
   the tree. Each section is cut into passages (about 700 characters, as today) indexed with a header: title, edition,
   heading path.
3. **Overlap map** (PC). Each section is compared with sections on the same subject in other sources (shared key terms
   plus embedding similarity, already computed on the NPU). Each section gets a status:
   - `current`: the most authoritative, newest source for that subject;
   - `older-guidance`: a more authoritative or newer source covers the same subject. Shown, with a banner naming and
     linking the current section;
   - `only-source`: older, but nothing newer covers it. Shown, labelled "older source; nothing newer in the library";
   - `historic`: shown labelled, never quoted on a card.

   **The machine only labels; it never removes.** A wrong match would otherwise delete the only advice on a subject.
   Removal is limited to superseded editions of the same publication, which are certain. Every `older-guidance` label
   on a medical section is listed in a report for review.
4. **Library pack** (PC → phone). The kit's documents arrive pre-cut, with the original files. The phone indexes them
   as it does today. Documents the user imports on the phone keep the current path.
5. **Phone.**
   - A result shows source, edition date, status and heading path.
   - Opening it draws the original PDF page (Android's `PdfRenderer`, no new dependency) with the passage highlighted.
   - Older guidance carries its banner.
   - Search ranks relevance first, then status and authority.
6. **Cards** quote only `current` sections, or `only-source` after expert review. Their conflict notes are recomputed
   and should mostly disappear; what remains is a real tie between current authorities.

Later, measured before it ships: hybrid search (passage embeddings alongside today's BM25) and the on-device
reranker lane B measured (`context-rerank-1`).

## Measurement (fail-closed)

- `RetrievalEvalTest` stays 13/13 and `ZimRetrievalEvalTest` 14/14.
- New **currency eval** (JVM + device). About 30 questions where sources disagree, taken from the cards' conflict notes
  (CPR ratio, snakebite band, rewarming, boil time, altitude…). A pass needs both:
  - the top result is the current authoritative section;
  - no older-guidance passage appears above it, and none appears without its banner.
- A sample of section boundaries and tables is compared against the rendered page before the pack ships.

## Phases

| | Work | Needs |
|---|---|---|
| P1 | Source register: fill the new fields; supersession read from the documents' front pages | nothing |
| P2 | Section tree with Docling on the PC; outline cross-check; table and boundary sample audit | **owner OK to install Docling and its models** |
| P3 | Overlap map and labels; review report for medical labels | P2 |
| P4 | Library pack, phone section search, page view, banners; currency eval | P3 |
| P5 | Cards re-based on current sections; conflict notes recomputed; expert review | P4 + who approves cards |
| — | Newer editions where ours are old | owner OK per document (kit content) |

## Findings so far (2026-12-02)

- **No superseded edition of the same publication is in the kit**: earlier curation removed them (FM 21-76 → ATP
  3-50.21). Every conflict is between *different* publications, so "latest wins" has to be judged per subject:
  authority, then date.
- 35 PDFs state on their front pages what they supersede (for example TB MED 508 2026 supersedes the 2005 edition;
  JTS Snakebite CPG 2026 supersedes 2020). P1 records these automatically.
- The PC has only `pdftotext`: no outline reader, no layout or table parser. P2 needs Docling.
