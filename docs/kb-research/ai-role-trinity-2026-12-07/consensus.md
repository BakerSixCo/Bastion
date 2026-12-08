# AI-role trinity, 2026-12-07: consensus

Owner 12-07: "Ask trinity", on the proposal "using search for what we build in and then using AI for any information
the user adds … otherwise we cannot search those docs", and on what AI should do on the phone. Brief: `brief.txt`.
Claude's answer was sealed first (0f1580d4). Gemini (gemini-4-neon-high, agy) and GPT (Codex, high reasoning)
answered blind and in parallel. No arithmetic needed checking.

**Verdict:** plain search for everything, verbatim, with no answer-writing AI (3/3). The chat model leaves release
builds (3/3). Meaning-based ranking is the one AI search role worth testing, and only after the plain baseline (3/3).

## 3/3: agreed

1. **The owner's proposal changes. Its premise is wrong:** user documents are already searchable without AI (SQLite
   FTS4 passage index). Use the same plain search for built-in cards and user documents. Show user-document hits as
   verbatim passages with the document name and page, labelled as the user's own. Say "not covered" when nothing
   qualifies.
2. **No AI-written answers from user documents** (drop). The model failure rate is the same, and user files are
   unchecked: errors, missing conditions, possibly text written to steer a model. Generation stays in debug builds for
   evaluation only.
3. **Meaning-based ranking (embedding model): test, after the plain-search baseline.** Ranking only: hybrid with plain
   search (reciprocal rank fusion), passages verbatim, strict hits first, the abstention floor kept. It is adopted only
   if, on the PC, recall@5 rises and near-miss displays on the 142 negatives do not. Then measure phone latency,
   memory, storage and import cost (Gemini, GPT). It should also be scored on user-document-like material apart from
   cards (GPT).
4. **Speech in and out: keep.** Show the transcript before it is used; never send an unconfirmed radio message; read
   aloud the displayed, attributed text. Gemini and GPT add: measure word error rate offline under wind and noise,
   checking critical words, negation, numbers and units.
5. **The 2–4 GB chat model does not ship in release.** It has no measured safe role, and every search path works
   without it. Keep it for debug and evaluation. Gemini adds the cost: installs blocked on older phones, out-of-memory
   crashes, battery, cold start.
6. **Order:**
   1. Measure the plain search on the 142 near-miss negatives and freeze it.
   2. Test on held-out questions with known sections.
   3. Build the phone screens (search, import, speech).
   4. Test embeddings last.

## 2/3: majority (Gemini, GPT; Claude would have measured first)

- **Drop the model's radio card picker; do not measure it first.** Sending the wrong approved card over the radio is a
  silent wrong answer, and zero errors in a finite test cannot prove zero risk. Radio auto-answer uses code matching
  with strict abstention ("not covered") or stays off. Gemini: deterministic thresholds with abstention, measured as
  risk-coverage. GPT: wrong sends among all sends and the share answered, including lookalikes and uncovered
  questions.

## 1/3: noted

- **Adopted (cheap, an honest state):** GPT: if an imported scanned PDF yields no text, say it could not be indexed.
- **For the radio work, not adopted now:** GPT: limit automatic radio replies to explicit card-ID requests, or leave
  them off. That is a new symbol rule (only a leading symbol is a command), so it is an owner decision.

## What changes (needs the owner's go-ahead: it reverses "The AI stays on the phone", owner 2026-11-25)

- Release builds stop shipping the chat model. `provision.ps1` stops copying it by default; Ask and the radio work
  without it, as they already do on phones under 12 GB.
- Radio auto-answer loses the model pick step (`CardRouter.route` and the `RadioCardFallback` model pick). It answers
  by code matching (exact wording → code shortlist + subject check → menu) or says "Not covered by radio."
- On-phone AI is then speech in and out, plus, if it earns it later, meaning-based ranking (about 300 MB).
