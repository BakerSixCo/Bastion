---
id: ask-route-eval-1
lane: A
status: ready
order: 1
branch: chatgpt/ask-route-eval-1
updated: 2026-12-05 14:02
---

# ask-route-eval-1: measure Ask's card check on the real cards (Claude review of ask-route-check-1, 12-05)

`ask-route-check-1` is merged: Ask shows a model's card pick only if `subjectMatches` and `supportsChoice` both pass,
and otherwise shows the close cards as a menu (Claude changed the menu label to say BASTION is not sure which fits).
The task's measurement was not done: its test uses two cards and one question. What is left:

1. **Measure on the real cards.** A JVM eval (frozen fixture of the shipped cards, as `RadioCardCodeEvalTest` does)
   that runs `AskSession.routeCard` over `tools/model-eval/radio-questions.json` and the frozen
   `radio-questions-holdout.json` (measure on it, never tune on it) with three pickers: an oracle (picks the gold card
   when it is on the shortlist), an adversary (each wrong shortlist card in turn) and one that abstains. Report shown
   right / shown wrong / menu / not answered, for the old path (`CardRouter.route` + `subjectMatches`) and the new one.
   The adversary must show 0 wrong cards on the new path; the oracle's loss (answers that became menus) is the cost.
2. **One shared check.** Move `supportsChoice` out of `mesh/` into `ai/` so Ask and the radio call the same
   function (the spec's "one shared function both use"); radio behaviour unchanged (`RadioCardCodeEvalTest` same numbers).
3. `AskCardRouteTest`: do not assert the old path's wrong answer (it breaks when `route` is tightened); keep the
   new-path assertions and add a case for the rare-term rule with more than two cards.

Tests: the new eval, `AskCardRouteTest`, `RadioCardCodeEvalTest`, all JVM tests, lint. Report the numbers table.
