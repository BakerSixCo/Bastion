# Claude's answer (sealed before Gemini and GPT were asked)

**1. Change.** The premise is off: user documents can already be searched without AI. They are indexed with SQLite
FTS4 and found by plain word search, the same method as the cards. Search both the same way. Show user-document hits
as verbatim passages with the document name and page, labelled as the user's own. The difference between built-in and
user content is the trust label, not the search method.

**2a. Meaning-based ranking: test, after the plain-search pilot.** It only reorders verbatim passages and never
writes text, so its risk is the same as search: a wrong passage shown, labelled as search.
- It should rank only candidates plain search already found, or be fused with it (reciprocal rank fusion, the standard
  hybrid). The abstention floor and the "Not mentioned" flags stay.
- It is adopted only if, on the PC tuning set, lay recall@5 rises and near-miss displays on the negatives do not.
- The same model would serve user documents. We cannot measure on those, so our corpus is the proxy.
- At about 300 MB it is a fraction of the chat model.

**2b. AI-generated answers from user documents: reject.** This is the same 49–61% wrong-answer problem. User documents
are also unchecked and may hold text written to steer the model. Document contents are data, not instructions.

**2c. Chat-model picker: test, then keep only if earned.** Measure it on the radio question sets it was built for.
Keep it only if wrong picks stay at 0 and it adds matches that code alone misses. Otherwise drop it.

**2d. Speech in and out: keep.** These are deterministic-use tools, not answer sources. Push-to-talk shows the
transcript before it searches and never dictates radio messages. That is already the rule.

**3. No, not by default.** A 2–4 GB component with no measured safe role should not ship by default. Keep it as an
optional managed asset for debug and evaluation. Return it to release only if 2c earns it a role.

**4. Order.**
1. PC test of the one-list plain search against the negatives, then freeze.
2. Open the holdout once.
3. Build the phone screen, for cards and user documents.
4. Measure the radio picker and decide on the chat model.
5. Test meaning-based ranking last, as an add-on that must beat plain search.
