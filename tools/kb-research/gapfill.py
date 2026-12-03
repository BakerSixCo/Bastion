"""Merge the gap-fill checks into one plan (knowledge-base rebuild, owner 2026-12-03: "We should have them").

Four checks wrote docs/kb-research/gapfill/{medical,making,extension,education}.json, one record per source with its
licence quoted from the publisher's own site and a verdict. This joins them, adds the gap each one fills (from
docs/kb-research/gaps.json), optionally checks the links, and writes:

- docs/kb-research/gapfill/gapfill.json: every record, normalised;
- docs/kb-research/gapfill/README.md: what comes in, what needs the publisher's permission, what stays out and why,
  what is still a gap, and the phone storage budget.

    python -I tools/kb-research/gapfill.py [--links]

The rule (docs/library-plan.md, 2026-12-03): a non-government source fills a gap only if its licence lets us keep an
offline copy and pass copies on. Extension publications are government entities under the owner's rules; those
whose sharing terms are not stated are kept but not marked shareable (they stay out of phone-to-phone sharing).
"""

import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"
OUT = KB / "gapfill"
AREAS = ["medical", "making", "extension", "education", "recheck"]
AREA_DOMAIN = {"medical": "Medicine without doctors", "making": "Materials & manufacturing",
               "extension": "Food & agriculture", "education": "Science, mathematics & education",
               # recheck.json (2026-12-03): sites that were down or refused scripts during research, checked again,
               # plus official copies recovered from the Internet Archive when the publisher's host is unreachable.
               "recheck": "Re-checked sources"}

