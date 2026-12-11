"""Run ChatGPT lanes headless through the Codex CLI (owner 12-10: "Grant it").

The lanes used to be Codex app sessions only the owner could start. This runner does what a lane session did, one
task at a time, for one lane per process:

  fetch -> NEXT task from the task shelf -> switch the worktree to its branch -> checkin.py --task
  -> `codex exec` in the worktree (workspace-write sandbox, no network, never-approve) -> checkin.py --done

Outside the sandbox (here): fetching, branch switching, heartbeats. Inside it (Codex): the work, tests and commits.
The sandbox runs as the local account CodexSandboxOffline, which has read/run access only to the lanes' tools
(Python, the Docling venv, the Redbook input, the Android SDK, a copy of Gradle's dependency cache; granted with
icacls, listed with the undo command in docs/chatgpt-tasks/MONITOR.md) and write access only to the lane's worktree,
the repository's git folder and, for Lane A, its own Gradle and Android homes under ~/.bastion-lanes.

Stops: a file ~/.bastion-lanes/STOP (all lanes) or STOP-<lane>; a task that ends without a committed report is tried
once more with "continue", then the lane stops (no allowance spent on a loop). With no open task it polls every
10 min, spending nothing.

Usage: python -I tools/chatgpt/lane_run.py A [--once] [--effort high]
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tasks  # noqa: E402

HOME = pathlib.Path.home()
REPO = HERE.parents[1]
LANES_HOME = HOME / ".bastion-lanes"
LOGS = LANES_HOME / "logs"
FOLDERS = {"A": "Bastion-chatgpt", "B": "Bastion-chatgpt2", "C": "Bastion-chatgpt3", "D": "Bastion-chatgpt4"}
PYTHON = pathlib.Path(sys.base_prefix)
SDK = HOME / "AppData" / "Local" / "Android" / "Sdk"
IDLE_POLL = 600
RUN_LIMIT = 4 * 3600


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def log(lane, text):
    stamp = datetime.datetime.now().strftime("%m-%d %H:%M")
    line = f"{stamp} {lane} {text}"
    print(line, flush=True)
    with open(LOGS / f"lane-{lane}.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def codex_exe():
    out = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-AppxPackage OpenAI.Codex).InstallLocation"],
                         capture_output=True, text=True).stdout.strip()
    exe = pathlib.Path(out) / "app" / "resources" / "codex.exe"
    if not exe.exists():
        sys.exit("codex.exe not found: is the Codex app installed?")
    return exe


def next_task(lane, wt):
    """The lane's NEXT task as checkin.py computes it, or None."""
    files = tasks.load_ref(tasks.BRANCH, wt)
    shelf, _ = tasks.tasks_from(files)
    opened, _, _ = tasks.lane_tasks(shelf, lane)
    for meta, _, _ in opened:
        state, _ = tasks.progress(meta, wt)
        if state != "committed":
            return meta, state
    return None, None


def switch(meta, wt):
    """Put the worktree on the task's branch; False if it has uncommitted work (left for Claude to look at)."""
    if git("status", "--porcelain", cwd=wt).stdout.strip():
        return False
    branch = meta["branch"]
    if git("rev-parse", "--verify", "-q", f"refs/heads/{branch}", cwd=wt).returncode == 0:
        r = git("checkout", "-q", branch, cwd=wt)
    else:
        r = git("checkout", "-q", "-b", branch, meta.get("base") or tasks.BRANCH, cwd=wt)
    return r.returncode == 0


def scratch(lane):
    """The lane's own temp folder: the sandbox account cannot write the user's TEMP (Gradle's generated catalog
    classes failed there, 12-10). Passed to codex with --add-dir, which grants the sandbox write access."""
    path = LANES_HOME / f"tmp-{lane}"
    path.mkdir(parents=True, exist_ok=True)
    return path


def env_for(lane):
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join([str(PYTHON), str(PYTHON / "Scripts"), env.get("PATH", "")])
    env["PYTHONUTF8"] = "1"
    env["TEMP"] = env["TMP"] = str(scratch(lane))
    if lane == "A":
        # gradle-A/gradle.properties sets kotlin.compiler.execution.strategy=in-process: the Kotlin daemon's
        # folder under LOCALAPPDATA is not writable by the sandbox account (12-10).
        env.update(GRADLE_USER_HOME=str(LANES_HOME / "gradle-A"), GRADLE_RO_DEP_CACHE=str(LANES_HOME / "ro-cache"),
                   ANDROID_USER_HOME=str(LANES_HOME / "android-A"), ANDROID_HOME=str(SDK), ANDROID_SDK_ROOT=str(SDK))
    return env


