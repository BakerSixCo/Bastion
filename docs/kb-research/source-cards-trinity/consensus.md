# Source cards: trinity consensus (2026-12-06)

Owner asked: "What do we need to prepare, what does trinity say the best method to do this is." There was one round on
`brief.txt`. Claude's answer was sealed and committed (410ac19c) before Gemini 4 Neon (high, via agy) and GPT (via
Codex, high) answered in parallel. Verdicts: **all three ADOPT WITH CHANGES.**

## 3/3 (adopted)

- **Copy whole publisher sections; never write card text.** Copying (extractive) is safer than rewriting
  (abstractive), and whole units keep their warnings (DITA/S1000D, DISCERN-style provenance).
- **Lay sources first.** Trained-responder, military and clinician material is not in the default lay medical
  results. Gemini and GPT say to exclude it; Claude said rank it lower and label it. Exclusion is adopted, as the
  stricter reading, for **medical** topics. For non-medical survival skills (fire, shelter, navigation), Claude and
  Gemini allow trained or military sources with a label, and they are listed after lay sources. Gemini's exclusion
  named military *medical* texts. Without this, those topics would have no public-domain source.
- **Verify the parse against the PDF itself.** Equality with Docling's output only shows the text was copied
  correctly, not that the parse was right (Gemini and GPT called this gate circular; Claude asked for comparison with
  the text layer). Check reading order, tables and section boundaries independently. Where that is not possible, open
  the original page.
- **Question sets independent of the cards, sealed, with hard negatives:** a different age group, negation, an
  out-of-scope topic, and the same topic in a different situation.
- **Start small:** a pilot of lay publications (Gemini: 20 to 50), not the 1,700-document library.
- **Record rights per item,** including third-party material inside government documents.
- **The main risk is a faithful excerpt for the wrong situation** (age, equipment, setting). Do not build summaries,
  triage or personalized advice.
- **Radio: never truncate.** Expect almost nothing to fit.

## 2/3 (adopted; Claude was the minority on each)

- **No automatic single-card answers** (Gemini and GPT; both made it their top change). The phone shows a short list of
  candidate cards (title, source, audience, date), the user picks one, and "No matching source found" is shown when
  nothing fits. Claude had allowed an automatic match under a measured bound. A list the user picks from never claims
  to be the answer, which fits "never show a wrong answer" better.
- **Model-labelled relevance cannot certify anything** (Gemini and GPT). Three model families can share the same
  errors, so a 95% bound on their labels measures how often they agree, not whether they are right. Instead:
  - take positive examples from the publishers' own FAQs and from heading-to-section pairs;
  - build negatives that are "not covered" by construction;
  - use models only to widen a menu, never to certify it.

  Arithmetic checked by code: zero errors in 299 independent, correctly labelled matches bounds the rate at 1%
  (one-sided 95%; 0.99^299 = 0.0495).
- **No 300-word cap** (Gemini and GPT). Complete lay procedures rarely fit. Long sections show in full with the page view.
- **Carry inherited context** (Gemini and GPT; Claude had only the parent's lead-in): the warnings, contraindications,
  age limits and prerequisites from parent and chapter levels.
- **No agreement badges** (Gemini and GPT). Known conflicts stay shown side by side with each source's scope (Claude and
  GPT; Gemini would drop those too). The library method already does this.
- **Record a recheck date in the register** and show "current as of" the last check (Gemini and GPT). Updates arrive as
  signed kit or phone-share packs, with the existing age banner and no expiry.

## 1/3 (not adopted)

- **Gemini:** drop radio cards, or send a citation ID between BASTION phones. Radio answers are for people without
  BASTION, so an ID does not help them.
- **GPT:** prefer publisher-native structured content (HTML or XML) over PDFs where it exists. This is noted for
  source selection: it is the better input when available, and it is not a rule.

## What to prepare, in order

1. **Pilot sources:** 20 to 50 current lay publications (CDC, FEMA, WHO and similar), with rights recorded per item.
2. **Register:** for each, the file hash, edition, publisher-stated audience, rights and attribution, last check and
   recheck date.
3. **Parse check:** compare each section with the PDF text layer and reading order, checking tables cell by cell.
   Reject a document that fails, or show it only as the original page.
4. **Builder and gates:** verbatim, whole with inherited context, stands alone, current, audience, and the parse check.
   Planted defects include parse corruption; every planted defect must be caught.
5. **Question sets:** positives from publisher FAQs and headings; negatives that are out of scope, a wrong age, or
   negated. Seal a holdout.
6. **Evaluation:** how often the right card is in the list (menu recall), and how often a not-covered question gets
   any card at all (false matches).
7. **Phone:**
   - the candidate list with source, audience, date and "current as of";
   - the original-page view (`page-view-1`);
   - "No matching source found";
   - a stale-edition banner;
   - all tested in airplane mode.
