"""Compare and merge the two independent kb-research-1 results (Fable, ChatGPT) into one source list.

Matching, most exact first: same link (scheme, "www." and trailing slash ignored), same publication number, or the
same issuer with mostly the same title words. Where both found a source and their edition years differ, it is a
disagreement to check on the issuer's site. Sources only one researcher found are kept and marked.

    python -I tools/kb-research/merge.py

Writes docs/kb-research/compare.md and docs/kb-research/merged-sources.json (with link status from linkcheck.json
when it exists).
"""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"
STOP = set("the and for with from your you are this that guide guidance handbook manual page pages topic topics "
           "of in on to a an or by its it as at be is how what when about us u.s. national".split())


# ChatGPT used its own seven domains; its additions are filed under Fable's fifteen so the list reads as one tree.
CHATGPT_TO_FABLE = [
    ("Communications and alerts", "Electronics, radio & computing"),
    ("Data and computing", "Electronics, radio & computing"),
    ("Energy and electrical", "Energy & power"),
    ("Radiation and hazardous", "CBRN & hazardous materials"),
    ("Disasters and shelter", "Hazards & disasters"),
    ("navigation", "Transport & navigation"),
    ("Navigation and mobility", "Transport & navigation"),
    ("Outdoor hazards", "Survival & fieldcraft"),
    ("Overdue and missing", "Survival & fieldcraft"),
    ("stewardship and permits", "Governance, law, security & community"),
    ("Food and agriculture", "Food & agriculture"),
    ("Care continuity", "Medicine without doctors"),
    ("Clinical and responder", "Emergency & trauma care"),
    ("Community health", "Public health, water & sanitation"),
    ("Governance and mutual aid", "Governance, law, security & community"),
    ("History and cultural memory", "Science, mathematics & education"),
    ("Infrastructure and maintenance", "Shelter, construction & civil works"),
    ("Practical trades", "Materials & manufacturing"),
    ("Science and technical", "Science, mathematics & education"),
    ("Buildings and thermal", "Shelter, construction & civil works"),
    ("Water, sanitation", "Public health, water & sanitation"),
]


def norm_url(u):
    if not u:
        return ""
    s = urlsplit(u.strip())
    host = s.netloc.lower().removeprefix("www.")
    return f"{host}{s.path.rstrip('/').lower()}{'?' + s.query if s.query else ''}"


def norm_pub(p):
    return re.sub(r"[^a-z0-9]", "", (p or "").lower())


def words(t):
    return {w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) > 2 and w not in STOP}


def years(e):
    return sorted({int(y) for y in re.findall(r"\b(19[5-9]\d|20[0-3]\d)\b", str(e or ""))})


