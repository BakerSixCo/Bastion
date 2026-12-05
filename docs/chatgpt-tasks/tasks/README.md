# Lane tasks: one file per task

The ChatGPT lanes' work, one task per file (Claude 12-05, after the owner asked for it; the standard is an issue
tracker: one ticket, one state). `../BOARD.md` lists every lane's open tasks in order and is generated from these
files. A lane runs `tools/chatgpt/checkin.py`, which prints its list, each task's progress and its NEXT task.

## Now

Needed first (owner 12-04): anything that can put a wrong card, a security hole or a privacy leak on the phone; then
what lets cards ship (current sources); then the library rebuild's critical path. Budget (owner's usage screen 12-05
10:36 on the owner's clock): the 5-hour window is empty until about 3 hours later and 32% of the week is left until Thu
12-10 00:38. This morning's run used 16% in about two hours, so about two full windows remain. After the reset Lanes A,
C and D run one window; Lane B stays off (Claude does Lane B's fixes). Work your list in order without pausing between
tasks, nothing outside it, the tests each task needs and no extra exploration. If the limit stops you mid-task, commit
what you have as WIP with a one-line report.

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
