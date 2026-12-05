"""Idle loop for a ChatGPT lane session: wait until Claude changes the lane's queue, checking hourly at most.

Owner rule (2026-11-28): every worker runs a continuous loop; "if idle, hourly check" on its queue. A session that
has finished every task its queue gives it runs this instead of ending its turn:

    python -I tools/chatgpt/idle_wait.py                   # waits up to 60 min; the worktree folder sets the lane
    python -I tools/chatgpt/idle_wait.py --minutes 10      # if your shell kills long commands, use this and repeat

It fetches origin every --every minutes (default 10) and compares the lane's queue file on the integration branch
with the copy it saw last time (kept in this worktree's git folder, so each worktree has its own). Since 12-05 it also
watches the lane's task files (docs/chatgpt-tasks/tasks/). Exit codes:
  0  NEW WORK  the queue or a task changed (or this is the first check): run checkin.py and start its NEXT task
  3  STILL IDLE  nothing changed within --minutes: run this again (that is the hourly check)
  2  error (fetch failed, unknown lane): report it and run this again
  4  RETIRED  the lane's queue STATUS line retires it: commit any uncommitted work with a short report, then stop
Read-only: it never pulls, merges or changes the working tree.
"""
import argparse
import hashlib
import pathlib
import subprocess
import sys
import time
import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import checkin  # noqa: E402

BRANCH = "origin/claude/hello-e9r4rq"
LANES = {c: f"docs/chatgpt-tasks/lane-{c.lower()}-queue.md" for c in "ABCDE"}
SHARED = ["docs/chatgpt-tasks/QUEUE.md", "docs/chatgpt-tasks/kit-gapfill-queue.md"]
WORKTREE_LANES = {"bastion-chatgpt": "A", "bastion-chatgpt2": "B", "bastion-chatgpt3": "C", "bastion-chatgpt4": "D",
                  "bastion-chatgpt5": "E"}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def snapshot(lane):
    """Hash of the lane queue plus the shared board files, as they are on origin."""
    h = hashlib.sha256()
    for path in [LANES[lane], *SHARED]:
        r = git("show", f"{BRANCH}:{path}")
        h.update(path.encode() + b"\0" + (r.stdout.encode("utf-8") if r.returncode == 0 else b"<missing>") + b"\0")
    try:   # the lane's task files and the Now note (docs/chatgpt-tasks/tasks/, since 12-05)
        import tasks
        h.update(tasks.lane_fingerprint(lane).encode("utf-8"))
    except Exception as e:
        print(f"{stamp()} (task files unreadable: {type(e).__name__}; watching the queue file only)")
    return h.hexdigest()


def stamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("lane", nargs="?", help="A-E; optional: the worktree folder decides it")
    ap.add_argument("--minutes", type=int, default=60, help="give up and report STILL IDLE after this long")
    ap.add_argument("--every", type=int, default=10, help="minutes between fetches")
    a = ap.parse_args()
    # The worktree decides the lane (a pasted prompt once carried the wrong letter into Session 2).
    folder = pathlib.Path(git("rev-parse", "--show-toplevel").stdout.strip()).name.lower()
    own = WORKTREE_LANES.get(folder)
    lane = (a.lane or own or "").upper()
    if lane not in LANES:
        print(f"unknown lane {a.lane!r} in {folder!r}: use A-E")
        return 2
    if own and lane != own:
        print(f"this worktree ({folder}) is Lane {own}, not Lane {lane}: run idle_wait.py with no letter. "
              f"Your queue is {LANES[own]}")
        return 2
    seen_file = pathlib.Path(git("rev-parse", "--git-path", f"bastion-idle-{lane}.sha").stdout.strip())
    last = seen_file.read_text().strip() if seen_file.exists() else ""
    deadline = time.monotonic() + a.minutes * 60
    while True:
        f = git("fetch", "-q", "origin")
        if f.returncode != 0:
            print(f"{stamp()} fetch failed: {f.stderr.strip()[:300]}")
            return 2
        status, retired = checkin.lane_status(lane)
        if retired:
            checkin.record("retired")
            print(f"{stamp()} {status}")
            print(checkin.RETIRED_NOTE)
            return 4
        cur = snapshot(lane)
        checkin.record("idle-wait")   # heartbeat Claude reads (bastion-checkin.json)
        if cur != last:
            seen_file.write_text(cur)
            why = "first check" if not last else "the queue or board changed"
            print(f"{stamp()} NEW WORK ({why}): run checkin.py and start its NEXT task")
            return 0
        if time.monotonic() >= deadline:
            print(f"{stamp()} STILL IDLE after {a.minutes} min: run idle_wait.py {lane} again")
            return 3
        time.sleep(min(a.every * 60, max(1, deadline - time.monotonic())))


if __name__ == "__main__":
    sys.exit(main())