# Kiwix collections for the phone: (name, flavour, what it is, licence as read on the publisher's site 2026-12-03).
# Sizes and dates come from docs/kb-research/kiwix-catalog.json. Pictures only where they matter and fit.
PHONE_ZIMS = [
    ("wikipedia_en_all", "nopic", "General encyclopedia: every English Wikipedia article, text only",
     "CC BY-SA 4.0 text (Wikimedia terms); no pictures, so no fair-use images"),
    ("wiktionary_en_all", "nopic", "Dictionary (already on the phone)", "CC BY-SA 4.0"),
    ("wikibooks_en_all", "nopic", "Open textbooks and manuals", "CC BY-SA 4.0"),
    ("wikisource_en_all", "nopic", "Source texts: constitutions, laws, treaties, classics",
     "public domain or freely licensed only (Wikisource policy)"),
    ("wikipedia_en-simple_all", "nopic", "Simple English encyclopedia, for children and learners", "CC BY-SA 4.0"),
    ("vikidia_en_all", "maxi", "Children's encyclopedia (ages 8-13)", "CC BY-SA 3.0"),
    ("wikivoyage_en_all", "maxi", "Places and travel, worldwide (already on the phone)", "CC BY-SA 4.0"),
    ("mdwiki_en_all", "maxi", "WikiProject Medicine's medical wiki, with pictures", "CC BY-SA 3.0/4.0"),
    ("theworldfactbook_en_all", "", "CIA World Factbook, 2020 edition (US government; ended 2026)", "public domain"),
    ("appropedia_en_all", "maxi", "Appropriate technology (already on the phone)", "CC BY-SA 4.0 by default"),
    ("energypedia_en_all", "nopic", "Off-grid and small-scale energy (already on the phone)", "CC BY-SA 4.0"),
    ("ifixit_en_all", "", "Repair guides: vehicles, small engines, tools, electronics (already on the phone)",
     "CC BY-NC-SA 3.0"),
    ("gutenberg_en_lcc-t", "", "Project Gutenberg, technology: crafts, trades, engines (18 of 19 craft books found)",
     "public domain in the US"),
    ("gutenberg_en_lcc-pe", "", "Project Gutenberg, English language: McGuffey readers and spellers",
     "public domain in the US"),
    ("gutenberg_en_lcc-j", "", "Project Gutenberg, political science: Robert's Rules of Order (1915)",
     "public domain in the US"),
]
# Not chosen now; the phone has room for some of them later.
ROOM_PERMITTING = [
    ("wikipedia_en_all", "maxi", "Wikipedia with pictures (instead of text only)"),
    ("docs.python.org_en_all", "", "Python documentation (programming)"),
    ("wikiversity_en_all", "nopic", "Wikiversity courses"),
    ("gutenberg_en_lcc-s", "", "Project Gutenberg, agriculture (pre-1930 farming; some outdated chemical advice)"),
    ("gutenberg_en_lcc-q", "", "Project Gutenberg, science (pre-1930)"),
]
# Collections already on the phone that no check above covered; licences read by Claude on 2026-12-03.
EXTRA = [
    {"id": "appropedia-zim", "area": "making", "gaps": ["G049", "G055", "G056", "G058", "G065"],
     "domain": "Materials & manufacturing", "topic": "Appropriate technology (many topics)",
     "title": "Appropedia (Kiwix ZIM appropedia_en_all_maxi_2026-02)", "publisher": "Appropedia Foundation",
     "publisherType": "non-government", "pubNumber": None, "edition": "Kiwix capture 2026-02-26",
     "editionSource": "https://www.appropedia.org/Appropedia:Copyrights", "licence": "CC BY-SA 4.0 (default)",
     "licenceQuote": "Content on Appropedia defaults to a Creative Commons Attribution-ShareAlike 4.0 license",
     "share": "yes", "conditions": "Some files may carry other licences.",
     "kiwix": ("appropedia_en_all", "maxi"), "format": "ZIM", "lcc": None, "verdict": "include", "why": "Practical how-to for crafts, water, energy, shelter.",
     "checked": "2026-12-03"},
    {"id": "energypedia-zim", "area": "making", "gaps": ["G069", "G076"], "domain": "Energy & power",
     "topic": "Small-scale and off-grid energy", "title": "Energypedia (Kiwix ZIM energypedia_en_all_nopic_2026-06)",
     "publisher": "energypedia consult / energypedia community", "publisherType": "non-government",
     "pubNumber": None, "edition": "Kiwix capture 2026-06-20", "editionSource": "https://energypedia.info/wiki/Main_Page",
     "licence": "CC BY-SA 4.0", "licenceQuote": "Site footer links creativecommons.org/licenses/by-sa/4.0",
     "share": "yes", "conditions": "", "kiwix": ("energypedia_en_all", "nopic"),
     "format": "ZIM", "lcc": None, "verdict": "include",
     "why": "Solar, biogas, micro-hydro and stoves where DOE's Energy Saver pages are gone.", "checked": "2026-12-03"},
    {"id": "ifixit-zim", "area": "making", "gaps": ["G041", "G043"], "domain": "Transport & navigation",
     "topic": "Vehicle maintenance & repair; Engines", "title": "iFixit repair guides (Kiwix ZIM ifixit_en_all_2025-12)",
     "publisher": "iFixit", "publisherType": "non-government", "pubNumber": None, "edition": "Kiwix capture 2025-12-21",
     "editionSource": "https://www.ifixit.com/Info/Licensing", "licence": "CC BY-NC-SA 3.0",
     "licenceQuote": "All iFixit content is licensed under the Creative Commons BY-NC-SA 3.0 license.",
     "share": "yes", "conditions": "Non-commercial.",
     "kiwix": ("ifixit_en_all", ""), "format": "ZIM", "lcc": None, "verdict": "include",
     "why": "Step-by-step repairs for cars, small engines, bicycles, tools and electronics.", "checked": "2026-12-03"},
]
# A gap whose named option is one of these collections is covered when the collection is chosen above.
COLLECTION_KEYS = {"appropedia": "appropedia", "energypedia": "energypedia", "wikipedia": "wikipedia_en_all",
                   "wikimed": "mdwiki", "wikibooks": "wikibooks", "wikisource": "wikisource", "ifixit": "ifixit",
                   "wiktionary": "wiktionary", "world factbook": "worldfactbook", "worldfactbook": "worldfactbook",
                   "wikivoyage": "wikivoyage", "gutenberg": "gutenberg"}
# Words in a gap's text that mean the government source exists but its site did not answer during the research.
UNREACHABLE = ("could not be verified", "could not be opened", "could not be fetched", "was down", "timed out",
               "returned 403", "returned 404", "no response", "did not respond", "unreachable", "blocked")
