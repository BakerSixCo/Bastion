**1. Method assessment and changes**
Verbatim extraction of intact official sections is the safest defensible method without human reviewers—far safer than LLM-authored cards. It matches extractive retrieval, technical-publishing topic modularity (DITA/S1000D units keeping WARNING/CAUTION/NOTE in scope), and health-information provenance standards (DISCERN, PIF TICK).

It fails in five places:
- **Circular verbatim gate:** Hashing Docling's output checks parity with the parser, not the PDF; layout parsers corrupt dosage tables, drop footnotes, and detach page-spanning warnings.
- **Hidden context:** Flagging explicit cross-references ("see 4-21") misses parent contraindications, age limits, and chapter warnings.
- **300-word cap:** Complete lay emergency procedures rarely fit, biasing cards toward trivial definitions.
- **Military sources:** US Army guides assume trained adults and medevac; exclude them from lay medical cards.
- **Auto-matching is unverified triage:** Presenting one auto-selected card violates "never show a wrong answer."

**Changes:** Drop the 300-word cap; inherit ancestor warnings; exclude military medical texts from lay cards; replace single auto-matches with a candidate menu (title, source, audience); cut automated agreement/disagreement labels.

**2. Ordered preparation before card #1**
1. **Sources & licensing:** Curate 20–50 lay public-health and wilderness publications (CDC, WHO, FEMA), not 1,700. Verify redistribution rights (public domain or CC; "free-to-share" is ambiguous).
2. **Register:** Record PDF SHA-256, edition date, publisher-stated audience, authority class, and offline expiry date.
3. **Parse quality:** Audit Docling on tables, units, page splits, and inherited warnings. Reject poorly parsed PDFs; render highlighted PDF pages whenever tables or figures appear.
4. **Gates:** Enforce standalone completeness, inherited warnings, currency, and audience, tested with defects planted in PDFs, not post-parse text.
5. **Question sets:** Build queries from official FAQs and headings (CDC, MedlinePlus, FEMA) plus adversarial pediatric, negated, and out-of-scope queries; seal holdouts strictly.
6. **Evaluation:** Measure false-match rate on unanswerable and scope-mismatched queries, plus menu recall.
7. **Phone features:** Show source, edition, audience badge, inherited warnings, one-tap highlighted PDF view, "Not covered" fallback, and stale-edition banners.

**3. Three-model relevance holdout**
No. Model families share correlated errors (training overlap, lexical bias, blindness to pediatric or contraindication scope). Claiming "≤1% wrong at 95% confidence" on model labels is statistically invalid—the CI measures inter-model agreement, not truth.

**Without human reviewers:** Anchor positives in publisher-authored FAQs and official heading-to-section pairs; build deterministic negative suites where "Not covered" is true by construction (removed topics, wrong age, unsupported red flags); remove single-card auto-matching so retrieval only ranks candidates. Use model ensembles only to widen menus, never to certify safety.

**4. Biggest risks & what not to build**
**Risks:** Silent loss of parent contraindications; Docling corrupting dosage units or tables; lay users applying adult guidance to children or emergencies; offline guideline staleness.

**Do not build:** Automated agreement/disagreement synthesis; unconstrained LLM-generated "asks" inflating false matches; single-card medical auto-answers; a 1,700-document launch corpus.

**5. Radio rule**
Right to forbid truncation, wrong in practice: almost no complete section with provenance and warnings fits in 200 bytes (~30 words). Drop radio cards (send only a short citation ID between BASTION devices) or limit them to atomic non-medical reference codes.

ADOPT WITH CHANGES (replace automatic single-card medical matching with a user-selected candidate menu).
