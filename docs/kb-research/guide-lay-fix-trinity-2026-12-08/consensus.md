# Guides lay-fix trinity, 2026-12-08: consensus

Owner 12-08: "Ask trinity how to fix it using flagship". The problem: the Guides search finds the right page for 80 of
166 lay situations (bar 133). The brief is `brief.txt`.

Claude's answer (Fable 5.2) was sealed first, in commit 0c7da641. Gemini (gemini-4-carbon-high, agy) and GPT
(gpt-6.2-astra, ultra reasoning, Codex) then answered blind and in parallel.

The panel's arithmetic was checked by code (scipy 1.18.1). Every figure holds except two of Gemini's:
- **Claude:**
  - 400 units: pass mark 334 at 80%, 82% power at a true 85%.
  - A true 83% needs about 1,054 units.
  - 300 uncovered units with at most 8 failures: bound 4.8%; 9 failures gives 5.2%.
  - A true 3% failure rate needs about 630 units.
- **Gemini:**
  - 133/166 has a lower bound of 74.3%; 142/166 is needed for 80%.
  - n = 200: pass at 170, 82.9% power at a true 87%.
  - n = 234 with at most 6 failures: bound 5.00%, 80.9% power at a true 2%.
  - 3 of 150 planted errors missed: bound 5.1%.
  - 0 of 100: bound 2.95%.
- **GPT:**
  - 500/600 at a 97.5% bound: 80.1%.
  - 53/1,400 at a 97.5% bound: 4.92%.
  - The chances of clearing those gates are 88% and 90%.
  - 0 of 59 planted errors: bound 4.95%.
  - 53 net passes were needed: 62% of the 86 misses.
- **Gemini's two slips:**
  - "3-of-3 unit 95% LCB >= 70% (~76% observed at n = 280)": the passing count is 209/280 = 74.6%.
  - It names altitude sickness as an *uncovered* topic for its "sink" anchors. Guides cover it (two altitude topics).
    The brief did not list it. Used as a sink, it would push a covered page down.

**Verdict (3/3): the gap is missing situation words on the page side, not model size.** Fix it at build time by adding
checked, hidden situation aliases to each page (doc2query with filtering). Measure the result on a new sealed set
whose writers did not build the fix. Do not put a bigger model on the phone.

## 3/3: agreed

1. **The 8B result settles model size.** A larger on-phone embedder or a cross-encoder over the same names reads the
   same empty names (Claude, Gemini reject (e); GPT: "skip a larger encoder for now").
2. **First fix: build-time lay aliases.** Flagship models write, for each page, situations a person would type or say,
   from the page text. They are kept hidden, used only for matching, never shown. Methods named: doc2query (Nogueira
   et al. 2019) and Doc2Query-- (Gospodinov et al. 2023), which filters bad expansions.
3. **Aliases do not break "no AI writes answers"**: nothing AI-written is shown, and the user still picks from
   official page names. Claude calls them index entry terms, like MeSH entry terms or a librarian's "see" references.
4. **Filter every alias with another family, blind (round-trip, Promptagator's consistency filter).** A family that
   did not write the alias sees it with the 57 pages, picks the pages it fits or "none", and the alias stays only if
   its page is picked. Each alias cites the page text that supports it (Claude, GPT; Gemini: forbidden zones and
   distinguishing signs). Measure that filter with planted wrong aliases before trusting it.
5. **Do not keep one 0.73 floor over many aliases.** The best of many alias scores inflates wrong pages' chances.
   - Claude: score a page by the mean of its top 3 aliases, or need 2 aliases in the nearest 10.
   - Gemini: recalibrate.
   - GPT: calibrate the admission threshold on fresh situations.
6. **Second option: the publisher's own section openings, word for word** (signs and symptoms sentences), still
   showing only page names. This changes decision 20. Gemini says names-only departs from retrieval practice. The
   risk is pages listed for things they mention in passing. Test it separately from aliases (GPT), or only if aliases
   fall short (Claude), or paired with them (Gemini).
7. **Fine-tuning the phone model comes last, if ever.** Training pairs are hard to audit, it can overfit 57 pages, and
   it can be overconfident on uncovered emergencies. GPT ranks it above section openings only if decision 20 must
   stay.
8. **No home-made triage menu.** A decision tree we write is our own medical text; use one only if an official body
   publishes a validated pathway.
9. **The next sealed test:**
   - Firewall the model families by role: the family that writes the test did not build or audit the fix.
   - Include human-written situations:
     - Claude: 50 from the owner and friends.
     - Gemini: public-domain human reports (CPSC NEISS injury narratives, NPS incident abstracts).
     - GPT: volunteer writers.
   - Build a separate situation-style development set first; seal the test; freeze everything; open once.
10. **80% in all three shapes is hard.** A unit passes only if keyword, question and spoken shapes all pass, so 80% per
    unit needs about 93% per shape if they were independent. Claude and Gemini show this; GPT notes 53 net extra
    passes were needed.

## 2/3

- **Aliases need the owner's decision** because they change what search matches (Claude: "record it as an owner
  decision"; GPT: "needs the owner to amend Decision 20"). Gemini does not address it. Decision 20 says page names only,
  so this holds.
- **Add uncovered "decoys" or "sinks"** (hidden examples of things the guides do not cover) so search can say "none"
  (Claude: a reject class; Gemini: sink vectors with a margin). GPT instead trains or calibrates abstention.
- **Score every misleading page shown, not only empty lists** (Gemini, GPT). Of the hybrid's 182 "honest" uncovered
  units, 77 still showed pages next to the "Words not in any guide" note. GPT adds that the note overclaims: a word
  missing from page names may still be in the page text.
- **Lay test size about 400, pass 334** at a true 85% (Claude, Gemini; Gemini budgets 280 with a design effect for 41
  topics). GPT: 600, pass 500, at 97.5% each for joint confidence.
- **Measure on a real phone before shipping** (Claude, Gemini): 320 ms is an emulator figure.

## Split

- **The lay target.**
  - Claude: keep 80%, proven as a lower bound (334 of 400). Add 90% in the first 3 for the time-critical topics.
  - Gemini: 80% as a lower bound is unrealistic. Use per-shape bars (lower bound 80% each) and 70% for all three
    shapes.
  - GPT: keep 80% as the target. An interim release needs a paired gain, the uncovered bound, and no more misleading
    pages.
- **Uncovered test size.** Claude 300 (at most 8 failures); Gemini 234 (at most 6); GPT 1,400 (at most 53).
- **Owner time.** Gemini has the owner write 150 planted bad aliases and inspect 100 survivors (about 30 minutes);
  GPT has the owner check a random sample and high-stakes disagreements; Claude asks only for 50 situations from the
  owner and friends. The owner's standing rule is that they do not approve content one by one (11-29); public-domain
  human reports (Gemini's NEISS/NPS idea) give human text without that.
