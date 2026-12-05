---
id: ask-route-check-1
lane: A
status: ready
order: 3
branch: chatgpt/ask-route-check-1
updated: 2026-12-04 23:00
---

# ask-route-check-1: the same wrong-card path in Ask (Claude review 12-04 23:00)

`AskSession.kt` (~line 114) calls `CardRouter.route(model, ...)`, re-checked only by the body-text `subjectMatches`, the
check that let the S24+ send `dangerous-animals-encounter` for a dog bite. Apply the same rule as the radio fix (the
model's pick must pass `RadioCardFallback.supportsChoice`, or one shared function both use), failing closed to the
menu. JVM test with the real cards (frozen fixture) for the dog-bite question; `CardEvalTest`/Ask measurements before
and after, wrong cards 0.

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)
