# Claude's monitor cycle (owner directive 2026-11-28)

Owner: *"Make sure we have continuous loops for each worker with an 'if idle, hourly check' on the queue, and Claude
should be actively monitoring, tracking and distributing work, and ultimately package and bless."*

Every worker runs a loop. **Claude runs this cycle at least hourly** (self-paced: about every 30 min while lanes are
reporting, 60 min when quiet) and logs each cycle in `monitor-log.md`. The log plus the board (`QUEUE.md`) are the
handoff: any Claude session (Fable returns about 2026-11-30 03:00) can pick up from them.

| Worker | Loop | Idle behaviour |
|---|---|---|
| NPU | `tools/npu/run_queue.py` (background) | re-reads `tools/npu/queue.json` hourly (`--idle-poll`, default 3600 s) |
| GPU | `run_queue.py --queue tools/gpu/queue.json` (background) | same, on the GPU queue |
| Sessions 1–2 (lanes A and B; C, D, E retired 11-30) | standing order in each `lane-X-queue.md` | `python -I C:/Users/owner/StudioProjects/Bastion/tools/chatgpt/idle_wait.py` run from the worktree (the folder sets the lane): fetches every 10 min, returns on a queue change or after 60 min, then runs again |
| Claude | this cycle | at least hourly |

**Two ChatGPT channels only (owner 11-30 22:20: ChatGPT hit its 5-hour limit): Lane A (Android) and Lane B (all PC work, including Lane C's).** Lanes C, D and E are retired; the round-three key stays in Lane C's worktree Git metadata until Claude releases it, and each future planted-error round uses a fresh one-off session there. **Lanes D and E are decommissioned (owner 11-30 22:00, to save tokens).** Do not refill them, send them work,
or report them as stalled; their heartbeats are expected to stop. Their remaining duties: round-three local reviews
and scoring run by Claude on the GPU queue with Lane D's committed runner and scorer; kit batches audited by Claude;
the card factory paused until the planted-error test qualifies, then assigned to a live lane (or the owner restarts
Session 5). Lanes A and B keep the 3-task minimum.

## Each cycle

1. **Health.**
   - NPU and GPU: `run_queue.py --status` for both queues. If a runner is dead while approved work is pending,
     restart it in the background. Keep **at least 24 h** of approved work on each. Add jobs only in categories the
     owner has approved (search-index aids, drafting aids, evals); anything that downloads or installs needs the owner.
   - Lanes: `git branch --sort=-committerdate --format="%(committerdate:relative) %(refname:short)" | grep chatgpt/`,
     plus the branch each worktree has checked out (`git worktree list`). A lane with no commit for 3 h and no report
     is **possibly stalled**: note it on the board and tell the owner (Claude cannot type into a ChatGPT session).
     A lane working off its queue's ORDER NOW is **off-order**: fix the queue and tell the owner.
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
3. **Bless** = merge the lane branch into `claude/hello-e9r4rq` and push, recorded in `QUEUE.md` → *Blessed*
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
   between lanes, and update each lane's ORDER NOW line. Keep the lane rules (only Lane A runs Gradle, `adb` or the
   emulator).
5. **Package**, at most daily and only after an app-code blessing since the last package. A retrieval or answer-path
   change can be blessed on its retrieval gates, but **no package is made** until `CheckedAnswerEvalTest` and the trap
   set show **0 wrong answers** on that head (they need the model and take hours). Queue Lane A
   `release-package-N` (arm64 release build from the integration branch head, smoke test: ZIM search, PDF import, an
   AI answer; APK SHA-256; `kit.py verify`). Claude checks the evidence and records the package in `docs/status.md`
   as *release candidate (R&D sideload, debug key)*. What goes to `main` or onto the phones is the owner's call.
6. **Log** three lines in `monitor-log.md`: time, health (NPU, GPU, lanes A and B), actions (reviewed, blessed, queued,
   needs owner).
