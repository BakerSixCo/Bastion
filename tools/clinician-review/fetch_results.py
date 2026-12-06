"""Fetch the clinicians' ratings from bakersix.com/bastion/card-review/results and summarize them (owner 12-06).

The owner key is read from %USERPROFILE%\\.bastion-review\\keys.json (outside git). Ratings are private reviewer data:
they are written to tools/clinician-review/results/ (gitignored) and must never be committed.

    python -I tools/clinician-review/fetch_results.py
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
keys = json.loads((Path(os.environ.get("USERPROFILE", Path.home())) / ".bastion-review" / "keys.json").read_text())
req = urllib.request.Request("https://bakersix.com/bastion/card-review/results",
                             headers={"Authorization": "Bearer " + keys["owner"], "User-Agent": "bastion-review-fetch"})
with urllib.request.urlopen(req, timeout=30) as r:
    data = json.load(r)

out = HERE / "results"
out.mkdir(exist_ok=True)
stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
(out / f"ratings-{stamp}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

cards = {c["id"]: c for c in json.loads((HERE / "cards.json").read_text(encoding="utf-8"))}
total = sum(len(c["answer"]) + len(c.get("warnings", [])) for c in cards.values())
for rv in data["ratings"]:
    if rv["label"] == "test":        # the live smoke-test key's row
        continue
    who = rv.get("reviewer", {})
    rated, counts, done, stale = 0, {}, 0, 0
    for cid, rc in rv.get("cards", {}).items():
        c = cards.get(cid)
        if not c:
            continue
        if rc.get("hash") and rc["hash"] != c["hash"]:
            stale += 1
        n = len(c["answer"]) + len(c.get("warnings", []))
        got = [v.get("r") for v in rc.get("lines", {}).values() if v.get("r")]
        rated += len(got)
        for g in got:
            counts[g] = counts.get(g, 0) + 1
        done += len(got) == n and bool(rc.get("verdict"))
    print(f"{rv['label']}: {who.get('role') or 'role not given'}, {who.get('years') or '?'} years; last sent {rv['received']}; "
          f"{done}/{len(cards)} cards done, {rated}/{total} lines rated {counts}; {stale} cards rated on older text")
print("history:", data.get("history"))
print("saved:", out / f"ratings-{stamp}.json", file=sys.stderr)