def fable_priorities():
    """(domain, topic) -> (horizons, priority) from the topic tree in Fable's map."""
    out, domain, in_tree = {}, None, False
    for line in (KB / "fable" / "knowledge-map.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_tree = line.startswith("## 1.")
            continue
        if not in_tree:
            continue
        if line.startswith("### "):
            domain = line[4:].strip()
        m = re.match(r"^- \*\*(.+?)\*\*\s*\[([^\]]*)\]\s*\*\*([a-z-]+)\*\*", line)
        if m and domain:
            out[(domain, m.group(1).strip())] = (m.group(2).strip(), m.group(3))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fable = json.loads((KB / "fable" / "sources.json").read_text(encoding="utf-8"))
    chatgpt = json.loads((KB / "chatgpt" / "sources.json").read_text(encoding="utf-8"))
    pri = fable_priorities()
    links = {}
    if (KB / "linkcheck.json").exists():
        links = json.loads((KB / "linkcheck.json").read_text(encoding="utf-8"))["links"]

    by_url, by_pub = defaultdict(list), defaultdict(list)
    for i, s in enumerate(fable):
        by_url[norm_url(s.get("url"))].append(i)
        if len(norm_pub(s.get("pubNumber"))) >= 3:
            by_pub[norm_pub(s.get("pubNumber"))].append(i)

    matches, chatgpt_only = {}, []
    for j, c in enumerate(chatgpt):
        hit, how = None, None
        if by_url.get(norm_url(c.get("url"))):
            hit, how = by_url[norm_url(c.get("url"))][0], "link"
        elif len(norm_pub(c.get("pubNumber"))) >= 3 and by_pub.get(norm_pub(c.get("pubNumber"))):
            hit, how = by_pub[norm_pub(c.get("pubNumber"))][0], "publication number"
        else:
            cw, ci = words(c.get("title")), words(c.get("issuer"))
            best, score = None, 0.0
            for i, f in enumerate(fable):
                fw = words(f.get("title"))
                if not cw or not fw or not (ci & words(f.get("issuer"))):
                    continue
                jac = len(cw & fw) / len(cw | fw)
                if jac > score:
                    best, score = i, jac
            if best is not None and score >= 0.5:
                hit, how = best, f"title words {score:.2f}"
        if hit is None:
            chatgpt_only.append(j)
        else:
            matches[j] = (hit, how)

    merged = []
    matched_fable = defaultdict(list)
    for j, (i, how) in matches.items():
        matched_fable[i].append((j, how))
    by_domain = defaultdict(list)
    for (d, t), v in pri.items():
        by_domain[d].append((t, v))
    for i, f in enumerate(fable):
        path = f.get("topic", "")
        domain = path.split(" / ")[0].strip()
        # Topic names can contain "/" themselves ("Environments: cold/arctic, …"): match the longest tree topic
        # that the source's path starts with, instead of splitting on "/".
        found = [(t, v) for t, v in by_domain.get(domain, []) if path.startswith(f"{domain} / {t}")]
        if found:
            topic, (horizons, priority) = max(found, key=lambda x: len(x[0]))
        else:
            rest = path[len(domain):].lstrip(" /")
            topic = rest.split(" / ")[0] if rest else ""
            horizons, priority = ("", "specialist" if topic == "Specialist references" else "")
        rec = dict(f, id=f"F{i + 1:04d}", domain=domain, topicName=topic, priority=priority, horizons=horizons,
                   foundBy="fable", verifiedFable=f.get("verified"))
        rec.pop("verified", None)
        for j, how in matched_fable.get(i, []):
            c = chatgpt[j]
            rec["foundBy"] = "both"
            rec.setdefault("chatgpt", []).append({"match": how, "edition": c.get("edition"), "url": c.get("url"),
                                                  "verified": c.get("verified"), "title": c.get("title")})
            fy, cy = years(f.get("edition")), years(c.get("edition"))
            if fy and cy and max(fy) != max(cy):
                rec["editionDisagreement"] = {"fable": f.get("edition"), "chatgpt": c.get("edition")}
        merged.append(rec)
    for j in chatgpt_only:
        c = chatgpt[j]
        parts = [p.strip() for p in re.split(r"[>/]", c.get("topic", ""))]
        sub = (parts + [""])[1]
        domain = next((d for key, d in CHATGPT_TO_FABLE if key in c.get("topic", "")), parts[0])
        rec = dict(c, id=f"C{j + 1:04d}", domain=domain, topicName=sub, priority="added by ChatGPT", horizons="",
                   foundBy="chatgpt", verifiedChatgpt=c.get("verified"))
        rec.pop("verified", None)
        merged.append(rec)
    for rec in merged:
        if rec.get("url") in links:
            rec["link"] = links[rec["url"]]

    (KB / "merged-sources.json").write_text(json.dumps(merged, indent=1, ensure_ascii=False) + "\n",
                                            encoding="utf-8", newline="\n")

    dis = [r for r in merged if r.get("editionDisagreement")]
    L = ["# kb-research-1: Fable and ChatGPT compared\n",
         f"- Fable: {len(fable)} sources. ChatGPT: {len(chatgpt)} sources.",
         f"- Found by both: {len(matches)} of ChatGPT's {len(chatgpt)} "
         f"({Counter(how.split(' ')[0] for _, how in matches.values()).most_common()}).",
         f"- Only ChatGPT found: {len(chatgpt_only)}. Only Fable found: {len(fable) - len(matched_fable)}.",
         f"- Edition years differ on {len(dis)} shared sources (checked on the issuer's site before the list goes out).",
         f"- Merged list: {len(merged)} sources (`merged-sources.json`).\n"]
    if links:
        L.append("- Link check: " + ", ".join(f"{k} {v}" for k, v in Counter(
            r.get("link", {}).get("status", "unchecked") for r in merged).most_common()) + ".\n")
    L.append("## Edition disagreements\n")
    for r in dis:
        L.append(f"- **{r['title']}** ({r['issuer']}): Fable `{r['editionDisagreement']['fable']}`; ChatGPT "
                 f"`{r['editionDisagreement']['chatgpt']}`. {r.get('url')}")
    L.append("\n## Only ChatGPT found these\n")
    for j in chatgpt_only:
        c = chatgpt[j]
        L.append(f"- {c.get('topic')}: **{c.get('title')}** ({c.get('issuer')}; {c.get('edition')}) {c.get('url')}")
    L.append("\n## ChatGPT's topics, and how many of its sources Fable also had\n")
    per_topic = defaultdict(lambda: [0, 0])
    for j, c in enumerate(chatgpt):
        per_topic[c.get("topic")][0] += 1
        per_topic[c.get("topic")][1] += j in matches
    for t, (n, m) in sorted(per_topic.items()):
        L.append(f"- {t}: {m} of {n}")
    (KB / "compare.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L[:8]))


if __name__ == "__main__":
    main()
