### 1. Change — keep broad search in the library

The proposed two-list Ask screen is wrong for this safety context. Users may act on a section displayed beneath their question, even under “Sections that may help.” Keep one gated list of source sections in Ask and put broad word search behind an explicit **Search library** action. Strict matching is the safer starting point, but it found only 4 of 158 covered lay questions. “Matches” overstates what it establishes.

### 2. Change — require applicability before ranking

Label the list **Source sections**. Show up to five, with no filler or duplicates. Display the heading path, publisher, audience, date, and applicable warnings. Require evidence for the requested entity and action, and preserve qualifiers that change the advice, including negation and age. A BM25 score cannot establish applicability. A spider query must never surface snake-bite advice. If diagnosis, identity, or applicability is unresolved, show **Not covered by Ask** and offer library browsing. Keep the plant and mushroom refusal and the mesh restriction.

### 3. Change — freeze the release test before opening the seal

Follow TREC-style test collection practice. Freeze the corpus, build, thresholds, scoring, and release rules. Keep each intent and its paraphrases together and audit source-page overlap using split metadata. Add a separately sealed challenge set with source-backed expected results for near misses, negation, wrong audiences, and uncovered questions. Score the locked build once. A failed build needs a fresh holdout after changes. [NIST TREC](https://trec.nist.gov/howto.html)

My proposed bars are zero hazardous cards at **any** displayed rank, zero results on high-risk uncovered cases, and at least 80% recall@5 on covered lay intents in the enabled scope. Report recall@1, abstention, end-to-end coverage, and confidence bounds by risk group. Zero in 142 independent trials would still give a one-sided 95% upper bound of about 2.1%. Unjudged outputs cannot count as safety passes. [NIST exact binomial limits](https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm)

### 4. Accept — keep the release path model-free

BM25’s 131 of 158 shows that lexical ranking can find useful candidates. It leaves safe display untested. Try deterministic aliases for unambiguous terms behind the same gates. If the owner reopens semantic research, test a frozen offline encoder for candidate retrieval only, with identical gates and paired comparisons of recall, abstention, and hazardous displays.

### 5. Change — run the evaluation before phone integration

Build a desktop replay harness and a clickable mockup. Test extraction fidelity, warning inheritance, and both retrieval paths on tuning data first. Use critical-task usability testing with representative lay users, if the owner permits participation, to observe wrong-card selection and what users do when Ask abstains. Participants would exercise the interface. If the no-reviewer rule leaves applicability or critical use errors unvalidated, keep high-risk topics in library browsing and defer Ask for those topics. [FDA human factors guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/applying-human-factors-and-usability-engineering-medical-devices)