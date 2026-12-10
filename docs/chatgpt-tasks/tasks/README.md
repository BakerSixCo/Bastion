# Lane tasks: one file per task

The ChatGPT lanes' work, one task per file (Claude 12-05, after the owner asked for it; the standard is an issue
tracker: one ticket, one state). `../BOARD.md` lists every lane's open tasks in order and is generated from these
files. A lane runs `tools/chatgpt/checkin.py`, which prints its list, each task's progress and its NEXT task.

## Now

**ChatGPT reset Thu 12-10; the lanes are back (owner 12-10: "Chat got should be ready to rock"), run headless by
Claude through the Codex CLI (`tools/chatgpt/lane_run.py`; owner: "I want to work through you and you interact with our
models").** The source-card
pipeline Claude took on 12-07 is built and blessed. Guides (official pages, word for word) replaced Ask and the chat model
is out of release builds (owner 12-07); Guides search is Claude's work (guide-challenge-5 runs now), so no lane touches
`guide/` or `tools/knowledge/source-pilot/`. Open work, in order: Lane A (phone code) runs `one-message-1`, `gps-off-1`,
`harden-1`, `wipe-2`; Lane B (library data) runs `lib-overlap-5`, then `library-coverage-map-1`; Lane C runs
`redbook-extract-1-fix` (Docling in place of markdownify). Lane D has no open work: `lib-medical-labels-1` waits on section records, and
the written-card gate tasks stay parked (no medical text of ours ships, build-sheet decision 22). Lane E stays
decommissioned.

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
