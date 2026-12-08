# Make-it-work trinity, 2026-12-07: consensus

Owner 12-07: "Ask again and ask how this will work, we only spun our tires for a week … Ask the highest tier models
from each how we fix it so it works." Brief: `brief.txt`. The top model of each family answered:
- **Claude Fable 5.2.** Sealed first, 10250528.
- **Gemini 4 Carbon, high.** Google's Ultra-only top tier, through agy.
- **GPT-6.2-Astra, effort "ultra".** OpenAI's "most capable" model in Codex.

Gemini and GPT answered blind and in parallel.

**Verdict (3/3): the goal was wrong.** No trusted offline first-aid product answers free-text questions. They give the
reader a table of contents of official guides, tap to open, with search that only finds topic names. Build that.
Stop tuning an answer finder.

## 3/3: agreed

1. **Copy shipped products: browse first.**
   - Red Cross First Aid apps: hazard tiles plus an A–Z list.
   - St John and WHO/ICRC manuals: chapters by problem.
   - WikEM and Kiwix: title lookup, kept apart from full-text search.
   - Triage trees (Schmitt-Thompson, MPDS, NHS Pathways) are clinician-governed, so they are out.
2. **Ask is replaced by a guide screen.**
   - Claude: an Emergency grid. Gemini: "Guides". GPT: "First aid guides", plus a separate "Search library".
   - Official guidance opens only on the user's tap, word for word, with publisher and date.
   - Every guide is at most two taps from Home.
3. **The text box and push-to-talk only find topic names.**
   - They never rank card bodies, and they never certify that a guide covers a person's situation.
   - The transcript is shown.
4. **When nothing matches, the screen says so plainly.**
   - "Show all topics" stays visible.
   - Library search is a separate, deliberate action, labelled by source.
5. **Stop:**
   - tuning BM25 or embedding floors;
   - model-written paraphrases and model reviewers;
   - card factories and the planted-error gate for this content (BASTION no longer writes medical text);
   - more panels about bars.
6. **The 142 near misses stay as regression tests,** not as bars to tune against.
7. **Days of work, not weeks:** Claude about 5½ days, Gemini 6, GPT 3.

## 2/3: majority

- **Open the whole official page at the heading, not a lone section** (Gemini, GPT; Claude: the topic's sections
  under the publisher's headings). The following warnings ("Do NOT …") stay visible. Gemini: stop slicing 75 pages
  into 486 cards.
- **No model in finding** (Claude, GPT). Gemini would keep EmbeddingGemma as a gated fallback, and drop it if the
  holdout fails.
- **A question with something the guides do not cover lists no guide** (Gemini, GPT). Examples are asthma with CPR,
  warfarin, or a urinary tract infection. Gemini names the unmatched term; GPT says "Individual questions are not
  covered". Claude would show the base topic (CPR) with a fixed notice that guides do not account for conditions or
  medicines.
- **Topic names get aliases** (Claude, Gemini; GPT: the publishers' own headings only, matched literally).
  - Gemini: official vocabularies only: MedlinePlus "also called", MeSH entry terms, WikiMed redirects.
  - Claude: a hand-kept index per topic.
- **People test it** (Claude, Gemini; GPT says usability stays unverified without it).
  - Claude: 5 lay people, 10 scenarios each, 9 of 10 at the right page within 30 seconds.
  - Gemini: 15 lay people write the sealed queries from 100 scenarios.
  - This touches the owner's no-volunteers rule.

## 1/3: noted

- **GPT: freeze one edition with documented redistribution rights, and warn about MedlinePlus's A.D.A.M.
  encyclopedia.** Checked by code: all 11 MedlinePlus pages in the register are NLM health-topic summaries (public
  domain), not encyclopedia articles. The register already records rights per page.
- **GPT: open the slowest supported phone's release APK offline, with every page open within 1 second.** Test a
  misheard voice query. Nothing opens or reads aloud automatically. Adopted.
- **GPT: start with at most 12 topics.** Gemini: all 75 pages, A–Z plus 8 categories and 5 pinned life-safety tiles.
  Claude: 30–40 topics.
- **Gemini: a concept check against offline MeSH, RxNorm and population word lists** (a page passes only if every
  clinical concept in the query is on it). Adopted as the way to name the unmatched term, if aliases are used.

## Recommended build, majority choices (about 4–6 days, no model)

1. **Edition (½ day).** Every page has documented rights, date and stable headings.
   Pass: register check by code.
2. **Reader (2 days).** Rejoin the cards into whole pages. Add categories, A–Z, pinned life-safety tiles, and open at
   the heading.
   Pass: the text is byte-identical to the source; every page is at most 2 taps from Home; release APK in airplane
   mode.
3. **Topic filter (1–2 days).** Match page titles, headings and official aliases (MeSH, MedlinePlus "also called").
   Name any unmatched clinical term and list no guide.
   Pass: the 142 near misses open nothing automatically and list no guide for uncovered terms. Lay recall is measured
   on tuning.
4. **Phone check (½ day).** On the slowest phone: every page opens within 1 s, and a misheard voice query is tested.
5. **Owner decision.** A people test (Claude, Gemini) or none (GPT: ship and record "usability unverified").
