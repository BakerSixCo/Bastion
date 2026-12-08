## 1. Goal and shipped products

Yes, the goal is wrong. An "Ask" oracle cannot work without clinicians or authored text when wrong answers are forbidden.

No trusted offline emergency app works like an "Ask" bot:
- **Red Cross / IFRC First Aid** uses ~30 big hazard buttons and an A–Z list. Stressed users tap *Snake Bite*, not dictate sentences in wind or panic.
- **WHO/ICRC Basic Emergency Care** and **Deployed Medicine (US military TCCC)** group verbatim sheets by syndrome (bleeding, airway, breathing, environmental) plus an index.
- **Triage systems (Schmitt-Thompson, NHS Pathways)** use closed trees governed by physician boards—impossible without clinicians.
- **WikEM** and **Kiwix (WikiMed)** match titles and redirects first, then run passage search. Neither claims a page answers personal comorbidities.

Copy **Red Cross** (two-tap browse to full official guides) and **WikEM/Kiwix** (title/alias topic lookup separated from library search).

## 2. Concrete phone design

- **What the user sees:** Rename *Ask* to *Guides*. Show 5 pinned life-safety tiles (CPR, Choking, Bleeding, Anaphylaxis, Unresponsive), 8 categories, an A–Z list of all **75 full official pages**, and a push-to-talk filter (*"Find topic: snake bite"*) with an editable transcript. Open the **entire verbatim page** scrolled to the matched heading (with section tabs and voice read-aloud) so sibling "Do NOT" warnings stay visible.
- **How content is found:** Index the 75 pages with official synonyms only: **NLM MedlinePlus XML** `also-called` terms, **MeSH** entry terms, and **WikiMed ZIM** redirects. Rank up to 5 pages via SQLite FTS5 title/alias match plus EmbeddingGemma 300M fallback, gated by a deterministic **Concept Coverage Check** against an offline MeSH, RxNorm, and population lexicon (diseases, drugs, procedures, `infant`, `pregnant`, `dog`): a page passes only if every detected clinical concept appears on that page or its aliases.
- **Outside-content handling:** Uncovered topics (*"urinary tract infection"*) and combinations (*"asthma + CPR"*, *"warfarin + anaphylaxis"*) fail the gate, list zero guides, show **"Not covered in Emergency Guides"** (naming the unmatched term), and offer **"Search Offline Library (WikiMed, PDFs)"**.
- **Acceptance test:** ≤2 taps from Home to all 75 pages; ≥95% top-3 recall on 1–3 word topic searches; on one sealed lay-scenario holdout, **≤2% near-miss false matches**, **≥75% top-5 covered-page recall**, 100% full-page warnings preserved, <300 ms offline latency.

## 3. What to stop

- **Stop offering an "Ask" box.** It invites comorbidity queries where either showing or hiding CPR as "the answer" is unsafe.
- **Stop slicing 75 pages into 486 cards.** Heading cuts strip sibling contraindications and fragment ranking.
- **Stop tuning BM25 or embedding floors to block qualifiers.** Similarity measures topic relatedness, not clinical exception coverage; threshold sweeps will spin forever.
- **Stop all LLM pipelines** (phone answers, PC drafts, model reviewers, synthetic paraphrases).

## 4. Build plan (6 days)

1. **Whole-page browse UI (2 days):** Rejoin 486 cards into 75 verbatim pages with section tabs, 8 categories, and A–Z list. *Pass/Fail:* 100% verbatim publisher text; every page ≤2 taps away.
2. **Official aliases + concept gate (2 days):** Add MedlinePlus, MeSH, and WikiMed aliases, FTS5 and EmbeddingGemma page ranking, plus the concept gate. *Pass/Fail:* ≥78% lay recall, ≤2/142 near-miss false matches on tuning set.
3. **Sealed holdout (1.5 days):** 15 laypeople speak or type queries from 100 scenario prompts (50 covered, 50 uncovered or qualified) without seeing publisher words; commit file hash. *Pass/Fail:* ≥100 blind queries frozen.
4. **Release gate (0.5 days):** Run once offline on the sealed holdout. *Pass/Fail:* Meets Section 2 bars; if sentence recall misses, drop EmbeddingGemma and ship **Browse + FTS5 alias lookup** that day.
