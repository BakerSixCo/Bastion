"""Check-in for a ChatGPT lane session: fetch, record a heartbeat Claude can verify, print the lane's orders.

    python -I C:/Users/ccie5/StudioProjects/Bastion/tools/chatgpt/checkin.py                 # on start
    python -I C:/Users/ccie5/StudioProjects/Bastion/tools/chatgpt/checkin.py --task kit-7    # when a task starts
    python -I C:/Users/ccie5/StudioProjects/Bastion/tools/chatgpt/checkin.py --task kit-7 --done

Run it from your worktree: the folder sets the lane (Bastion-chatgpt = A ... Bastion-chatgpt5 = E). It writes
bastion-checkin.json in the worktree's own git folder (time, lane, branch, task, state, origin head) and prints an ACK
line to quote in your reply, then your task list from origin (docs/chatgpt-tasks/tasks/, via tasks.py): each task's
progress and your NEXT task. Before the task files existed it printed the queue's STATUS and ORDER NOW lines; it still
does if they are missing. Read-only on the working tree.
Exit 4 = your lane is RETIRED (its queue's STATUS line says so): commit any uncommitted work with a short report,
then stop; do not run idle_wait.py.
"""
import argparse
import datetime
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))   # -I leaves the script's folder off sys.path

BRANCH = "origin/claude/hello-e9r4rq"
WORKTREE_LANES = {"bastion-chatgpt": "A", "bastion-chatgpt2": "B", "bastion-chatgpt3": "C", "bastion-chatgpt4": "D",
                  "bastion-chatgpt5": "E"}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def record(state, task=None):
    """Write the heartbeat; returns (lane, ack line) or (None, error)."""
    folder = pathlib.Path(git("rev-parse", "--show-toplevel").stdout.strip()).name.lower()
    lane = WORKTREE_LANES.get(folder)
    if not lane:
        return None, f"not a lane worktree ({folder!r}): run this from Bastion-chatgpt .. Bastion-chatgpt5"
    head = git("rev-parse", "--short", BRANCH).stdout.strip()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    beat = {"time": now, "lane": lane, "worktree": folder, "branch": git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip(),
            "task": task, "state": state, "origin_head": head}
    path = pathlib.Path(git("rev-parse", "--git-path", "bastion-checkin.json").stdout.strip())
    path.write_text(json.dumps(beat, indent=1), encoding="utf-8")
    return lane, f"ACK lane {lane} {state}{' ' + task if task else ''} at {now}, origin {head}"


def lane_status(lane):
    """The queue's STATUS line on origin (Claude sets it) and whether it retires the lane."""
    queue = git("show", f"{BRANCH}:docs/chatgpt-tasks/lane-{lane.lower()}-queue.md").stdout
    status = next((line for line in queue.splitlines() if line.startswith("**STATUS")), "")
    return status, bool(re.match(r"\*\*STATUS[^*]*RETIRED", status))   # only the bold heading counts


RETIRED_NOTE = ("STOP: this lane is RETIRED. Commit any uncommitted work with a short report, then stop. "
                "Do not start a task and do not run idle_wait.py.")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", help="the task id you are starting (or finished, with --done)")
    ap.add_argument("--done", action="store_true", help="the task is committed")
    a = ap.parse_args()
    f = git("fetch", "-q", "origin")
    if f.returncode != 0:
        print(f"fetch failed: {f.stderr.strip()[:300]}")
        return 2
    folder = pathlib.Path(git("rev-parse", "--show-toplevel").stdout.strip()).name.lower()
    status, retired = lane_status(WORKTREE_LANES[folder]) if folder in WORKTREE_LANES else ("", False)
    # A retired lane's heartbeat says "retired", never "working" (12-01: C, D, E checked in and showed "working").
    state = "retired" if retired else ("done" if a.done else ("working" if a.task else "started"))
    lane, msg = record(state, a.task)
    print(msg)
    if not lane:
        return 2
    if retired:
        print(status)
        print(RETIRED_NOTE)
        return 4
    try:
        import tasks
        report = tasks.lane_report(lane)
    except Exception as e:   # never leave a lane without orders: fall back to the queue file
        report = None
        print(f"(task files unreadable: {type(e).__name__}: {e}; showing the old queue)")
    if report:
        print(report)
        return 0
    queue = git("show", f"{BRANCH}:docs/chatgpt-tasks/lane-{lane.lower()}-queue.md").stdout
    order = next((line for line in queue.splitlines() if line.startswith("**ORDER NOW")), "(no ORDER NOW line)")
    print(f"Your queue: git show {BRANCH}:docs/chatgpt-tasks/lane-{lane.lower()}-queue.md")
    if status:
        print(status)   # newest instruction first; it overrides the ORDER NOW line where they differ
    print(order)
    return 0


if __name__ == "__main__":
    sys.exit(main())
