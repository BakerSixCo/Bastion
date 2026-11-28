# Lane A queue: Gradle, adb and the emulator (Session 1, `Bastion-chatgpt`)

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-a-queue.md`). Claude updates it.**

**The only lane allowed to run Gradle, `adb` or the emulator.** Rules: `AGENTS.md`, `CLAUDE.md` (`adb install -r` +
`am instrument`, **never** `connectedAndroidTest`; never wipe the emulator or clear app data). Stay off card/flow
text, `ai/CheckedAnswer.kt`, `ai/QueryPlan.kt`, Meshtastic device pages and route math. Work in order. When a task is
committed, start the next one (standing order). Each task branches from `origin/claude/hello-e9r4rq` unless its spec
says otherwise.

| # | Task | Spec |
|---|---|---|
| 1 | `kit-3-measure`: commit the report (the measurement ran at 12:26) | `kit-3.md` and the board |
| 2 | **`normalize-fix-1`**: U+FFFD → space; canning words unsearchable on the phone (priority) | `normalize-fix-1.md` |
| 3 | **`historic-enforce-1`**: `historic` documents out of AI answers, still in the Library (owner-approved 2026-11-28) | `historic-enforce-1.md` |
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
