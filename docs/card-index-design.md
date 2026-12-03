# Card index: categories, Browse, and a measured semantic matcher

Owner idea (2026-12-03): use the phone's AI to understand a question and pick category tags; keep an index on the
device, not in the model; answer with "flash cards" holding the real extracted text, never an AI-written answer;
for the user's own documents, do the best possible. Agreed in discussion the same day; this is the spec.

## What already exists (unchanged)

- Cards are written on the PC from quotes, checked by `build.pl`, approved only by the measured pipeline. The phone
  shows a card's text exactly as approved (`ai/KnowledgeCards.kt`). AI-written answers stay off in release
  (`ai/AiAnswerPolicy`).
- Matching today: BM25 over each card's title, asked wordings and answer (`CardRouter.rankedCandidates`), a subject
  check in code (`subjectMatches`), and on phones with the chat model, a forced-JSON pick among the shortlist that
  can only name a listed card or "none" (`CardRouter.route`). Close calls become a short menu; nothing else is shown.
- The index of the user's own documents is already built on the phone (`LibraryStore`, BM25 over passages, scoped by
  pack). Indexing on the phone is possible and done today.

## Where the idea departs from best practice, and the change

- **Categories must not be chosen by the phone model at answer time.** A 2–4B model labelling free text is a
  classifier with an unmeasured error rate, and a wrong tag silently hides the right card. Standard practice for a
  closed collection is a controlled vocabulary assigned when the item is catalogued (ANSI/NISO Z39.19), so the
  labels are fixed, reviewed and testable. Categories are therefore assigned **at build time on the PC**, reviewed
  with the card, and shipped as data. On the phone they serve Browse and narrow nothing on their own.
- **A tag filter before search is a single point of failure.** Retrieval practice fuses independent rankers rather
  than chaining filters (Reciprocal Rank Fusion, Cormack, Clarke and Büttcher, SIGIR 2009). If a semantic matcher
  is added it is fused with BM25, and the existing subject check and abstention stay after it.
- **"Understanding the question" is measured as matching, not as tagging.** The quantity that matters is wrong cards
  shown, so the matcher is judged on the existing wrong-card bound (at most 1% wrong automatic cards at 95%
  confidence on a fresh sealed holdout), with abstention as the safe outcome (selective prediction: Geifman and
  El-Yaniv, NeurIPS 2017).

## Design

1. **Taxonomy** (`tools/knowledge/taxonomy.json`, SKOS-style: id, preferred label, alternative labels, broader).
   Three levels at most (domain → topic → task), built from the library's domains and topics in
   `docs/kb-research/` so cards and sources share one vocabulary. Each card gets `categories: [ids]` (one or more),
   checked by `build.pl` (every id exists; every approved card has at least one).
2. **Browse** (phone). Ask gains a Browse tab: domain → topic → card titles, plus "Sources" under each topic (the
   current sections from the library method). It needs no model and works on every phone. Emergency flows stay on
   their own entry. Measured by a task test: a person finds a named card in under 30 s on 10 tasks.
3. **Semantic matcher trial** (PC first, then device). An embedding model ranks cards by similarity between the
   question and each card's title and asked wordings (nearest neighbour over many phrasings, not passage relevance:
   the 2026-11-23 finding that EmbeddingGemma could not separate answerable from unanswerable *passages* does not
   settle this task, and is the reason it is measured, not assumed).
   - Runtime: LiteRT-LM 0.19.1 already ships `EmbeddingEngine`, so EmbeddingGemma needs **no new library**, only a
     model file handled like the chat model (managed asset, provisioned, never downloaded by the app). A small
     permissively licensed encoder (e.g. bge-small-en-v1.5, MIT) is scored alongside as the control; a second runtime
     is not added unless it wins by a clear margin.
   - Fusion: RRF of BM25 and embedding ranks → existing subject check → existing model pick on large phones → menu or
     abstain. Card vectors are computed on the PC and shipped with `cards.json`; only the question is embedded on
     the phone.
   - Pass: wrong cards stay 0 on `radio-questions.json` and the Ask card set, the frozen holdout is untouched, and
     right-card coverage rises. Also measured on the phone: load time, memory, time per question. Shipping it is an
     owner decision (a new managed model file on every phone).
4. **The user's own documents.** Never AI answers. A question searches cards first; then the user's packs
   (`Scope.ASK`) and shows the matching **passages exactly as written**, with document, page and the original page
   view (library method §5). Own documents appear in Browse under "My documents", by pack. No automatic categories
   for them: a wrong automatic label is worse than none.

## Order of work

| | Work | Needs |
|---|---|---|
| C1 | Taxonomy from the library domains; `categories` on the 55 drafts; `build.pl` check | nothing new |
| C2 | Browse tab (cards and sources by category) | C1 |
| C3 | Embedding trial on the PC: EmbeddingGemma vs bge-small, RRF with BM25, wrong-card eval | model files on the PC (validation use) |
| C4 | Device trial through `EmbeddingEngine`; memory and latency | C3 passes |
| C5 | Ship the matcher | owner OK (managed model file) |

The bottleneck is not matching: **0 cards are approved** (`cards.json` is empty; 55 drafts wait on the planted-error
test reaching 100%). C1–C2 are cheap and useful with any number of cards; C3 waits until there are enough approved
cards to measure on.
