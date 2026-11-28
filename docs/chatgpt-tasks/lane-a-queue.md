# Lane A queue: Gradle, adb and the emulator (Session 1, `Bastion-chatgpt`)

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-a-queue.md`). Claude updates it.**

**The only lane allowed to run Gradle, `adb` or the emulator.** Rules: `AGENTS.md`, `CLAUDE.md` (`adb install -r` +
`am instrument`, **never** `connectedAndroidTest`; never wipe the emulator or clear app data). Stay off card/flow
text, `ai/CheckedAnswer.kt`, `ai/QueryPlan.kt`, Meshtastic device pages and route math. Work in order. When a task is
committed, start the next one (standing order). Each task branches from `origin/claude/hello-e9r4rq` unless its spec
says otherwise.

**ORDER NOW (Claude, 14:35), after `historic-fallback-1`:** `kit-trim-swap-1` (gets the 15:2 CPR checklist off the
phone) → `device-db-export-1` (unblocks Lane B) → **`cap-fix-1`** → **`trap-answer-test-1`** → `zim-eval-14-1` →
`release-smoke-1` AI re-check → Section D. Do **not** stop between tasks.

| # | Task | Spec |
|---|---|---|
| 1 | `kit-3-measure`: commit the report (the measurement ran at 12:26) | `kit-3.md` and the board |
| 2 | **`normalize-fix-1`**: U+FFFD → space; canning words unsearchable on the phone (priority) | `normalize-fix-1.md` |
| 3 | **`historic-enforce-1`**: `historic` documents out of AI answers, still in the Library (owner-approved 2026-11-28) | `historic-enforce-1.md` |
| 3 → | **`historic-fallback-1`** (owner: "no coverage gaps"): `HISTORIC` becomes a fallback tier, not an exclusion. **Next after your current task**, before anything else | `historic-fallback-1.md` |
| 3a | **`device-db-export-1`** (quick): export the emulator's library database for Lane B's exact-parity run | below |
| 3b | **`kit-trim-swap-1`** (quick, missed in normalize-fix-1): put the trimmed HHS and CISA PDFs on the emulator | below |
| 3c | **`zim-eval-14-1`**: `ZimRetrievalEvalTest` is 13/14; the gate is 14/14 | below |
| 4 | `kit-coverage-1`: Claude's 111-case eval, tuning and holdout, each MISS classified | `kit-coverage-1.md` |
| 5 | `release-smoke-1` AI-leg re-check (the emulator now has room for the model) | board, `release-smoke-1-report.md` |
| 6 | `a11y-insets-1` | `a11y-insets-1.md` |
| 7 | `perf-statfs-1` | `perf-statfs-1.md` |
| 8 | `perf-libsearch-1` | `perf-libsearch-1.md` |
| 9 | `feat-reader-textsize-1` | `feat-reader-textsize-1.md` |
| 10 | `a11y-semantics-1` (touches `ui/HomeScreen.kt` like #7: do it after #7 is merged) | `a11y-semantics-1.md` |
| 11 | `gui-icon-1` | `gui-icon-1.md` |
| 12 | `perf-strictmode-1` | `perf-strictmode-1.md` |
| 13 | `mem-tilecache-1` (before the staged `mem-rgb565-1`, same file) | `mem-tilecache-1.md` |
| 14 | `test-lint-1` | `test-lint-1.md` |

**Inserted by Claude when the evidence lands** (they jump the queue when they appear on the board):
`normalize-fix-2` (from Lane C `glued-tokens-1`), a candidate-cap fix (from Lane B `retrieval-mirror-2` /
`retrieval-screen-1`), and a column-order setting change (from Lane C `column-order-1`).

---

## 3a. `device-db-export-1`: give Lane B the phone's exact search data

On-device kit retrieval is **5/44**, but the PC mirror replay gets 23/44 and matches the device's top-3 on only 9.6%
of questions. The mirror cannot know the device's real import order (it decides which 5,000 unordered candidates get
scored), and the device library also holds **bundle PDFs extracted from ZIMs** (`files/Emergency Preparedness
(11).pdf`, ...) that the kit does not have. With the debug build installed, copy the app's library database off the
emulator (`adb exec-out run-as com.bastion.terminal cat databases/bastion.db`; check `KitRetrievalEvalTest`'s
`DB_NAME`), plus a doc-id → filename/provenance/import-time listing, to
`C:\Users\ccie5\StudioProjects\Bastion\tools\kit\out\device-db\` (git-ignored). Do not modify the device. Record the
SHA-256 and app version. **Done when:** the files are there and a short note on the board says so.

## 3b. `kit-trim-swap-1`: the phone must get trims, never the originals

`normalize-fix-1` ran before the trim step was added, so the emulator still has the **full** HHS Ship's Medicine
Chest, with its outdated 15:2 CPR checklist. Kit rule: an entry with a `trim` plan ships its trimmed PDF. Remove
`HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf` from the emulator's `docs/` folder and push
`C:\Users\ccie5\StudioProjects\Bastion\tools\kit\out\HHS-Ships-Medicine-Chest-2003-kit-trim.pdf` plus both
`CISA-*-kit-trim.pdf` from the same folder. Re-index the way `normalize-fix-1` did (remove the stale entry by exact
title, rescan). Never clear app data. **Verify:** a Library search for "15 chest compressions" returns nothing, and
all three trims are indexed.

## 3c. `zim-eval-14-1`: why is `ZimRetrievalEvalTest` 13/14?

CLAUDE.md requires 14/14. `normalize-fix-1` reports a "pre-existing CPR compression-rate miss" on a WikiMed-only run.
Find when it started: the ZIM file version (`wikipedia_en_medicine_nopic_2026-10` vs the one the test was written
for), an app change since, or the eval-lean emulator. Give the case, the expected article, what came back, and the
cause. **Do not loosen the test.** If the cause is a changed WikiMed edition, say so and propose a case update for
Claude to approve. **Done when:** the cause is documented with evidence.

**Coming next from evidence:** `cap-fix-1` (when Lane B's `retrieval-screen-1` and `device-db-parity-1` confirm the
5,000-candidate cap), `normalize-fix-2` (Lane C's `glued-tokens-1` mapping and `normalize-fix-2-prototype`), and a
per-document stream-order override (Lane C's `stream-order-override-1`, which addresses the wrong-dose pairings found
by `pair-splice-risk-1`).

**Kit gap-fill program (owner directive 2026-11-28):** after each kit batch Claude accepts, run `kit-device-N` (a test
subset on the emulator, eval baselines unchanged). See `kit-gapfill-queue.md`.

## `cap-fix-1`: a bounded 20,000-candidate cap on the phone (device trial)

Lane B's `retrieval-screen-1` (PC mirror, full PdfBox corpus): the unordered `LIMIT 5000` candidate fetch
(`data/LibraryStore.kt:446-449`, `MAX_CANDIDATES` at `:659`) starves BM25. A **20,000** cap together with the U+FFFD
cleanup raised kit-coverage tuning from **50/59 to 57/59**, with three kit-question regressions (**`rr01`, `rr02`,
`wx02`**). On the device, kit-coverage is **32/56 tuning, 16/35 holdout**, and 42 of the 43 misses are search misses.
Set `MAX_CANDIDATES = 20000`, with no other change. On the emulator: `RetrievalEvalTest` 13/13,
`ZimRetrievalEvalTest`, `KitRetrievalEvalTest` (kit-3's set), and kit-coverage **tuning only** (the holdout is
measured once, at the end). Check `rr01`, `rr02` and `wx02` specifically, and measure **retrieval latency** per
question before and after (log `SystemClock.elapsedRealtime()` around `retrieve`; report median and p95). Report it
and leave it for Claude's decision; do not merge.

## `trap-answer-test-1`: do the answer checks hold on the riskiest no-answer questions?

Lane B's `retrieval-traps-1` found that for **21 of 38** trap (unanswerable) questions search returns at least one
**risk-3** passage: a plausible number or instruction from a nearby subject. Those questions are listed worst first
in its report on `chatgpt/retrieval-traps-1`. With the model installed (storage now allows it), run each of the 21
through the **real** checked-answer path on the emulator (the existing `CheckedAnswerEvalTest` harness, a copy of its
question file containing only these traps). The pass condition is exactly `Grounding.NO_ANSWER` for every one. **Any
shown answer is a wrong-answer bug:** report the trap, the shown answer, the cited passage and which check passed.
**Do not change `ai/CheckedAnswer.kt` or `ai/QueryPlan.kt`**: Claude owns the fix.