def prompt(lane, meta, state, again):
    tid, branch = meta["id"], meta["branch"]
    tools = (f"Python: `python -I` (3.12, standard library). For bs4, markdown-it or Docling use the read-only venv "
             f"`{REPO / 'tools' / '.venv-docling' / 'Scripts' / 'python.exe'}` with -I. You cannot install packages.")
    if lane == "A":
        tools += (" Gradle runs offline: from android/ run `.\\gradlew.bat :app:testDebugUnitTest` and "
                  "`.\\gradlew.bat :app:lintDebug` (JAVA_HOME, the SDK and a read-only dependency cache are set). "
                  "A dependency that is not already cached cannot be added: say so in the report. There is no "
                  "emulator or adb in this sandbox: name the emulator checks you could not run; Claude runs them. "
                  "PodLiveSimTest needs the simulated radio over localhost, which the sandbox blocks: it fails here "
                  "with an IOException; report it as not runnable in the sandbox and do not change it. A full "
                  "`testDebugUnitTest` takes about 10 minutes here; run single classes with --tests while you work.")
    lead = ("Continue the task you started: the previous run ended without a committed report. "
            if again else "")
    return (f"{lead}You are BASTION's Lane {lane}, a ChatGPT engineer working beside Claude, run headless by "
            f"Claude's lane runner. Read AGENTS.md and CLAUDE.md in this folder first; they apply in full. "
            f"Your task is {tid} ({state}). Its spec: `git show {tasks.BRANCH}:{tasks.TASKS}/{tid}.md`. "
            f"This worktree is already fetched and on branch {branch}: do not fetch, push, merge, switch branches, "
            f"or run checkin.py or idle_wait.py (the runner does those). The sandbox has no network and you can "
            f"write only inside this worktree and $env:TEMP. {tools} "
            f"Git: read commands work, but the sandbox cannot write this worktree's git folder, so do not run git "
            f"add, commit, stash, reset or checkout, and do not work around it: when you stop, the runner commits "
            f"every change in the worktree (git add -A) with the message you write to $env:TEMP\\COMMIT_MSG "
            f"(first line a one-line summary). Never write your user name or an absolute path under the user folder "
            f"into a file; write $HOME instead. "
            f"Do exactly what the spec says. Finish: run its tests and write docs/chatgpt-tasks/{tid}-report.md "
            f"(every result labelled: tested how, or not tested). If the task cannot be done, write a report saying "
            f"why. Do this one task only, then stop.")


def run_codex(exe, lane, meta, state, wt, effort, again):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    base = LOGS / f"{lane}-{meta['id']}-{stamp}"
    cmd = [str(exe), "exec", "--sandbox", "workspace-write", "--add-dir", str(REPO / ".git"),
           "--add-dir", str(scratch(lane)), "-C", str(wt),
           "-c", 'approval_policy="never"', "-c", f'model_reasoning_effort="{effort}"',
           "-c", 'shell_environment_policy.inherit="all"', "-o", str(base) + ".last.md"]
    if lane == "A":
        cmd[4:4] = ["--add-dir", str(LANES_HOME / "gradle-A"), "--add-dir", str(LANES_HOME / "android-A")]
    cmd.append(prompt(lane, meta, state, again))
    with open(str(base) + ".log", "w", encoding="utf-8") as out:
        try:
            r = subprocess.run(cmd, cwd=wt, env=env_for(lane), stdout=out, stderr=subprocess.STDOUT,
                               timeout=RUN_LIMIT)
            rc = r.returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
    return rc, usage_limit_reset(pathlib.Path(str(base) + ".log"))


LIMIT_TEXT = "hit your usage limit"
LIMIT_AT = re.compile(r"try again at (\d{1,2}):(\d{2})\s*([AP]M)", re.I)


