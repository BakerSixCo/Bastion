---
id: radio-model-eval-1
lane: A
status: ready
order: 2
branch: chatgpt/radio-model-eval-1
updated: 2026-12-04 23:00
---

# radio-model-eval-1: measure the radio fix in model mode (Claude review 12-04 23:00)

`radio-wrong-s24-1`'s before/after table is code-only mode, which the change cannot affect. Run `RadioCardEvalTest`
in model mode (not `codeOnly`) on the emulator on both corpora, at `f20addff` (before) and at the merged fix (after):
right / menu / wrong / not covered for each; wrong must be 0 after. Add two JVM tests: two cards with equal evidence plus
a model pick give a Menu; a pick of `animal-bite-first-aid` for the dog-bite question gives Found or a menu holding it.
Freeze the card fixture the new test uses (copy the two cards into test resources) so a card edit cannot break it.

(Moved from `lane-a-queue.md` on 2026-12-05; this file is the spec now.)
