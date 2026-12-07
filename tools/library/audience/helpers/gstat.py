"""Status of every file in the phone-plan group of the given packet documents (or groups matching a file pattern):
register value, compare decision (agreed value / adjudicate / pending), adjudicated value."""
import json, re, sys
from pathlib import Path
M = Path(__import__("os").environ.get("BASTION_DATA") or Path(__file__).resolve().parents[4])  # checkout with tools/kit + out/
W = Path(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8")
OUT = M / "tools/library/out/audience"
plan = json.loads((M / "tools/kit/phone-plan.json").read_text(encoding="utf-8"))["items"]
by_sha = {i["sha256"]: i for i in plan if i.get("sha256")}
E = json.loads((W / "tools/kit/sources.json").read_text(encoding="utf-8"))["entries"]
pk = json.loads((OUT / "packets.json").read_text(encoding="utf-8"))["docs"]
rows = json.loads((OUT / "compare.json").read_text(encoding="utf-8"))["rows"]
adj = {}
for line in (OUT / "adjudicated.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        adj[r["doc"]] = r
key_of = {d["sha256"]: k for k, d in pk.items()}
for arg in sys.argv[2:]:
    if arg in pk:
        gid = (by_sha.get(pk[arg]["sha256"]) or {}).get("id")
        members = [e for e in E if (by_sha.get(e["sha256"]) or {}).get("id") == gid]
    else:
        gid = arg
        members = [e for e in E if re.search(arg, e["file"], re.I)]
    print(f"== {gid}: {len(members)} files")
    for e in members:
        k = key_of.get(e["sha256"], "-----")
        row = rows.get(k, {})
        how = row.get("how", "pending" if k in pk else "")
        if how == "agreed":
            how = f"agreed:{row['audience']} p{row['page']} {row['quote'][:60]!r}"
        a = adj.get(k)
        a = f"ADJ:{a['audience']}" + (f" via {a['file'][-40:]}" if a.get("file") else "") if a else ""
        print(f"   {k} reg={e.get('audience')} {how} {a} | {e['file'][-70:]}")