def usage_limit_reset(run_log, now=None):
    """When a run ended on the ChatGPT plan's usage limit (12-10: wipe-3 stopped mid-task on it), the time to try
    again: the plan's own "try again at 7:29 PM", or an hour from now if it gives none. None if no limit was hit."""
    try:
        text = run_log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    if LIMIT_TEXT not in text:
        return None
    now = now or datetime.datetime.now()
    m = LIMIT_AT.search(text)
    if not m:
        return now + datetime.timedelta(hours=1)
    hour = int(m.group(1)) % 12 + (12 if m.group(3).upper() == "PM" else 0)
    at = now.replace(hour=hour, minute=int(m.group(2)), second=0, microsecond=0)
    return at if at > now else at + datetime.timedelta(days=1)


def wait_for_reset(lane, at):
    """Sleep until the plan's limit resets (plus two minutes), waking each minute to honour the STOP files."""
    log(lane, f"usage limit: waiting until {at:%m-%d %H:%M}")
    while datetime.datetime.now() < at + datetime.timedelta(minutes=2):
        if stopped(lane):
            return
        time.sleep(60)


def commit_lane_work(lane, meta, wt):
    """Commit what Codex left in the worktree (the sandbox cannot write the worktree's git folder, tested 12-10).
    Returns the commit's short hash, or None when nothing changed."""
    if not git("status", "--porcelain", cwd=wt).stdout.strip():
        return None
    msg_file = scratch(lane) / "COMMIT_MSG"
    message = msg_file.read_text(encoding="utf-8", errors="replace").strip() if msg_file.exists() else ""
    if not message:
        message = f"{meta['id']}: work from Lane {lane} (no commit message written)"
    message += f"\n\nLane {lane} via Codex CLI (tools/chatgpt/lane_run.py); committed by the runner."
    git("add", "-A", cwd=wt)
    r = subprocess.run(["git", "commit", "-q", "-F", "-"], cwd=wt, input=message, capture_output=True, text=True,
                       encoding="utf-8")
    if msg_file.exists():
        msg_file.unlink()
    if r.returncode != 0:
        log(lane, f"{meta['id']}: commit failed: {(r.stderr or r.stdout).strip()[:200]}")
        return None
    return git("rev-parse", "--short", "HEAD", cwd=wt).stdout.strip()


def checkin(wt, *args):
    return subprocess.run([sys.executable, "-I", str(HERE / "checkin.py"), *args], cwd=wt, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def stopped(lane):
    return (LANES_HOME / "STOP").exists() or (LANES_HOME / f"STOP-{lane}").exists()


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("lane", choices=sorted(FOLDERS))
    ap.add_argument("--once", action="store_true", help="one task, then exit")
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh"])
    a = ap.parse_args(argv)
    LOGS.mkdir(parents=True, exist_ok=True)
    lane, wt = a.lane, HOME / "StudioProjects" / FOLDERS[a.lane]
    exe = codex_exe()
    log(lane, f"runner started ({wt.name}, effort {a.effort})")
    while not stopped(lane):
        if git("fetch", "-q", "origin", cwd=wt).returncode != 0:
            log(lane, "fetch failed; retrying in 10 min")
            time.sleep(IDLE_POLL)
            continue
        meta, state = next_task(lane, wt)
        if meta is None:
            checkin(wt)   # heartbeat: started/idle
            if a.once:
                break
            time.sleep(IDLE_POLL)
            continue
        if not switch(meta, wt):
            log(lane, f"STOP: worktree has uncommitted work or {meta['branch']} would not check out")
            break
        checkin(wt, "--task", meta["id"])
        done = False
        runs, again = 0, False
        # Two counted runs per task; a run cut short by the plan's usage limit is not counted: wait, then continue.
        while runs < 2:
            log(lane, f"{meta['id']}: codex run {runs + 1}{' (continue)' if again else ''} ({state})")
            rc, limit = run_codex(exe, lane, meta, state, wt, a.effort, again)
            made = commit_lane_work(lane, meta, wt)
            after, _ = tasks.progress(meta, wt)
            log(lane, f"{meta['id']}: codex exit {rc}; commit {made or 'none'}; branch: {after}")
            if after == "committed":
                done = True
                break
            if stopped(lane):
                break
            again = True
            if limit:
                wait_for_reset(lane, limit)
                continue
            runs += 1
        if not done:
            log(lane, f"STOP: {meta['id']} has no committed report after two runs; Claude looks at it")
            break
        checkin(wt, "--task", meta["id"], "--done")
        if a.once:
            break
    log(lane, "runner stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
