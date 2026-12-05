"""Lane tasks: one file per task, a generated board, and each lane's next task (Claude 12-05).

A task is `docs/chatgpt-tasks/tasks/<id>.md`: a small front matter block, then the spec.

    ---
    id: mesh-auth-1-fix
    lane: A
    status: fix              # ready | fix | blocked | parked | done
    order: 1                 # ready and fix tasks run in this order within the lane
    branch: chatgpt/mesh-auth-1
    updated: 2026-12-04 23:50   # when Claude last asked for new work on it (local time)
    needs: ...               # blocked only: what it waits for
    ---
    # mesh-auth-1-fix: ...

Claude owns these files (status, order, spec); lanes only read them. Live progress is not stored: it is read from the
lane's branch. A branch whose newest commit is newer than `updated`, is not WIP, and holds the task's report
(`docs/chatgpt-tasks/<id>-report.md`, committed last) is "committed, waiting for review"; a lane skips it and takes
the next task. A newer commit without the report is still in progress (12-05: a required early commit, a seed
committed before a draw, made a lane think its task was done). `docs/chatgpt-tasks/BOARD.md` is generated from the task files.

    python -I tools/chatgpt/tasks.py board            # rewrite BOARD.md from the task files (Claude)
    python -I tools/chatgpt/tasks.py board --check    # exit 1 if a task file is invalid or BOARD.md is stale
    python -I tools/chatgpt/tasks.py list A           # lane A's list with live progress (any worktree)
Standard library only.
"""
import datetime
import pathlib
import re
import subprocess
import sys

BRANCH = "origin/claude/hello-e9r4rq"
TASKS = "docs/chatgpt-tasks/tasks"
BOARD = "docs/chatgpt-tasks/BOARD.md"
README = f"{TASKS}/README.md"
LANES = "ABCDE"
STATUSES = ("ready", "fix", "blocked", "parked", "done")
OPEN = ("fix", "ready")
REQUIRED = ("id", "lane", "status", "branch", "updated")
ROOT = pathlib.Path(__file__).resolve().parents[2]


def git(*args, cwd=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)


def parse(text):
    """(meta, body) from a task file; meta values are strings, '' when absent."""
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text
    meta, i = {}, 1
    while i < len(lines) and lines[i].strip() != "---":
        m = re.match(r"([a-z_]+):\s*(.*?)\s*(?:#.*)?$", lines[i])
        if m:
            meta[m.group(1)] = m.group(2)
        i += 1
    return meta, "\n".join(lines[i + 1:]).lstrip("\n")


def title(body):
    return next((ln[2:].strip() for ln in body.splitlines() if ln.startswith("# ")), "")


def when(stamp):
    """Local 'YYYY-MM-DD HH:MM' to epoch seconds; None if malformed."""
    try:
        return datetime.datetime.strptime(stamp, "%Y-%m-%d %H:%M").timestamp()
    except ValueError:
        return None


