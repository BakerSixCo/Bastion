# Guides tags trinity, 2026-12-09: consensus

Owner 12-09: "Ask trinity". The question: is the owner's 12-03 tags design the same as the trinity's 12-08 alias fix,
and was Claude's 12-03 pushback wrong? The brief is `brief.txt`.

Claude's answer (Fable 5.2) was sealed first, in commit 31c236e6. Gemini (gemini-4-carbon-high, agy) and GPT
(gpt-6.2-astra, ultra reasoning, Codex) then answered blind and in parallel.

**After the brief was sent**, the owner added (12-09): "Each article could have a dozen or so tags based on key words
that would be used. AI extracts context from a user into keywords that then match the tags with the best results first
meaning if something match 5/5 and something else is 4/5 then 5/5 would be displayed first but others would be
displayed all the way down to a threshold." That is ranking, not filtering. No reviewer saw it; it settles their
point 3 below.

**Verdict (3/3): the owner was right about the core.** Pages need content-derived words in the language people use,
kept in an index on the phone. The fix the trinity recommended on 12-08 is that idea. The real error was on 12-07:
names-only search (decision 20, proposed by Claude, approved by the owner) dropped the per-page wordings without anyone
deciding to.

## 3/3: agreed

1. **Same idea.** These parts of the 12-03 design are all in today's fix:
   - the index lives on the phone, outside the model;
   - the stored, real information is shown, never AI text;
   - pages get words taken from their own content;
   - a smart search sits over the table of contents.
   The method's name is document expansion (doc2query, Nogueira et al. 2019).
2. **Claude's "many stored question wordings" (12-03) was the owner's tags under another name.**
   - Claude: "it read as a correction when it was an agreement".
   - Gemini: Claude "preserved the owner's catchword concept".
   - GPT: it "anticipat[ed] today's aliases".
3. **Tags should rank, never filter.** This is standard practice: in a hard category tree, one wrong guess at the top
   hides the right page. Claude and GPT add that the owner never asked for filtering. His 12-09 message confirms it:
   best match first, then fewer matches, down to a threshold. Gemini assumed filtering.
4. **The 12-07 step was the failure, and the test hid it.**
   - Names-only search dropped the wordings without anyone deciding to.
   - The tuning set held paraphrases of publisher questions, which share words with page names, so it scored 86%.
   - People describing situations then scored 48%.
5. **On the phone, the meaning model does the "AI extracts the context" job. Keep rule 1 (no chat model).**
   - The 740M and 8B embedders scored the same, so the gap is in the index, not in understanding the question.
   - A generative tagger can still pick the wrong tag, and it costs 2-4 GB.
   - Gemini adds that embedding the whole question keeps context: an extracted "blue lips" alone could match
     hypothermia, while "swallowed meat + lips turning blue" means choking.
   - Claude and GPT: reconsider a tagger only if a controlled test on fresh human-written situations shows a real gain.
6. **Amend decision 20 to allow hidden, content-derived tags.** Score every page on its names and its tags, and use
   the topic hierarchy for browsing. GPT: group a page's matching tags so one page takes one result slot.
7. **A permanent test of situation descriptions** must guard any search change. It is written apart from the tags
   (Gemini: no words from the target page's title; GPT: human-written, independent).

## Each answer's rule against a repeat (they fit together)

- **Claude:** no owner idea is narrowed or dropped without a build-sheet line in the owner's own words, marking each
  part adopted, changed or dropped, with the evidence. A part dropped without a measurement is "untested". This rule
  is now in build-sheet decision 21.
- **GPT:** every redesign carries each accepted requirement forward, with an acceptance test, or records the owner's
  decision to retire it.
- **Gemini:** no change that narrows search without a separate test on the permanent situation set.

## Split

- **Tag form.** These forms fit the owner's design:
  - Claude: a short fixed tag list (hazard, body part, setting) plus free situation phrases.
  - Gemini: colloquial keywords ("rattler", "blue lips") plus situation phrases, word search and meaning combined by
    reciprocal rank fusion.
  - GPT: situation phrases, with optional fixed tag descriptions.
- **Claude's 12-03 reply.**
  - Claude: "partly right".
  - Gemini and GPT: the three changes were sound.
  - All three put the error on 12-07.
