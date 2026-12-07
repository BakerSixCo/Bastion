# Lane tasks: one file per task

The ChatGPT lanes' work, one task per file (Claude 12-05, after the owner asked for it; the standard is an issue
tracker: one ticket, one state). `../BOARD.md` lists every lane's open tasks in order and is generated from these
files. A lane runs `tools/chatgpt/checkin.py`, which prints its list, each task's progress and its NEXT task.

## Now

**Redirect (owner 2026-12-06): BASTION stops writing its own cards.** Cards become source cards: whole, unchanged
sections of current official publications (`docs/source-cards-design.md`, build-sheet decision 17). The written-card
gate work (reviewer trials, checklists, hazard registers) is parked, and round three stays sealed. Lane D builds
`source-cards-1`; Lane A finishes `page-view-1`, the original-page view every source card opens. **Owner 12-06 "Proceed":**
the prep list in `docs/kb-research/source-cards-trinity/consensus.md` is queued. From Monday 12-07, Lane B runs
`lay-sources-1` then `source-questions-1`, Lane C runs `html-tree-1`, and Lane A runs `source-list-phone-1` after
`page-view-1`.

**Slow down (owner 12-05: Claude has 17% of its week left until Monday 12-07, and every lane commit needs a Claude
review).** After the 5-hour reset only Lanes A and D run: each finishes the open tasks on its list and then runs
`idle_wait.py`. Lanes B and C stay off until Monday. A's later tasks (page view, one message, GPS off, wipe, hardening)
are parked until then. Needed first (owner 12-04): anything that can put a wrong card, a security hole or a privacy
leak on the phone; then what lets cards ship (current sources); then the library rebuild's critical path. ChatGPT has
32% of its week until Thu 12-10 00:38. Work in order, nothing outside your list, the tests each task needs and no extra
exploration. If the limit stops you mid-task, commit what you have as WIP with a one-line report.

## Fields

Front matter between `---` lines, then the spec; the first heading starts with the task id.

- `id`: the file name without `.md`. `lane`: A to E. `branch`: where the work is committed. `base` (optional): what a
  new branch starts from, if not `origin/claude/hello-e9r4rq`.
- `status`: `ready` and `fix` run in `order` (whole numbers, unique per lane); `blocked` needs `needs:` (what it waits
  for); `parked` is not started; `done` is blessed or closed.
- `updated`: local time (`YYYY-MM-DD HH:MM`) when Claude last asked for new work on the task.

## Who changes what

- Claude owns these files and regenerates the board (`python -I tools/chatgpt/tasks.py board`; `--check` fails on an
  invalid file or a stale board). Lanes never edit them: problems go in the task's report,
  `docs/chatgpt-tasks/<id>-report.md`.
- Progress is read from the branch, not stored: a newest commit newer than `updated` that is not a WIP commit means
  "committed, waiting for Claude's review", and the lane moves to its next task.
- Review: blessed means `status: done`. Sent back means a new `<id>-fix` task (status `fix`, same branch, `updated`
  now) and the first task `done`. Unblocking sets `updated` to now.
- The old `lane-X-queue.md` files are history: their remaining specs are not tasks unless a file here names them.