def load_dir(folder):
    """Task files from a folder: [(name, text)]."""
    folder = pathlib.Path(folder)
    return [(p.name, p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.md")) if p.name != "README.md"]


def load_ref(ref=BRANCH, cwd=None):
    """Task files as they are on a git ref: [(name, text)]; [] if the folder does not exist there."""
    r = git("ls-tree", "--name-only", f"{ref}:{TASKS}", cwd=cwd)
    if r.returncode != 0:
        return []
    names = [n for n in r.stdout.split() if n.endswith(".md") and n != "README.md"]
    return [(n, git("show", f"{ref}:{TASKS}/{n}", cwd=cwd).stdout) for n in sorted(names)]


def now_note(text):
    """The '## Now' section of the shelf README (the current priority and budget note)."""
    m = re.search(r"^## Now\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return " ".join(m.group(1).split()) if m else ""


def tasks_from(files):
    """[(meta, body, name)] plus a list of problems."""
    out, problems = [], []
    for name, text in files:
        meta, body = parse(text)
        out.append((meta, body, name))
        stem = name[:-3]
        for k in REQUIRED:
            if not meta.get(k):
                problems.append(f"{name}: missing {k}")
        if meta.get("id") and meta["id"] != stem:
            problems.append(f"{name}: id {meta['id']!r} differs from the file name")
        if meta.get("lane") and meta["lane"] not in LANES:
            problems.append(f"{name}: lane {meta['lane']!r} is not one of {LANES}")
        if meta.get("status") and meta["status"] not in STATUSES:
            problems.append(f"{name}: status {meta['status']!r} is not one of {', '.join(STATUSES)}")
        if meta.get("status") in OPEN and not meta.get("order", "").isdigit():
            problems.append(f"{name}: a {meta['status']} task needs a whole-number order")
        if meta.get("status") == "blocked" and not meta.get("needs"):
            problems.append(f"{name}: a blocked task says what it needs")
        if meta.get("updated") and when(meta["updated"]) is None:
            problems.append(f"{name}: updated {meta['updated']!r} is not 'YYYY-MM-DD HH:MM'")
        if not title(body).startswith(stem):
            problems.append(f"{name}: the first heading must start with the task id")
    seen = {}
    for meta, _, name in out:
        if meta.get("status") in OPEN and meta.get("order", "").isdigit():
            key = (meta.get("lane"), int(meta["order"]))
            if key in seen:
                problems.append(f"{name}: order {key[1]} is also used by {seen[key]} in lane {key[0]}")
            seen[key] = name
    return out, problems


def lane_tasks(tasks, lane):
    """(open in order, blocked, parked) for one lane."""
    mine = [t for t in tasks if t[0].get("lane") == lane]
    opened = sorted((t for t in mine if t[0].get("status") in OPEN), key=lambda t: int(t[0]["order"]))
    return (opened, [t for t in mine if t[0].get("status") == "blocked"],
            [t for t in mine if t[0].get("status") == "parked"])


def judge(tip_time, tip_subject, tip_on_origin, updated, has_report=True):
    """Progress of a task from its branch: 'to do', 'in progress (...)' or 'committed' (only with its report)."""
    if tip_time is None or tip_on_origin:
        return "to do"
    if tip_subject.startswith("WIP"):
        return "in progress (WIP commit)"
    if updated is not None and tip_time > updated:
        return "committed" if has_report else "in progress (commits, no report yet): continue it"
    return "to do"


def progress(meta, cwd=None, ref=BRANCH):
    branch = meta.get("branch", "")
    r = git("log", "-1", "--format=%at%x00%s", f"refs/heads/{branch}", "--", cwd=cwd)
    if r.returncode != 0 or not r.stdout.strip():
        return judge(None, "", False, None), None
    at, _, subject = r.stdout.strip().partition("\0")
    on_origin = git("merge-base", "--is-ancestor", f"refs/heads/{branch}", ref, cwd=cwd).returncode == 0
    stamp = datetime.datetime.fromtimestamp(int(at)).strftime("%m-%d %H:%M")
    report = f"refs/heads/{branch}:docs/chatgpt-tasks/{meta.get('id', '')}-report.md"
    has_report = git("cat-file", "-e", report, cwd=cwd).returncode == 0
    return judge(int(at), subject, on_origin, when(meta.get("updated", "")), has_report), stamp


def board(tasks, note):
    lines = ["# Lane board", "",
             f"Generated from `{TASKS}/` by `python -I tools/chatgpt/tasks.py board`: do not edit. Each lane runs its",
             "open tasks top to bottom; `checkin.py` prints the lane's list with live progress and its NEXT task.", ""]
    if note:
        lines += [f"**Now:** {note}", ""]
    for lane in LANES:
        opened, blocked, parked = lane_tasks(tasks, lane)
        if not (opened or blocked or parked):
            continue
        lines += [f"## Lane {lane}", ""]
        if opened:
            lines += ["| # | Task | Status | Branch |", "|---|---|---|---|"]
            for meta, body, name in opened:
                lines.append(f"| {meta['order']} | [{title(body)}](tasks/{name}) | {meta['status']} | `{meta['branch']}` |")
            lines.append("")
        for label, group in (("Blocked", blocked), ("Parked", parked)):
            for meta, body, name in group:
                why = f": needs {meta['needs']}" if meta.get("needs") else ""
                lines.append(f"- {label}: [{meta['id']}](tasks/{name}){why}")
        if blocked or parked:
            lines.append("")
    done = sum(1 for t in tasks if t[0].get("status") == "done")
    lines.append(f"Done: {done} task file{'s' if done != 1 else ''} (status `done`).")
    return "\n".join(lines) + "\n"


def lane_report(lane, cwd=None, ref=BRANCH):
    """Text a lane reads at check-in; None when the shelf does not exist on the ref."""
    files = load_ref(ref, cwd)
    if not files:
        return None
    tasks, problems = tasks_from(files)
    note = now_note(git("show", f"{ref}:{README}", cwd=cwd).stdout)
    opened, blocked, parked = lane_tasks(tasks, lane)
    out = [f"Rules: AGENTS.md and CLAUDE.md (git show {ref}:AGENTS.md). Never push or merge."]
    if note:
        out.append(f"Now: {note}")
    out.append(f"Your tasks, in order (spec: git show {ref}:{TASKS}/<id>.md):")
    nxt = None
    for meta, body, _ in opened:
        state, stamp = progress(meta, cwd, ref)
        shown = f"committed {stamp}: waiting for Claude's review, skip it" if state == "committed" else state
        out.append(f"  {meta['order']}. {meta['id']} [{meta['status']}] on {meta['branch']}: {shown}")
        if nxt is None and state != "committed":
            nxt = meta
    for meta, _, _ in blocked:
        out.append(f"  blocked, do not start: {meta['id']} (needs {meta.get('needs')})")
    for meta, _, _ in parked:
        out.append(f"  parked, do not start: {meta['id']}")
    if problems:
        out.append("Board problems (tell Claude in your report): " + "; ".join(problems[:5]))
    if nxt:
        base = nxt.get("base") or ref
        out.append(f"NEXT: {nxt['id']}: git show {ref}:{TASKS}/{nxt['id']}.md "
                   f"(branch {nxt['branch']}; a new branch starts from {base})")
    else:
        out.append("NEXT: none. Run idle_wait.py and repeat it while it says STILL IDLE.")
    return "\n".join(out)


def lane_fingerprint(lane, cwd=None, ref=BRANCH):
    """What idle_wait compares: the lane's task files and the Now note, as they are on the ref."""
    files = load_ref(ref, cwd)
    if not files:
        return ""
    tasks, _ = tasks_from(files)
    mine = sorted(f"{name}\0{text}" for (name, text), (meta, _, _) in zip(files, tasks) if meta.get("lane") == lane)
    return now_note(git("show", f"{ref}:{README}", cwd=cwd).stdout) + "\0" + "\0".join(mine)


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) >= 1 and argv[0] == "board":
        tasks, problems = tasks_from(load_dir(ROOT / TASKS))
        readme = ROOT / README
        text = board(tasks, now_note(readme.read_text(encoding="utf-8") if readme.exists() else ""))
        for p in problems:
            print("PROBLEM", p)
        path = ROOT / BOARD
        if "--check" in argv:
            stale = not path.exists() or path.read_text(encoding="utf-8") != text
            if stale:
                print(f"STALE {BOARD}: run python -I tools/chatgpt/tasks.py board")
            return 1 if problems or stale else 0
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {BOARD}: {len(tasks)} tasks, {len(problems)} problems")
        return 1 if problems else 0
    if len(argv) >= 2 and argv[0] == "list" and argv[1] in LANES:
        print(lane_report(argv[1]) or f"no {TASKS}/ on {BRANCH}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
