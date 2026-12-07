### 1. Verdict per axis
- **Accuracy — Change.** Fail-closed gates and verbatim cards are sound, but the two-parser HTML check, per-section medical keyword filter, FAQ-based positives, and templated negatives leave real safety and validity holes.
- **Efficiency — Change.** Wasteful. You are running full-library work (200k-page Docling, 911-doc LLM coding) and a doomed 95% PDF heading-tree chase before proving the card-matching loop works on 50 HTML pages.
- **Tokens burned — Change.** Wasteful. Running 7 parallel Opus agents on routine code and burning CLI/Opus tokens on metadata-classifiable documents drains scarce quota.
- **Speed — Change.** Decoupling HTML from PDFs cuts the measured pilot from ~2 weeks to ~5 days; dropping heuristic PDF tree-chasing saves weeks on the full library.

---

### 2. Critical path
**What actually gates the measured pilot:** (1) HTML extractor fixes + HTML card-builder path, (2) a leak-free eval harness, (3) matcher (+ optional local asks) tuned on the 30% split, (4) one holdout measurement, (5) minimal phone debug view.

**Make the pilot HTML-only; push PDFs to Phase 2.** The 50 public pages already cover 28 medical (18 full, 10 partial) and 16 non-medical (13 full, 3 partial) pilot topics—plenty to validate card quality, matching, abstention, and UX. Waiting on Army/FEMA PDFs adds weeks without testing anything new about the core design.

**Stop chasing 95% exact Docling heading detection.** Moving from 51/156 (33%) to 149/156 (95%) across messy PDFs is a classic heuristic tarpit—and even at 95%, a 5% structural error rate across 200k pages leaks thousands of truncated cards. Better Phase-2 path: require embedded **PDF outlines/bookmarks (or parsed printed TOC) cross-checked deterministically against page text**; emit coarser verified section/chapter cards; and for outline-less PDFs, fall back to verified page-range cards opened in your existing original-PDF-page viewer.

---

### 3. Tokens
- **Replace paid models with plain code or local NPU:**
  - *Audience coding (911 docs):* Deterministic rules over publisher/series metadata (`FM`, `TC`, `ATP`, `MedlinePlus`, `Ready.gov`, `CDC`) plus front-matter regexes ("Target audience", "Distribution") will classify ~70–85% in minutes for zero tokens. Use LLMs only on leftovers, *after* the pilot.
  - *Asks generation:* Local NPU 8B only (free), checked by code so asks introduce no unsupported claims. First verify on the tuning set that asks beat plain title+body BM25.
- **Seven parallel Opus agents: not justified.** Cap at 2–3 streams to avoid review bottlenecks. Reserve Opus for fail-closed gates, eval design, and merge review; use smaller models for site HTML selectors, Android debug UI, fixtures, and baseline matchers.
- **Blind GPT review (22% left): targeted only.** Never spend it on every branch. Restrict it strictly to three trust boundaries: (1) card-builder gates and HTML/PDF drop checks, (2) eval/holdout integrity, and (3) matcher abstention thresholds.

---

### 4. Accuracy gaps & measurement
**Where bad or incomplete cards can still reach users (+ cheapest fixes):**
1. *Static HTML blind spot:* `libxml2` vs `html.parser` only proves both parsers read identical raw bytes—it misses JS-loaded alerts, CSS-collapsed warnings, and dosage/triage charts replaced by a "skipped media" note. **Fix:** fail-closed (withhold card) if skipped media sits in a treatment/dosage/action section or its alt/caption hits safety terms; verify raw vs rendered text once per site template.
2. *Per-section medical keyword list:* Misses medical-adjacent survival chapters (water disinfection, hypothermia, foraging, sanitation, improvised wound care) in military manuals. **Fix:** keep a strict block on trained-reader sources for any health, ingestion, chemical, environmental-injury, or clinical-adjacent section via a broader harm taxonomy—fail-closed on doubt.
3. *Implicit cross-references & sibling context:* Regex misses "as above", "these symptoms", or warnings on a sibling web page. **Fix:** fail-closed on unresolved leading anaphora in opening sentences and inherit sibling intro/warning boxes.

**Measurement flaws:**
- *FAQ/heading positives are too easy:* Matching a publisher's exact FAQ heading to its own section inflates recall via lexical overlap and ignores lay phrasing. **Fix:** strip the eval question's exact heading from the indexed card during scoring, and add blind lay-paraphrase positives generated without seeing card text or asks.
- *Holdout size & templated negatives:* 299 zero-error trials gives 95% confidence for ≤1% **only** for i.i.d. real queries—and **1 single error fails the claim**. Fixed templates cluster easily and miss hard near-misses (pediatric vs adult, contraindications, uncovered sub-symptoms). **Fix:** expand holdout to ≥500 diverse negatives including adversarial near-misses, stratify bounds by template class, and cryptographically isolate holdout headings from the asks writer.

---

### 5. Audience coding (911 docs) & 200k-page conversion
**Pause both now; resume after the pilot.** Running 145h of Docling (pinning RAM to 3 GB free) and ~1,800 slow CLI calls (60+ hours, high Gemini false-positive disagreement rate forcing Opus adjudication) before validating card schema, gate pass rates, and matcher precision risks massive rework if anything changes. Keep only the tiny pilot-adjacent Docling queue if it does not starve RAM.

---

### 6. Top 5 changes ranked by impact
1. **Make the pilot HTML-only; defer PDFs to Phase 2.**
   *Accuracy:* neutral/higher (cleaner public sources). *Tokens:* -35% Opus. *Time:* pilot in ~5 days instead of 2 weeks.
2. **Pause 200k-page Docling and 911-doc LLM audience coding; use metadata/front-matter rules post-pilot.**
   *Accuracy:* higher (deterministic rules beat noisy Gemini). *Tokens:* -80% Gemini/CLI + avoided Opus adjudication. *Time:* saves 145h GPU, 60+h CLI, frees RAM immediately.
3. **Harden eval before sealing holdout: mask matched FAQ headings, add adversarial near-miss negatives, grow holdout to ≥500.**
   *Accuracy:* high (prevents inflated recall and fragile 1% safety claim). *Tokens:* minimal. *Time:* +1–2 days.
4. **Abandon 95% Docling heading trees in Phase 2; adopt verified PDF outlines/TOC + page-range fallback.**
   *Accuracy:* higher (deterministic fail-closed boundaries). *Tokens:* -40% Phase-2 Opus. *Time:* -2 to 4 weeks to full library.
5. **Cut to 2–3 agents (smaller models for plumbing) and restrict GPT's 22% exclusively to gates, eval, and abstention reviews.**
   *Accuracy:* higher (deeper safety audits, less merge fatigue). *Tokens:* -50% Claude Opus; preserves GPT budget. *Time:* faster merges.