# Worth asking: high value, and the publisher grants copies on request (Hesperian says it grants without fees).
# IFRC 2025 left this list on 2026-12-03: its own imprint allows non-commercial copies (read in a browser).
ASK = {"hesperian-where-there-is-no-doctor", "hesperian-where-there-is-no-dentist", "hesperian-a-book-for-midwives",
       "hesperian-disabled-village-children", "hesperian-helping-health-workers-learn", "msf-clinical-guidelines",
       "msf-essential-drugs", "sphere-handbook-2018", "eawag-compendium-sanitation",
       "nls-instruction-manual-braille-transcribing-ueb"}
PHONE_GB = {"total": 223, "free_measured": 165, "bastion_now": 38, "other_apps": 20,
            "maps_models": 13, "core_low": 45, "core_high": 60}


def load_linkcheck():
    spec = importlib.util.spec_from_file_location("linkcheck", Path(__file__).with_name("linkcheck.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.check


def norm(area, r, gaps):
    gid = (r.get("gaps") or [None])[0]
    path = gaps.get(gid, {}).get("topic", "")
    parts = [p.strip() for p in path.split(" / ")] if path else []
    return {
        "id": r["id"], "area": area, "gaps": r.get("gaps") or [],
        "domain": parts[0] if parts else (r.get("domain") or AREA_DOMAIN[area]),
        "topic": " / ".join(parts[1:]) if len(parts) > 1 else (r.get("topic") or ""),
        "title": r.get("title"), "publisher": r.get("publisher") or r.get("issuer"),
        "publisherType": r.get("publisherType") or r.get("issuerType"),
        "pubNumber": r.get("pubNumber"), "edition": r.get("edition"),
        "editionSource": r.get("editionSource") or r.get("url"),
        "licence": r.get("licence") or "", "licenceQuote": r.get("licenceQuote") or "",
        "share": r.get("shareCopies") or "unclear", "conditions": r.get("conditions") or "",
        "download": r.get("download"), "archive": r.get("archive"), "files": r.get("files") or [],
        "sourceIds": r.get("sourceIds") or [],
        "format": r.get("format"), "sizeMB": r.get("sizeMB"),
        "lcc": r.get("lcc"), "verdict": r["verdict"], "why": r.get("why") or "", "checked": r.get("checked"),
    }


def is_zim(r):
    return "zim" in str(r.get("format") or "").lower()


def is_gutenberg_title(r):
    return "gutenberg" in str(r.get("publisher") or "").lower() and not is_zim(r)


def mb(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    gaps = {g["id"]: g for g in json.loads((KB / "gaps.json").read_text(encoding="utf-8"))}
    cat = {(e["name"], e["flavour"]): e for e in
           json.loads((KB / "kiwix-catalog.json").read_text(encoding="utf-8"))["entries"]}
    recs, seen_pg = [], {}
    for area in AREAS:
        for r in json.loads((OUT / f"{area}.json").read_text(encoding="utf-8")):
            n = norm(area, r, gaps)
            # Two checks may record the same Project Gutenberg book: keep the first (it carries the LCC class).
            m = re.search(r"(?:ebook\s*#?|#)(\d{4,6})\b", " ".join(str(n[k] or "") for k in (
                "title", "publisher", "download", "edition")), re.I)
            if m and "gutenberg" in json.dumps(n).lower() and not is_zim(n):
                if m.group(1) in seen_pg:
                    continue
                seen_pg[m.group(1)] = n["id"]
            recs.append(n)

    if "--links" in sys.argv:
        check = load_linkcheck()
        todo = sorted({r["download"] or r["editionSource"] for r in recs
                       if r["verdict"] == "include" and (r["download"] or r["editionSource"] or "").startswith("http")})
        with ThreadPoolExecutor(max_workers=8) as pool:
            res = dict(zip(todo, pool.map(check, todo)))
        for r in recs:
            u = r["download"] or r["editionSource"]
            if u in res:
                r["link"] = res[u]
    elif (OUT / "gapfill.json").exists():
        old = {r["id"]: r.get("link") for r in json.loads((OUT / "gapfill.json").read_text(encoding="utf-8"))}
        for r in recs:
            if old.get(r["id"]):
                r["link"] = old[r["id"]]

    for x in EXTRA:
        e = cat[x.pop("kiwix")]
        x.update(download=e["url"], sizeMB=e["sizeMB"])
    recs += EXTRA
    (OUT / "gapfill.json").write_text(json.dumps(recs, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                      newline="\n")

    inc = [r for r in recs if r["verdict"] == "include"]
    zims = []
    for name, fl, what, lic in PHONE_ZIMS:
        e = cat.get((name, fl))
        if not e:
            raise SystemExit(f"not in the Kiwix catalog: {name} {fl}")
        zims.append((e, what, lic))
    zim_gb = sum(e["sizeMB"] for e, _, _ in zims) / 1000
    files_gb = sum(mb(r["sizeMB"]) for r in inc if not is_zim(r) and not is_gutenberg_title(r)) / 1000
    statpearls = next((r for r in inc if "statpearls" in r["id"]), None)

    L = ["# Gap fills: what comes in where no government source exists\n",
         "Owner, 2026-12-03, asked where the gap sources come from and answered **\"We should have them.\"** Rule "
         "(`docs/library-plan.md`): a non-government source fills a gap only if its licence lets us keep an offline "
         "copy **and** pass copies on. Each source below was checked on its publisher's own site on 2026-12-03, "
         "licence quoted, in `medical.json`, `making.json`, `extension.json` and `education.json` (merged in "
         "`gapfill.json`; built by `tools/kb-research/gapfill.py`). Nothing is downloaded yet.\n",
         f"- Checked: {len(recs)} sources. " + ", ".join(f"{k} {v}" for k, v in Counter(
             r["verdict"] for r in recs).most_common()) + ".",
         f"- Coming in: {len(inc)} ({sum(r['share'] == 'yes' for r in inc)} free to pass on; "
         f"{sum(r['share'] != 'yes' for r in inc)} Extension publications whose sharing terms are not stated: kept, "
         "but not offered for phone-to-phone sharing).",
         "- Non-commercial licences (OpenStax, iFixit, Hesperian-style \"free or at cost\", CC BY-NC-ND guides) are "
         "fine while BASTION is free; they would have to come out of a kit that is sold (`docs/build-sheet.md`, "
         "licensing watchlist).\n"]

    L += ["## Storage on the S24+ (measured 2026-12-03)\n",
          "| Item | GB |", "|---|---|",
          f"| Phone storage | {PHONE_GB['total']} |",
          f"| Used by other apps and the system | about {PHONE_GB['other_apps']} |",
          f"| Government core (estimate; DailyMed and Army PDFs measured at download) | "
          f"{PHONE_GB['core_low']}-{PHONE_GB['core_high']} |",
          f"| Gap-fill Kiwix collections (below) | {zim_gb:.1f} |",
          f"| Gap-fill single files (PDFs, EPUBs{', StatPearls archive' if statpearls else ''}) | {files_gb:.1f} |",
          f"| Maps, speech and AI model (on the phone now) | about {PHONE_GB['maps_models']} |",
          f"| **Left free** | **about {PHONE_GB['total'] - PHONE_GB['other_apps'] - PHONE_GB['core_high'] - zim_gb - files_gb - PHONE_GB['maps_models']:.0f} "
          f"to {PHONE_GB['total'] - PHONE_GB['other_apps'] - PHONE_GB['core_low'] - zim_gb - files_gb - PHONE_GB['maps_models']:.0f}** |\n",
          "The current 27 GB of collections on the phone is replaced, not added to.\n",
          "### Kiwix collections chosen\n", "| Collection | Date | GB | What | Licence |", "|---|---|---|---|---|"]
    for e, what, lic in zims:
        L.append(f"| `{e['file']}` | {e['updated']} | {e['sizeMB'] / 1000:.1f} | {what} | {lic} |")
    L += ["\nNot chosen now (room permitting): " + "; ".join(
        f"{what} ({cat[(n, f)]['sizeMB'] / 1000:.1f} GB)" for n, f, what in ROOM_PERMITTING if (n, f) in cat) + ".\n"]

    L.append("## Coming in, by subject\n")
    by_dom = defaultdict(list)
    for r in inc:
        by_dom[r["domain"]].append(r)
    for d in sorted(by_dom):
        L.append(f"### {d}\n")
        for r in sorted(by_dom[d], key=lambda x: (x["topic"], x["title"])):
            size = f"; {mb(r['sizeMB']):.0f} MB" if mb(r["sizeMB"]) else ""
            share = "" if r["share"] == "yes" else "; **sharing terms not stated**"
            L.append(f"- **{r['title']}** ({r['publisher']}; {r['edition'] or 'edition not stated'}). "
                     f"{r['licence'] or 'Licence: see quote'}{size}{share}. {r['why']}")
        L.append("")

    perm = [r for r in recs if r["id"] in ASK]
    L += ["## Needs the publisher's permission first (free, by email)\n",
          "These would come in if the publisher says yes. Asking means sending an email on the owner's behalf: "
          "the owner decides.\n"]
    for r in perm:
        L.append(f"- **{r['title']}** ({r['publisher']}; {r['edition'] or ''}): \"{r['licenceQuote'][:220]}\"")
    L.append("")

    L.append("## Staying out\n")
    for v in ("exclude-not-shareable", "exclude-unclear", "paid", "exclude-outdated", "not-found"):
        rows = [r for r in recs if r["verdict"] == v and r not in perm]
        if rows:
            L.append(f"### {v}\n")
            for r in rows:
                L.append(f"- **{r['title']}** ({r['publisher']}): {r['why']}")
            L.append("")

    # Each of Fable's gaps lands in one of five groups, in this order.
    covered = {g for r in inc for g in r["gaps"]}
    chosen = " ".join(n for n, _, _, _ in PHONE_ZIMS)
    groups = defaultdict(list)
    for gid, g in gaps.items():
        opt, text = str(g.get("option", "")).lower(), (g["gap"] + " " + " ".join(g.get("notes", []))).lower()
        if gid in covered:
            groups["filled"].append(g)
        elif any(k in opt for k in ("none needed", "none - ", "covered by", "covered by another")):
            groups["none needed"].append(g)
        elif any(k in opt for k in COLLECTION_KEYS) and any(COLLECTION_KEYS[k] in chosen for k in COLLECTION_KEYS
                                                            if k in opt):
            groups["collection"].append(g)
        elif any(k in text for k in UNREACHABLE):
            groups["unreachable"].append(g)
        else:
            groups["open"].append(g)
    L += ["## Fable's gaps, after this pass\n",
          f"Of the {len(gaps)} gaps in Fable's map: {len(groups['filled'])} are filled by a source above; "
          f"{len(groups['collection'])} are covered by a chosen collection that Fable named for them; "
          f"{len(groups['none needed'])} need nothing more (Fable's own note); {len(groups['unreachable'])} are "
          f"government sources whose site was down or refused during the research, to re-check at download; "
          f"**{len(groups['open'])} are still open**:\n"]
    for g in groups["open"]:
        L.append(f"- {g['id']} **{g['topic']}**: {g['gap'][:240]}")
    L += ["\nRe-check at download (government source exists but its site did not answer the research):\n"]
    for g in groups["unreachable"]:
        L.append(f"- {g['id']} {g['topic']}")
    open_gaps = groups["open"]
    (OUT / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    # For the review page (tools/kb-research/review_data.py).
    left = [PHONE_GB["total"] - PHONE_GB["other_apps"] - PHONE_GB[c] - zim_gb - files_gb - PHONE_GB["maps_models"]
            for c in ("core_high", "core_low")]
    plan = {"checked": len(recs), "verdicts": dict(Counter(r["verdict"] for r in recs)), "include": len(inc),
            "shareYes": sum(r["share"] == "yes" for r in inc), "zimGB": round(zim_gb, 1),
            "filesGB": round(files_gb, 1), "phone": PHONE_GB, "leftGB": [round(x) for x in left],
            "zims": [{"file": e["file"], "date": e["updated"], "gb": round(e["sizeMB"] / 1000, 1), "what": w,
                      "lic": lic} for e, w, lic in zims],
            "ask": [{"ti": r["title"], "pub": r["publisher"], "ed": r["edition"]} for r in perm],
            "gaps": {k: len(v) for k, v in groups.items()},
            "open": [{"id": g["id"], "t": g["topic"]} for g in groups["open"]]}
    (OUT / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                   newline="\n")
    print(f"{len(recs)} records; include {len(inc)}; zims {zim_gb:.1f} GB; files {files_gb:.1f} GB; "
          f"permission {len(perm)}; open gaps {len(open_gaps)}")
    if "--links" in sys.argv:
        print(Counter(r.get("link", {}).get("status", "unchecked") for r in inc))


if __name__ == "__main__":
    main()
