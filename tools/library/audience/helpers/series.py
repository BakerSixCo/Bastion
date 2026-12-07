"""Series rule at adjudication: every packet document of one publication (a phone-plan group id, or a file regex) that
is sent to adjudication, or was adjudicated unknown, takes the publication's own front-matter evidence from a sibling
file. Agreed documents are left as they are (listed when their value differs). Pending documents are listed.
Usage: series.py WORKTREE GROUP_OR_REGEX VALUE PAGE QUOTE EVIDENCE_FILE NOTE [--dry]"""
import json, os, re, sys
from pathlib import Path
M = Path(__import__("os").environ.get("BASTION_DATA") or Path(__file__).resolve().parents[4])  # checkout with tools/kit + out/
W = Path(sys.argv[1])
os.environ["BASTION_DATA"] = str(M)
sys.path.insert(0, str(W / "tools" / "library" / "audience"))
import audience as au
sys.stdout.reconfigure(encoding="utf-8")
group, value, page, quote, evidence, note = sys.argv[2:8]
dry = "--dry" in sys.argv
data = au.load_packets()
rows = json.loads((au.OUT / "compare.json").read_text(encoding="utf-8"))["rows"]
plan = json.loads(au.PLAN.read_text(encoding="utf-8"))["items"]
gid_of = {i["sha256"]: i.get("id") for i in plan if i.get("sha256")}
adj = au.adjudications(data)
src = au.sibling_path(data, evidence)
assert src, f"evidence file not found: {evidence}"
members = [k for k, d in sorted(data["docs"].items())
           if gid_of.get(d["sha256"]) == group or (not re.fullmatch(r"[A-Z]+\d+|RC-[\w-]+", group)
                                                    and re.search(group, d["file"], re.I))]
apply, lines = [], []
for k in members:
    doc = data["docs"][k]
    if doc["file"] == evidence:
        continue
    r, a = rows.get(k), adj.get(k)
    if doc["calibration"]:
        print(f"  {k} calibration, left | {doc['file'][-60:]}")
    elif r is None:
        print(f"  {k} PENDING (a coder not finished) | {doc['file'][-60:]}")
    elif r["how"] == "agreed":
        flag = "" if r["audience"] == value else "   <-- differs from the series value"
        print(f"  {k} agreed {r['audience']}{flag} | {doc['file'][-60:]}")
    elif a and a["audience"] != "unknown":
        print(f"  {k} adjudicated {a['audience']} from its own pages, left | {doc['file'][-60:]}")
    else:
        text = au.verify(doc, quote, int(page), src)
        assert text, "quote not on the evidence page"
        apply.append(k)
        lines.append(json.dumps({"doc": k, "audience": value, "quote": quote, "page": int(page), "file": evidence,
                                 "note": note}, ensure_ascii=False))
        print(f"  {k} -> {value} (series){' replaces unknown' if a else ''} | {doc['file'][-60:]}")
print(f"{len(apply)} to write")
if apply and not dry:
    path = au.OUT / "adjudicated.jsonl"
    old = [x for x in path.read_text(encoding="utf-8").splitlines() if x.strip() and json.loads(x)["doc"] not in apply]
    path.write_text("".join(x + "\n" for x in old + lines), encoding="utf-8")
    print("written")
