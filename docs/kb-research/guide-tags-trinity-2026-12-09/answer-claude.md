# Claude (Fable 5.2), sealed before Gemini and GPT saw the brief

**Verdict: The owner is substantially right. Today's aliases are his 12-03 tags idea with one correction (tags rank, never filter). Claude never called it a bad idea, but lost it on 12-07 by dropping its own "stored wordings" advice.**

**1. Same idea?** About 80% the same.
- *Tags from content:* same. Aliases are catch words and phrases written from each page's text at build time. This is document expansion (doc2query), the standard cure for the vocabulary mismatch problem. They are free situation phrases, not a fixed taxonomy, and each is checked by a second model family.
- *AI understands the question:* partly. An embedding model compares meaning with the aliases; no model writes keywords or picks a category.
- *On-device index:* same.
- *Show stored real information, never AI text:* same.
- *Smart search agent over the table of contents:* same in function (ranking over a fixed list), but it is a ranker, not an agent.
- *Category and sub-category hierarchy:* not in today's recommendation, except as browsing by topic.

**2. Claude's 12-03 pushback: partly right.** The reply said "Mostly yes", not "bad idea". The owner's memory of the words is off, but his sense of the effect is fair.
- *Change 1 (tags must not filter):* right. Hard hierarchical classification propagates errors: a wrong top category makes the right page unreachable. Best practice is retrieve-then-rerank with hybrid keyword and dense search, and facets as soft signals. But Claude's own alternative, "many stored question wordings", is the owner's tags under another name, and Claude never said so. It read as a correction when it was an agreement.
- *Change 2 (embedding model, not chat model):* right. It matches the 49-61% wrong measurements and the later owner rule.
- *Change 3 (own documents shown verbatim):* right. This is extractive retrieval.
- *What was lost:* on 12-07 Claude proposed names-only search and dropped the stored wordings, against its own 12-03 advice. That was Claude's error, not the owner's.
- *Why it stayed hidden:* the tuning set was paraphrases of publisher questions, which share words with page names, so it scored 86%. A test must use the users' language, not the documents'.
- Decision 20's aim (no near misses from matching page text) was sound; names-only overshot it.

**3. Best version now.**
- *a. Filters versus ranking:* tags rank and never filter. With 57 pages there is nothing to narrow; a filter only adds a way to miss.
  - Keep a short fixed tag list (hazard, body part, setting) plus free situation aliases per page, all built and checked on the PC.
  - Match with stemmed words and embeddings, and score each page by its best alias.
  - Use the hierarchy (topic, category, sub-category) for browsing and for grouping results.
  - Aliases add match surface, so re-measure uncovered questions: they are at 182/188 honest, already short of the 5% bar.
- *b. Keyword extraction on the phone:* the embedding model already does this job. The 8B embedder scored the same as the 740M one, so the gap is on the page side, not in query understanding.
  - A generative tagger limited to a fixed list would not break rule 2, since nothing it writes is shown.
  - But it is a classifier making a hard decision, costs 2-4 GB, and brings back the failure in change 1.
  - It is not a reasonable change to rule 1 now. Reopen it only if aliases miss the 80% bar on the new sealed test and a constrained tagger then beats them on the PC with no more near misses, under the same pre-registered rule.

**4. Process failure.** Three things went wrong:
- The owner's idea was restated in Claude's vocabulary with no recorded mapping back to his words.
- The pivot from cards to Guides had no carry-over check, so a design element vanished without a decision.
- The tuning set could not see the loss.

One rule: no owner idea is narrowed or dropped without a build-sheet line in the owner's own words, marking each part adopted, changed or dropped with the evidence. Every redesign re-reads that list and names what it drops. A part dropped without a measurement is listed as untested, not rejected.
