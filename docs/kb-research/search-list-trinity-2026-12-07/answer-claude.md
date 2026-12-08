# Claude's answer (sealed before Gemini and GPT were asked)

**1. Two lists: accept.** It is the standard search-page pattern ("best matches" above "all results"), and it keeps
each list's claim honest. The strict list keeps its measured claim (0 wrong on tuning). The search list claims only to
be search, like a book index or Kiwix search. One merged ranked list would mix a measured claim with an unmeasured one.
Strict only fails real users: 4 of 158 lay questions.

**2. Search list rules: accept with these.**
- At most 5, only whole cards (never fragments), each with heading path, publisher, audience and date.
- The label says what it is: "Search results: check the heading fits your situation."
- A result needs at least one question content word in its heading path. A body-only hit is too weak to list.
- No result is opened, spoken or sent automatically. No "best answer" styling on the first result.
- Near misses (spider vs snake bite) stay visible as what they are: the heading says "Snake bites". The user sees the
  topic before opening it. Negation needs no special handling, because nothing is asserted.
- Medical topics: the same rules. The specimen-edibility refusal runs first; public-audience sources only.

**3. Measure: change the protocol before opening.**
- Add the search list to the frozen protocol before the holdout opens.
- Search recall@5 on the sealed paraphrases is reported with a preset floor: a 95% lower bound of at least 0.70 for
  sections that have a card. Tuning is 131/158 = 0.83.
- Also report a top-1 wrong-topic rate on paraphrases and the share of negatives that get any search result. These
  are reported, not gated: search does not claim fit.
- The strict list keeps its bars: 0 false matches, 0 wrong above right, recall floor 0.80.
- Then run the frozen build in the app.

**4. No model on the finding path: accept.** The measured models (asks) gave no safe gain. The owner's direction and
the numbers agree: plain search reaches 83% top-5 with no model. A lay-to-publisher synonym table is the only
candidate left, and it is premature: decide after the holdout shows which misses remain.

**5. Next step: freeze, then build on the phone.** Freeze the protocol with the search criteria first. Then build the
search list in the app, reusing the source-list screen. Then open the holdout once and run the frozen build on the
phone.
