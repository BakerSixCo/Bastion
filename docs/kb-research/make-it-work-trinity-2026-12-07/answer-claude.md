# Claude's answer (sealed before Gemini and GPT were asked)

Model: Claude Fable 5.2 (Anthropic's top model), from the brief alone (owner 12-07: "Ask the highest tier models
from each").

## 1. Is the goal wrong?

Yes. "Free-text question in, the right guidance or 'not covered' out" is open-domain question answering with
abstention. No trusted shipped first-aid product does it.

- **Red Cross First Aid app:** a fixed list of about 30 emergencies. You tap one and get steps. Search only filters
  titles.
- **Dispatch and nurse triage (MPDS, Schmitt-Thompson):** the operator picks a chief complaint from a closed list, then
  follows a script.
- **Military and ICRC/WHO (TCCC cards, WHO Basic Emergency Care):** checklists by problem, such as bleeding, airway and
  breathing.
- **WikEM, Kiwix:** title type-ahead and categories.

Copy three things from them: a closed topic list, recognition over recall, and browse first.

Your near-miss metric is also wrong for a pick list. A list of titles is an index, not an answer. Showing "CPR" for
"I have asthma, can I get CPR?" is correct behaviour. The wrong behaviour is showing "Snake bites" for warfarin, and
that comes from matching card bodies.

## 2. One design

**What the user sees.** An Emergency screen with a grid of 30–40 plain-named topics (Bleeding, Not breathing,
Choking, Snake bite, Burns, Heat, Cold and so on). Tapping a topic opens its official sections word for word under the
publisher's headings, with source and date.

**How content is found.** The search box and push-to-talk filter topics only. They match topic titles plus a
hand-kept list of index terms per topic (rattlesnake, copperhead, fangs, bit → Snake bite). These are navigation terms,
like a back-of-book index or MedlinePlus "also called". They are not medical text. Card bodies are never matched, and
there is no ranking model and no score floor.

**Outside the content.** If no index term hits, show "No emergency topic matches" with two buttons: "Browse all
topics" and "Search the library (reference passages, not checked guidance)". Qualifiers are ignored on purpose. Each
topic page carries one fixed notice that it is general guidance and does not account for conditions or medicines.

**What "works" means.** On a sealed set of human-written lay questions:
- In-scope questions show the right topic in the top 3 at least 90% of the time.
- Questions on an uncovered topic (such as UTI signs) show no topic at least 95% of the time.
- Qualifier questions count as correct when the base topic appears.
- A person finds the right page within 30 seconds in at least 9 of 10 scenarios.

## 3. Stop doing

- Matching questions against card bodies (BM25 or embeddings) and tuning floors.
- Using 486 cards as the retrieval unit. Use about 40 topics.
- Model-written paraphrases, model reviewers and the planted-error gate. You no longer write medical text, so they
  guard nothing.
- Counting "a list appeared" as a wrong answer.
- More panels about bars.

## 4. Build plan (about one week)

1. **Topic table (1 day).** Map the 75 pages to 30–40 topics. Pass: every card sits in exactly one topic, every topic
   has an official "what to do" section, and a script confirms the text is byte-identical to the source.
2. **Index terms (1 day).** Give each topic 10–30 terms, drawn from publisher synonyms and the tuning set's words.
   Pass on tuning: lay groups at least 90% in the top 3, and uncovered-topic negatives at least 95% with no topic.
3. **Screens (2 days).** Build the grid, filter, topic page and no-match screen. Pass: every topic is reachable in two
   taps from Home, and an instrumented test passes in airplane mode. The grid can ship here: with no matcher, nothing
   can be mismatched.
4. **Sealed holdout, once (1 day).** Use fresh questions from people who have not seen the index. Pass: the same bars
   as step 2. On a fail, add terms and run one new holdout. On a second fail, ship search as a title-only filter.
5. **Hallway test (half a day).** Five lay people (family counts) do 10 scenarios each. Pass: at least 9 of 10 reach
   the right page within 30 seconds.

No step may add a model. Any change of bars needs a written owner decision.
