# Claude's monitor cycle (owner directive 2026-11-28)

Owner: *"Make sure we have continuous loops for each worker with an 'if idle, hourly check' on the queue, and Claude
should be actively monitoring, tracking and distributing work, and ultimately package and bless."*

Every worker runs a loop. **Claude runs this cycle at least hourly** (self-paced: about every 30 min while lanes are
reporting, 60 min when quiet) and logs each cycle in `monitor-log.md`. The log plus the task board (`BOARD.md`, generated from `tasks/`) are the
handoff: any Claude session (Fable returns about 2026-11-30 03:00) can pick up from them.

| Worker | Loop | Idle behaviour |
|---|---|---|
| NPU | `tools/npu/run_queue.py` (background) | re-reads `tools/npu/queue.json` hourly (`--idle-poll`, default 3600 s) |
| GPU | `run_queue.py --queue tools/gpu/queue.json` (background) | same, on the GPU queue |
| Sessions 1–4 (lanes A–D; E retired) | their task files (`tasks/`), read through `checkin.py` | `python -I $HOME/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` run from the worktree (the folder sets the lane): fetches every 10 min, returns on a queue change or after 60 min, then runs again |
| Claude | this cycle | at least hourly |

**Headless lanes (owner 12-10, "Grant it").** Claude runs lanes A–C itself through the Codex CLI that comes with the
owner's Codex app (ChatGPT subscription only): `python -I tools/chatgpt/lane_run.py <lane>`, one process per lane,
started through WMI so it outlives the Claude app. It fetches, switches the worktree to the NEXT task's branch,
records the heartbeat, runs `codex exec --sandbox workspace-write` (no network, never-approve) in the worktree, commits
what Codex left (the sandbox cannot write a worktree's own git folder; each lane gets `~/.bastion-lanes/tmp-<lane>` as
TEMP, since it cannot write the user's TEMP either), and stops a lane whose task ends twice without a committed report. Stop: create `~/.bastion-lanes/STOP` or `STOP-<lane>`.
Logs: `~/.bastion-lanes/logs/`. The sandbox account `CodexSandboxOffline` was granted read/run (icacls `(OI)(CI)RX`)
on Python 3.12, `tools/.venv-docling`, `tools/kit` (read-only, owner 12-10 "Yes"), the Android SDK and
`~/.bastion-lanes/ro-cache` (a copy of Gradle's `modules-2`, Gradle's read-only dependency cache), and modify on
`~/.bastion-lanes/gradle-A` and `android-A` (Lane A's own Gradle and Android homes, offline init script). Also list-only
(`(RD,RA)`, this folder only, owner 12-10 "Yes to all") on the folders above those: `~`, `AppData`, `AppData\Local`,
`AppData\Local\Android`, `AppData\Local\Programs`, `...\Programs\Python`, `StudioProjects`, `Bastion`, `Bastion\tools` and
`~/.bastion-lanes`, because Java resolves real paths folder by folder (Gradle failed without it). Undo:
`icacls <path> /remove CodexSandboxOffline /T` on each. Lane A has no emulator or adb in the sandbox: its emulator
checks are Claude's. The owner can still open a lane in the Codex app instead; never run both on one lane.

**Lanes A–D are live (reopened 12-04); E is retired.** Their work is the task shelf, `docs/chatgpt-tasks/tasks/` (its README gives the fields and who changes what). Keep open tasks only in the Now note's priority classes; when a lane has none, say so rather than inventing work.

## Each cycle

1. **Health.**
   - NPU and GPU: `run_queue.py --status` for both queues. If a runner is dead while approved work is pending,
     restart it in the background. Keep **at least 24 h** of approved work on each. Add jobs only in categories the
     owner has approved (search-index aids, drafting aids, evals); anything that downloads or installs needs the owner.
   - Lanes: `git branch --sort=-committerdate --format="%(committerdate:relative) %(refname:short)" | grep chatgpt/`,
     plus the branch each worktree has checked out (`git worktree list`). A lane with no commit for 3 h and no report
     is **possibly stalled**: note it on the board and tell the owner (Claude cannot type into a ChatGPT session).
     A lane working on anything but its NEXT task (`python -I tools/chatgpt/tasks.py list X`) is **off-order**: fix the task files and tell the owner.
   - Heartbeats: each worktree's `bastion-checkin.json` (`git -C <worktree> rev-parse --git-path bastion-checkin.json`),
     written by `tools/chatgpt/checkin.py` and by `idle_wait.py` every 10 min while idle. Older than an hour
     with no commit = stopped.
     **Stale heartbeat (over 45 min, no commit) on a lane with queued work: send the owner a push notification** naming
     the session, since only the owner can restart it.
   - Machine: free RAM and disk. Emulator storage when Lane A reports it.
   - `ReadNotifications` when notices are pending.
2. **Review** every new lane commit since the last cycle: read the report, check its evidence (test output, gate
   numbers, result labels), read the diff for owner-gated zones and project rules (no network, `NetworkGuardTest`,
   no card or flow text, no `ai/CheckedAnswer.kt` or `ai/QueryPlan.kt` changes, holdout never tuned on).
3. **Bless** = merge the lane branch into `claude/hello-e9r4rq` and push, recorded by setting the task's `status: done` (and in `monitor-log.md`)
   (branch, merge commit, evidence). Only when **all** of these hold:
   - Claude has reviewed it, and it touches no owner-gated zone (unless the owner asked for that change);
   - the gates were measured on it and are not worse: `RetrievalEvalTest` 13/13, `ZimRetrievalEvalTest` not below the
     current 13/14 (target 14/14), radio wrong card 0 (JVM and device), checked-answer wrong answers 0, kit-coverage
     **tuning** not lower, unit tests green; each result labelled (JVM / tested on emulator / simulated radio);
   - analysis-only branches (reports, PC mirrors, audits): the report is sound and labelled.
   **Never blessed by Claude:** approving card or flow text (`status: approved` stays the owner's), merges to
   `main`, new network use, changes to owner-gated zones the owner did not ask for. Those go to the owner as a
   decision list.
4. **Distribute.** Offload first (owner 11-30): any lane step that is bulk model inference or long compute goes on the GPU queue (LLM jobs) or NPU queue (OpenVINO embeddings, cross-encoders); ChatGPT lanes keep only work that needs a strong model. Queue each "queue: <command>" a lane reports in the same cycle. Every live lane (A and B) keeps **at least 3 unblocked tasks**. Write follow-ups from findings, move tasks
   between lanes, and write or update task files (status, order, `updated`) and regenerate the board (`python -I tools/chatgpt/tasks.py board`; `--check` must pass before every push). Keep the lane rules (only Lane A runs Gradle, `adb` or the
   emulator).
5. **Package**, at most daily and only after an app-code blessing since the last package. A retrieval or answer-path
   change can be blessed on its retrieval gates, but **no package is made** until `CheckedAnswerEvalTest` and the trap
   set show **0 wrong answers** on that head (they need the model and take hours). Queue Lane A
   `release-package-N` (arm64 release build from the integration branch head, smoke test: ZIM search, PDF import, an
   AI answer; APK SHA-256; `kit.py verify`). Claude checks the evidence and records the package in `docs/status.md`
   as *release candidate (R&D sideload, debug key)*. What goes to `main` or onto the phones is the owner's call.
6. **Log** three lines in `monitor-log.md`: time, health (NPU, GPU, lanes A and B), actions (reviewed, blessed, queued,
   needs owner).
