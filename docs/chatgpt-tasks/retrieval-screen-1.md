# Task retrieval-screen-1: screen retrieval improvements on the PC mirror (branch `chatgpt/retrieval-screen-1`)

**Lane B (Session 2), after `retrieval-mirror-2` reaches parity. Python only.** Branch from `chatgpt/retrieval-mirror-2`.

Rules: `AGENTS.md`, `CLAUDE.md`. No network, **no app-code changes**. This task only ranks ideas, so the emulator
confirms the best one or two instead of all of them. **Never look at or tune on `kit-coverage-v1-holdout.json`.**

## Candidates (each a switch in the mirror, measured alone and then in the best combination)

1. **Candidate cap** (from `retrieval-mirror-2`): raise or remove the 5,000 limit, or pre-rank candidates.
2. **U+FFFD as a space** in `normalizePdf` (Lane A's `normalize-fix-1`): confirm the gain and look for side effects.
3. **GPU page notes as an extra indexed field**: `C:\Users\ccie5\StudioProjects\Bastion\tools\gpu\out\page-notes.jsonl`
   (a one-line summary and 5–15 key terms per kit page, written by Gemma, a search aid only) added to each chunk's FTS
   text from its page. This is the enrichment the harvest plan never closed the loop on.
4. **Chunk size**: target 500 / 700 (current) / 900.

## Measure

`kit-coverage-v1.json` (tuning), `kit-questions.json`, and the 13-case `RetrievalEvalTest` fixture, which **must stay
13/13**. Report hits per topic, every regression (a HIT that became a MISS) with the question, and for the trap
(unanswerable) questions what comes back. A candidate that regresses any `RetrievalEvalTest` case is out.

## Done when

`docs/chatgpt-tasks/retrieval-screen-1-report.md` is committed with a table (candidate → hits, regressions, cost) and
**at most two** recommended changes for device confirmation, with the exact Kotlin location each would touch.
