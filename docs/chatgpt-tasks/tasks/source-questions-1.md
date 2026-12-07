---
id: source-questions-1
lane: B
status: parked  # Claude is building this on claude/source-questions-1 (owner 12-07: "as quickly and as accurately as possible")
order: 2
branch: claude/source-questions-1
updated: 2026-12-07 06:55
---

# source-questions-1: question sets the publishers wrote, plus questions that must get no card (owner 12-06)

After `lay-sources-1`. The trinity's method for measuring the candidate list without human labels
(`docs/kb-research/source-cards-trinity/consensus.md`): positives the publisher wrote on both sides, and negatives that
are "not covered" by construction. Models never label anything here.

Branch from `origin/claude/hello-e9r4rq`. Python only.

## Build

`tools/knowledge/source-pilot/questions.py` and its tests.

**Positives** (each with the label it is checked against, never one a model chose):
- **FAQ pairs.** For every FAQ on a pilot source's pages, the publisher's question, labelled with the section that
  holds the publisher's own answer.
- **Heading pairs.** Headings that are already questions ("What should I do if…?"), labelled with their section.

**Negatives** (none should get any card):
- topics the pilot holds no source for (pick them from `docs/library-goal.md` domains);
- age mismatches: a child's version of a topic where the pilot holds only adult guidance;
- negations whose answer is not in the pilot ("is it safe to cut a snakebite?" when no pilot source addresses
  cutting);
- the excluded IDENTIFY question type: whether one particular wild plant, mushroom or berry is safe to eat.

Write each negative from a fixed template, and record which template and slots made it.

**Split:**
- a **tuning set**: about 30%, committed;
- a **sealed holdout**: about 70%, written to `tools/knowledge/source-pilot/.sealed/holdout.jsonl` (gitignored).

Commit only the holdout's SHA-256 and its counts by kind. Lanes A and D never read the holdout. Claude opens it once,
for the pilot's measurement.

**Measures, defined in code** (`measure.py`, run here on the tuning set only):
- **menu recall:** the right section is among the listed candidates;
- **false match:** a negative gets any candidate.

## Report

Write `docs/chatgpt-tasks/source-questions-1-report.md`, with:
- the counts by kind and source;
- 10 tuning positives and 10 tuning negatives quoted;
- the holdout's SHA-256.

One commit per unit; never push or merge; check in with `checkin.py`.
