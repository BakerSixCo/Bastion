"""For adjudication: register-coded siblings (same phone-plan catalog id) of the given packet documents."""
import json, sys
from collections import defaultdict
from pathlib import Path
M = Path(__import__("os").environ.get("BASTION_DATA") or Path(__file__).resolve().parents[4])  # checkout with tools/kit + out/
W = Path(sys.argv[1])
plan = json.loads((M / "tools/kit/phone-plan.json").read_text(encoding="utf-8"))["items"]
by_sha = {i["sha256"]: i for i in plan if i.get("sha256")}
E = json.loads((W / "tools/kit/sources.json").read_text(encoding="utf-8"))["entries"]
ev = {d["sha256"]: d for d in json.loads((W / "docs/kb-research/library/register-evidence.json").read_text(encoding="utf-8"))["documents"]}
pk = json.loads((M / "tools/library/out/audience/packets.json").read_text(encoding="utf-8"))["docs"]
groups = defaultdict(list)
for e in E:
    i = by_sha.get(e["sha256"])
    if i and i.get("id"):
        groups[i["id"]].append(e)
for key in sys.argv[2:]:
    d = pk[key]
    i = by_sha.get(d["sha256"])
    gid = (i or {}).get("id")
    sib = [e for e in groups.get(gid, []) if e.get("audience")]
    print(f"{key} group {gid}: {len(groups.get(gid, []))} files, coded siblings {len(sib)}")
    for e in sib[:3]:
        q = ((ev.get(e["sha256"]) or {}).get("audience") or {})
        print(f"   {e['audience']} | {e['file']} | p{q.get('page')} {str(q.get('quote'))[:140]}")
