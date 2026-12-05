"""Build the review page's data from merged-sources.json and linkcheck.json (kb-research-1).

    python -I tools/kb-research/review_data.py

Writes docs/kb-research/review/sources.json (one array, a record per line, short fields) and summary.json.
Link notes: NGA hosts do not resolve from the PC (checked 2026-12-03, also with 8.8.8.8); nrcs.usda.gov resets
script connections (bot protection) but opens in a browser.
"""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"
OUT = KB / "review"


def short(s, n):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def link_state(url, res):
    host = re.sub(r"^https?://", "", url or "").split("/")[0].lower()
    if not res:
        return "unchecked"
    st = res["status"]
    if st == "error" and host.endswith("nga.mil"):
        return "unreachable"
    if st == "error" and ("nrcs.usda.gov" in host or "netc.navy.mil" in host):
        return "blocked"
    return {"other": "server error"}.get(st, st)


def size(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main():
    merged = json.loads((KB / "merged-sources.json").read_text(encoding="utf-8"))
    links = json.loads((KB / "linkcheck.json").read_text(encoding="utf-8"))["links"]
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in merged:
        verified = r.get("verifiedFable") if r["foundBy"] != "chatgpt" else r.get("verifiedChatgpt")
        rows.append({
            "id": r["id"], "d": r["domain"], "t": short(r.get("topicName"), 90), "p": r.get("priority") or "",
            "h": r.get("horizons") or "", "role": r.get("role"), "iss": short(r.get("issuer"), 90),
            "it": r.get("issuerType"), "ti": short(r.get("title"), 180), "pub": short(r.get("pubNumber"), 40),
            "ed": short(r.get("edition"), 120), "url": r.get("url") or "", "fmt": short(r.get("format"), 40),
            "mb": size(r.get("sizeMB")), "off": short(r.get("offline"), 160), "lic": short(r.get("licence"), 120),
            "why": short(r.get("why"), 220), "by": r["foundBy"],
            "v": bool(verified) and verified not in ("false", False),
            "ln": link_state(r.get("url"), links.get(r.get("url"))),
            "dis": bool(r.get("editionDisagreement")),
        })
    # Gap fills (owner 2026-12-03, "We should have them"): checked sources where no government source exists.
    gf_path = KB / "gapfill" / "gapfill.json"
    plan = json.loads((KB / "gapfill" / "plan.json").read_text(encoding="utf-8")) if gf_path.exists() else None
    # A re-checked record (gapfill/recheck.json) that names the research rows it re-checks (sourceIds) replaces them:
    # same domain, topic and priority, with the edition read from the file and its own link state.
    by_id = {x["id"]: x for x in rows}
    replaced = set()
    for r in json.loads(gf_path.read_text(encoding="utf-8")) if gf_path.exists() else []:
        if r["verdict"] != "include":
            continue
        base = next((by_id[i] for i in r.get("sourceIds") or [] if i in by_id), None)
        dl = r.get("download") or ""
        url = dl if dl.startswith("https://") and " " not in dl else (r.get("editionSource") or "")
        res = r.get("link")
        ln = "unchecked" if not res or "InvalidURL" in str(res.get("detail", "")) else link_state(url, res)
        if r.get("archive"):
            ln = "archived"  # the publisher's own file, recovered from the Internet Archive
        zim = "zim" in str(r.get("format") or "").lower()
        rows.append({
            "id": ("RC-" if base else "GF-") + r["id"], "d": r["domain"],
            "t": short(r.get("topic") or "Gap fill", 90), "p": base["p"] if base else "gap fill",
            "h": base["h"] if base else "", "role": base["role"] if base else ("encyclopedia" if zim else "authoritative-guide"),
            "iss": short(r.get("publisher"), 90),
            "it": r.get("publisherType") or "non-government", "ti": short(r.get("title"), 180),
            "pub": short(r.get("pubNumber"), 40), "ed": short(r.get("edition"), 120), "url": url,
            "fmt": short(r.get("format"), 40), "mb": size(r.get("sizeMB")),
            "off": short(f"{r.get('format') or ''}; licence: {r.get('licence') or 'see publisher'}", 160),
            "lic": short(r.get("licence"), 120), "why": short(r.get("why"), 220),
            "by": base["by"] if base else "gapfill", "v": True,
            "ln": ln, "dis": False, "sh": r.get("share"),
        })
        if base:
            replaced.update(i for i in r["sourceIds"] if i in by_id)
    rows = [x for x in rows if x["id"] not in replaced]
    (OUT / "sources.json").write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n]\n",
                                      encoding="utf-8", newline="\n")
    # Size: a ZIM or bulk file shared by many topics is counted once (same size and same first file name).
    seen, total = set(), 0.0
    for x in rows:
        if x["mb"]:
            key = (round(x["mb"]), re.findall(r"[\w.-]+\.(?:zim|zip|pdf)", x["off"])[:1] and
                   re.findall(r"[\w.-]+\.(?:zim|zip|pdf)", x["off"])[0] or x["ti"][:40])
            if key not in seen:
                seen.add(key)
                total += x["mb"]
    by_domain = defaultdict(Counter)
    for x in rows:
        by_domain[x["d"]][x["p"] or "unrated"] += 1
    summary = {
        "sources": len(rows), "fable": sum(x["by"] in ("fable", "both") for x in rows),
        "gapfillRows": sum(x["by"] == "gapfill" for x in rows),
        "both": sum(x["by"] == "both" for x in rows), "chatgptOnly": sum(x["by"] == "chatgpt" for x in rows),
        "verified": sum(x["v"] for x in rows), "links": dict(Counter(x["ln"] for x in rows)),
        "priority": dict(Counter(x["p"] or "unrated" for x in rows)),
        "issuerType": dict(Counter(x["it"] for x in rows)), "sizeGB": round(total / 1024, 1),
        "domains": {d: dict(c) for d, c in sorted(by_domain.items(), key=lambda kv: -sum(kv[1].values()))},
        "gapfill": plan,
        "largest": sorted(({"ti": x["ti"], "mb": x["mb"]} for x in rows if x["mb"] and x["mb"] >= 700),
                          key=lambda y: -y["mb"])[:8],
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                      newline="\n")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("domains", "largest")}, indent=1))


if __name__ == "__main__":
    main()
