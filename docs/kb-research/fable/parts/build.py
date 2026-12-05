# Merges the part files into sources.json, sources-evidence.json and knowledge-map.md
import json, glob, os, re, collections, sys, io

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ORDER = ["A-", "B-", "C-", "D-", "E-", "F-", "G-", "G2", "H-", "I-", "J-", "S1", "S2"]
DOMAINS = [
    "Emergency & trauma care", "Medicine without doctors", "Public health, water & sanitation",
    "Survival & fieldcraft", "Hazards & disasters", "CBRN & hazardous materials", "Food & agriculture",
    "Shelter, construction & civil works", "Energy & power", "Electronics, radio & computing",
    "Materials & manufacturing", "Transport & navigation", "Weather, climate & earth",
    "Science, mathematics & education", "Governance, law, security & community"]

# horizons: T trip, D disaster, C collapse, R rebuild, G generations; priority: L life-critical, E essential, N enrichment
DEFAULT = {
    "Emergency & trauma care": "TDC|L", "Medicine without doctors": "CR|E",
    "Public health, water & sanitation": "DCR|E", "Survival & fieldcraft": "TDC|L",
    "Hazards & disasters": "D|L", "CBRN & hazardous materials": "DC|L", "Food & agriculture": "CRG|E",
    "Shelter, construction & civil works": "CRG|E", "Energy & power": "CRG|E",
    "Electronics, radio & computing": "CRG|E", "Materials & manufacturing": "RG|E",
    "Transport & navigation": "TDC|E", "Weather, climate & earth": "RG|N",
    "Science, mathematics & education": "RG|E", "Governance, law, security & community": "CRG|E"}
OVERRIDE = [  # (domain prefix, topic prefix, tags)
    ("Medicine", "General medical", "TDCRG|E"), ("Medicine", "Infectious", "DCR|L"), ("Medicine", "Chronic", "DCR|L"),
    ("Medicine", "Pharmacy", "DCR|L"), ("Medicine", "Medicinal plants", "CRG|E"), ("Medicine", "Pregnancy", "DCRG|L"),
    ("Medicine", "Child health", "DCRG|L"), ("Medicine", "Dentistry", "CRG|E"), ("Medicine", "Mental health", "TDCR|E"),
    ("Medicine", "Surgery", "CR|L"), ("Medicine", "Laboratory", "CRG|E"), ("Medicine", "Nutrition", "CRG|L"),
    ("Medicine", "Reproductive", "CRG|E"), ("Medicine", "Death", "DC|E"), ("Medicine", "Anatomy", "RG|E"),
    ("Public health", "Emergency drinking", "TDC|L"), ("Public health", "Water sources", "DCRG|L"),
    ("Public health", "Community water", "CRG|E"), ("Public health", "Sanitation", "DCRG|L"),
    ("Public health", "Hygiene", "TDCRG|L"), ("Public health", "Field sanitation", "TDC|L"),
    ("Public health", "Epidemic", "DCR|L"), ("Public health", "Vaccination", "CRG|E"),
    ("Public health", "Food safety", "TDCR|L"), ("Public health", "Water science", "RG|N"),
    ("Public health", "Environmental health", "DC|E"), ("Public health", "Humanitarian", "DC|E"),
    ("Survival", "Wild food", "TC|E"), ("Survival", "Hunting", "TCR|E"), ("Survival", "Ropes", "T|E"),
    ("Survival", "Lost person", "TD|L"), ("Survival", "Backcountry", "T|E"),
    ("Transport", "Land navigation", "TDC|L"), ("Transport", "Maps", "TDCRG|E"), ("Transport", "GPS", "TD|E"),
    ("Transport", "Celestial", "CRG|E"), ("Transport", "Seamanship", "TDCR|E"), ("Transport", "Timekeeping", "CRG|E"),
    ("Transport", "Vehicle", "DCR|E"), ("Transport", "Engines", "CR|E"), ("Transport", "Fuels", "DC|E"),
    ("Transport", "Aviation", "RG|N"), ("Transport", "Bicycles", "CR|N"), ("Transport", "Driving", "TD|E"),
    ("Hazards", "Space weather", "DC|E"), ("Hazards", "Disaster recovery", "D|E"), ("Hazards", "Community response", "DC|E"),
    ("Hazards", "Landslides", "TD|L"), ("Hazards", "Winter", "TD|L"), ("Hazards", "Tornado", "TD|L"),
    ("Hazards", "Extreme heat", "TD|L"), ("Hazards", "Floods", "TD|L"), ("Hazards", "Wildfire", "TD|L"),
    ("CBRN", "Expedient", "C|L"), ("CBRN", "Hazardous materials", "D|L"),
    ("Food", "Food preservation", "DCRG|L"), ("Food", "Emergency food", "DC|L"), ("Food", "Cooking", "DC|E"),
    ("Food", "Beekeeping", "RG|N"), ("Food", "Aquaculture", "RG|N"), ("Food", "Draft", "RG|E"), ("Food", "Orchards", "RG|E"),
    ("Shelter", "Hazard-resistant", "DR|E"), ("Shelter", "Emergency", "DC|L"), ("Shelter", "Heating", "DCR|L"),
    ("Shelter", "Rigging", "R|E"), ("Shelter", "Trails", "RG|N"), ("Shelter", "Surveying", "RG|E"),
    ("Energy", "Wood heat", "DCR|E"), ("Energy", "Batteries", "DCR|E"), ("Energy", "Generators", "DC|E"),
    ("Energy", "Electrical fundamentals", "DCRG|L"), ("Energy", "The grid", "RG|N"), ("Energy", "Steam", "RG|N"),
    ("Energy", "Lighting", "CR|N"),
    ("Electronics", "Emergency & amateur", "DCR|E"), ("Electronics", "Field/tactical", "TDC|E"),
    ("Electronics", "Mesh", "TDC|E"), ("Electronics", "Weather radio", "TD|E"), ("Electronics", "Interoperability", "D|E"),
    ("Electronics", "Computing", "RG|N"), ("Electronics", "Preserving", "RG|E"), ("Electronics", "Cybersecurity", "D|N"),
    ("Electronics", "Lightning/EMP", "DC|E"), ("Electronics", "Wire telephony", "R|N"),
    ("Materials", "Hand tools", "CRG|E"), ("Materials", "Workshop", "CRG|E"), ("Materials", "Basic industrial", "CRG|E"),
    ("Materials", "Textiles", "CRG|E"), ("Materials", "Paper", "G|E"), ("Materials", "Geology", "RG|N"),
    ("Weather", "Weather encyclopedia", "TDCRG|E"), ("Weather", "Forecasting", "TDCR|E"), ("Weather", "Marine", "T|E"),
    ("Weather", "Climate data", "CRG|E"), ("Weather", "Post-catastrophe", "CR|E"),
    ("Science", "General encyclopedia", "TDCRG|E"), ("Science", "Languages", "RG|N"), ("Science", "Libraries", "G|N"),
    ("Science", "Teaching reading", "RG|E"),
    ("Governance", "Organising", "DC|E"), ("Governance", "Psychology", "TDC|E"), ("Governance", "Human rights", "CR|E"),
    ("Governance", "Religion", "G|N"), ("Governance", "History", "G|E"), ("Governance", "Camp", "DC|E"),
    ("Governance", "Vital records", "RG|E"), ("Governance", "Preserving records", "G|E"),
    ("Governance", "Volunteer", "DC|N"), ("Governance", "Founding", "RG|E"), ("Governance", "Community security", "C|E"),
    ("Governance", "Policing", "CR|E"),
]
HZ = {"T": "trip", "D": "disaster", "C": "collapse", "R": "rebuild", "G": "generations"}
PR = {"L": "life-critical", "E": "essential", "N": "enrichment"}

FROM_ARCHIVE = [  # (domain, topic, tags, note)
    ("Survival & fieldcraft", "Hunting, fishing & trapping regulations (state seasons, licences, hunter education law)", "T|N",
     "Archive: six Idaho Fish and Game season booklets plus Idaho/Oregon/Washington trapping statutes. State-issued, annual; not re-verified in this pass (re-download each season from the state agency)."),
    ("Survival & fieldcraft", "Trapping methods by species", "TC|N",
     "Archive: 23 AFWA Best Management Practices booklets (Association of Fish and Wildlife Agencies: an association of state agencies, not a government). No federal equivalent found; APHIS Wildlife Services technical series covers damage control only. Gap."),
    ("Hazards & disasters", "Unexploded ordnance & abandoned mines", "TD|E",
     "Archive: DoD 3Rs Explosives Safety guide; MSHA 'Stay Out, Stay Alive' and 2026 safety alert. Not re-verified in this pass."),
    ("Hazards & disasters", "Home fire safety & escape planning", "D|L",
     "Archive: U.S. Fire Administration sheets (smoke alarms, escape plan, high-rise, CO), several in Spanish. Not re-verified in this pass."),
    ("Emergency & trauma care", "Working-dog & pet emergency care", "TDC|N",
     "Archive: JTS K9 clinical practice guidelines (K9 CPG 1 and 02) and FDA pet-disaster page. JTS K9 CPGs are on the JTS index; not listed individually in sources.json."),
    ("Medicine without doctors", "Medicines & medical devices in a disaster (insulin storage, drugs after floods, pumps)", "DC|L",
     "Archive: FDA 'Insulin Storage and Switching Between Products in an Emergency' (2026-09-28), 'Safe Drug Use After a Natural Disaster' (2026-09-01), insulin-pump tips. Not re-verified in this pass."),
    ("Medicine without doctors", "Diving medicine", "T|N",
     "Archive: UK HSE MA1 (medical examination of divers). US Navy Diving Manual could not be reached (navsea.navy.mil blocked); CDC Yellow Book 2026 has a decompression-illness chapter (in sources.json)."),
    ("Electronics, radio & computing", "TAK / ATAK operation", "TD|E",
     "Archive: ATAK-CIV User Guide v5.5 (2025-07-17) and Supplemental Icon Glossary (TAK Product Center, a US government office). Not re-verified in this pass."),
    ("Electronics, radio & computing", "Amateur-radio licence exam preparation", "DCR|N",
     "Archive: NCVEC Technician question pool (2026-02-19). NCVEC is not a government body (FCC delegates the pools to it); gap by the owner's rule."),
    ("Electronics, radio & computing", "Consumer device repair (phones, laptops, appliances)", "DCR|N",
     "Archive: iFixit ZIM (non-government, CC BY-NC-SA). No government repair-guide library exists; gap."),
    ("Food & agriculture", "Wildlife damage management (beaver, coyote, rodents around crops and stock)", "CR|N",
     "Archive: USDA APHIS Wildlife Services 'Wildlife Damage Management Technical Series' (Beavers, Coyotes) and risk assessments. Not re-verified in this pass."),
    ("Shelter, construction & civil works", "Home weatherization & leak repair", "DR|N",
     "Archive: DOE 'Whole-House Weatherization' (2025-03-31), EPA WaterSense leak detection (2023-11). DOE Energy Saver pages were 404 on 2026-12-02 (see findings): the archived copies may be the only ones left."),
    ("Science, mathematics & education", "Non-English editions (Spanish first)", "TDCRG|E",
     "Archive: Spanish MedlinePlus, FEMA, USFA, FDA and NWS sheets. Cross-cutting: most federal consumer pages have Spanish editions (MedlinePlus Spanish ZIM 2024-12, Ready.gov Spanish ZIM exist on Kiwix)."),
    ("Governance, law, security & community", "State constitution & state law", "CRG|N",
     "Archive: Constitution of the State of Idaho (2026-11-26). State-specific; take the owner's state legislature edition."),
    ("Governance, law, security & community", "Physical fitness & conditioning", "TDCR|N",
     "Archive: FM 7-22 Holistic Health and Fitness (2020), ATP 6-22.5 (2016). HHS Physical Activity Guidelines are in sources.json where verified."),
]

def load():
    parts = {}
    for f in glob.glob(os.path.join(HERE, "*.json")):
        b = os.path.basename(f)
        parts[b[:2]] = json.load(open(f, encoding="utf-8"))
    return parts

def tags(dom, top):
    t = DEFAULT[dom]
    for d, p, v in OVERRIDE:
        if dom.startswith(d) and top.startswith(p):
            t = v
    return t

def tagtext(t):
    h, p = t.split("|")
    return "[" + ", ".join(HZ[c] for c in h) + "] **" + PR[p] + "**"

def main():
    parts = load()
    # canonical topics
    canon = collections.OrderedDict((d, []) for d in DOMAINS)
    subs = {}
    def canon_topic(dom, top):
        lst = canon[dom]
        for i, c in enumerate(lst):
            if c == top: return c
            if c.startswith(top) or top.startswith(c):
                longer = c if len(c) >= len(top) else top
                if longer != c:
                    lst[i] = longer
                    if (dom, c) in subs: subs[(dom, longer)] = subs.pop((dom, c))
                return longer
        lst.append(top); return top
    def split(path):
        p = [x.strip() for x in path.split(" / ")]
        dom = p[0]; rest = p[1:]
        if len(rest) > 1 and rest[1] in ("local government", "displaced people"):
            rest = [rest[0] + " / " + rest[1]] + rest[2:]
        top = rest[0] if rest else "General"
        if top == "(all Army manuals)": top = "Survival priorities & psychology"
        sub = " / ".join(rest[1:]) if len(rest) > 1 else ""
        return dom, top, sub
    for k in ORDER:
        if k not in parts: continue
        for key, v in parts[k].get("subtopics", {}).items():
            dom, top, _ = split(key)
            if dom not in canon: continue
            top = canon_topic(dom, top)
            cur = subs.setdefault((dom, top), [])
            for s in v:
                if s not in cur: cur.append(s)
    src = []; seen = {}
    for k in ORDER:
        if k not in parts: continue
        for s in parts[k]["sources"]:
            dom, top, sub = split(s["topic"])
            if dom not in canon:
                raise SystemExit("unknown domain " + dom)
            top = canon_topic(dom, top)
            s = dict(s); s["_dom"], s["_top"], s["_sub"] = dom, top, sub
            s["topic"] = " / ".join(x for x in (dom, top, sub) if x)
            key = (s["url"].rstrip("/").lower(), re.sub(r"\W+", "", s["title"].lower())[:30])
            if key in seen:
                o = seen[key]
                if s["verified"] and not o["verified"]:
                    src[src.index(o)] = s; seen[key] = s
                continue
            seen[key] = s; src.append(s)
    # re-resolve canonical names after late renames
    for s in src:
        s["_top"] = canon_topic(s["_dom"], s["_top"])
        s["topic"] = " / ".join(x for x in (s["_dom"], s["_top"], s["_sub"]) if x)
    src.sort(key=lambda s: (DOMAINS.index(s["_dom"]), canon[s["_dom"]].index(s["_top"]), 0 if s["role"] == "encyclopedia" else 1))
    FIELDS = ["topic", "role", "issuer", "issuerType", "title", "pubNumber", "edition", "supersedes", "url",
              "verified", "format", "sizeMB", "offline", "licence", "why"]
    out = [{f: s[f] for f in FIELDS} for s in src]
    json.dump(out, open(os.path.join(OUT, "sources.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump([{"title": s["title"], "url": s["url"], "verified": s["verified"], "evidence": s["evidence"]} for s in src],
              open(os.path.join(OUT, "sources-evidence.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    n = len(src); nv = sum(1 for s in src if s["verified"])
    nsn = sum(1 for s in src if s["verified"] and s["evidence"].lower().lstrip().startswith("search"))
    neric = sum(1 for s in src if s["verified"] and "eric.ed.gov" in s["url"])
    ntop = sum(len(v) for v in canon.values()); nsub = sum(len(v) for v in subs.values())
    by_type = collections.Counter(s["issuerType"] for s in src)
    by_role = collections.Counter(s["role"] for s in src)
    gapsrc = [s for s in src if str(s["offline"]).startswith("GAP")]
    capture = [s for s in src if not str(s["offline"]).startswith("GAP") and re.search(r"captur|scrape|zimit|save the page|mirror the", str(s["offline"]), re.I) and "PDF" not in s["format"]]
    big = sorted([s for s in src if isinstance(s["sizeMB"], (int, float)) and s["sizeMB"] >= 300], key=lambda s: -s["sizeMB"])

    W = io.StringIO()
    def w(x=""): W.write(x + "\n")
    hand = open(os.path.join(HERE, "HAND.md"), encoding="utf-8").read()
    sect = dict(re.findall(r"<<<(\w+)>>>\n(.*?)(?=\n<<<|\Z)", hand, re.S))
    def esc(x): return str(x).replace("|", "/").replace("\n", " ")
    def short(x, k): x = esc(x); return x if len(x) <= k else x[:k - 1] + "…"

    w("# BASTION knowledge map (Fable lane, kb-research-1)")
    w()
    w("Checked 2026-12-02 and 2026-12-03. Companion file: `sources.json` (one object per source, the brief's schema); "
      "`sources-evidence.json` records, for each source, what was seen and how (fetched page or issuer-domain search result).")
    w()
    w("## Counts")
    w()
    w(f"- Domains: {len(DOMAINS)}. Topics: {ntop} (plus {len(FROM_ARCHIVE)} added from the archive check). Subtopics: {nsub}.")
    w(f"- Sources: {n}; verified on the issuer's own site: {nv}; not verified (`verified: false`): {n - nv}.")
    w(f"- Of the verified, {nsn} rest on a search result from the issuer's domain (edition seen in the result, page not opened), "
      f"and {neric} are Peace Corps or literacy manuals verified on ERIC (the US Department of Education's index), not on the author agency's own site.")
    w(f"- By role: encyclopedia {by_role['encyclopedia']}, authoritative guide {by_role['authoritative-guide']}.")
    w("- By issuer type: " + ", ".join(f"{k} {v}" for k, v in by_type.most_common()) + ".")
    w(f"- Phone-only check: {len(gapsrc)} sources have no offline form (marked `GAP` in `offline`); about {len(capture)} web sites or pages have no PDF or ZIM and must be captured on a PC before they can go on the phone.")
    w()
    w(sect["READ"])
    w()
    w("## 1. Topic tree")
    w()
    w("Format: topic, [horizons], priority, number of sources (verified/total). Subtopics follow as a list. "
      "Topics marked `from-archive` were added by the coverage check in section 7.")
    for d in DOMAINS:
        w(); w(f"### {d}"); w()
        for t in canon[d]:
            ss = [s for s in src if s["_dom"] == d and s["_top"] == t]
            if t == "Specialist references":
                w(f"- **Specialist references** (pocket guides, job aids, data tables; see section 2): {sum(1 for s in ss if s['verified'])}/{len(ss)}")
                continue
            w(f"- **{t}** {tagtext(tags(d, t))}: {sum(1 for s in ss if s['verified'])}/{len(ss)}")
            sb = subs.get((d, t), [])
            if not sb:
                sb = sorted({s["_sub"] for s in ss if s["_sub"]})
            if sb: w("  - " + "; ".join(esc(x) for x in sb))
        for (fd, ft, tg, note) in FROM_ARCHIVE:
            if fd == d:
                w(f"- **{ft}** {tagtext(tg)} `from-archive`: 0/0")
                w(f"  - {note}")
    w()
    w("## 2. Specialist references (owner addendum, 2026-12-02)")
    w()
    w(sect["SPECIALIST"])
    w()
    for d in DOMAINS:
        ss = [s for s in src if s["_dom"] == d and s["_top"] == "Specialist references"]
        if not ss: continue
        w(f"### {d}"); w()
        w("| Niche | Reference | Issuer | Edition | Verified | On the phone |")
        w("|---|---|---|---|---|---|")
        for s in ss:
            num = f" ({esc(s['pubNumber'])})" if s["pubNumber"] else ""
            w(f"| {short(s['_sub'], 60)} | {short(s['title'], 110)}{short(num, 50)} | {short(s['issuer'], 45)} | {short(s['edition'], 70)} | {s['verified'] or 'no'} | {short(s['offline'], 150)} |")
        w()
    w("## 3. Phone-only check")
    w()
    w(sect["PHONE"])
    w()
    w("### Sources with no offline form (gaps)"); w()
    for s in gapsrc:
        w(f"- **{short(s['title'], 100)}** ({short(s['issuer'], 50)}): {short(s['offline'], 260)}")
    w()
    w("### Largest items (300 MB and over)"); w()
    for s in big:
        w(f"- {s['sizeMB']:,.0f} MB: {short(s['title'], 110)} ({short(s['format'], 30)})")
    w()
    w("## 4. Sources per topic")
    w()
    w("One line per source: role (E encyclopedia, G authoritative guide), title, number, issuer, edition, verified date or `no`. "
      "Full details, URLs, sizes, licences and reasons are in `sources.json`.")
    for d in DOMAINS:
        w(); w(f"### {d}")
        for t in canon[d]:
            ss = [s for s in src if s["_dom"] == d and s["_top"] == t]
            if not ss or t == "Specialist references": continue
            w(); w(f"**{t}**"); w()
            for s in ss:
                num = f" [{short(s['pubNumber'], 45)}]" if s["pubNumber"] else ""
                it = "" if s["issuerType"] == "us-federal" else f" ({s['issuerType']})"
                w(f"- {'E' if s['role'] == 'encyclopedia' else 'G'}: {short(s['title'], 120)}{num}. {short(s['issuer'], 60)}{it}. {short(s['edition'], 80)}. Verified: {s['verified'] or 'no'}.")
    w()
    w("## 5. Gaps: topics with no adequate government source")
    w()
    w(sect["GAPS"])
    w()
    for k in ORDER:
        if k not in parts: continue
        for g in parts[k].get("gaps", []):
            if isinstance(g, str): w(f"- {esc(g)}"); continue
            w(f"- **{esc(g.get('topic', ''))}**: {esc(g.get('problem', ''))}")
            if g.get("bestNonGovernment"): w(f"  - Best free non-government option (**not for inclusion without the owner's OK**): {esc(g['bestNonGovernment'])}")
            if g.get("note"): w(f"  - Note: {esc(g['note'])}")
    w()
    w("## 6. Main findings")
    w()
    w(sect["FINDINGS"])
    w()
    w("## 7. Coverage check against the archive (`tools/archive/2026-12-02/index/TOPICS.md`)")
    w()
    w(sect["ARCHIVE"])
    w()
    w("## 8. Coverage check against the frameworks")
    w()
    w(sect["FRAMEWORKS"])
    w()
    w("## 9. Method and limits")
    w()
    w(sect["METHOD"].replace("{N}", str(n)).replace("{NV}", str(nv)).replace("{NSN}", str(nsn)).replace("{NERIC}", str(neric)))
    w()
    w("## Appendix: all findings recorded during verification")
    w()
    w("Unedited notes from each verification pass (supersessions, moved or dead hosts, licence statements, what could not be checked).")
    names = {"A-": "Emergency & trauma care", "B-": "Medicine without doctors", "C-": "Public health, water & sanitation",
             "D-": "Hazards; CBRN", "E-": "Survival; transport & navigation", "F-": "Food & agriculture",
             "G-": "Construction; materials (first part)", "G2": "Construction; materials (completion)",
             "H-": "Energy; electronics & radio", "I-": "Weather & earth; science & education",
             "J-": "Governance & community", "S1": "Specialist references: medical, hazard, navigation",
             "S2": "Specialist references: agriculture, engineering, communications, science, governance"}
    for k in ORDER:
        if k not in parts or not parts[k].get("findings"): continue
        w(); w(f"### {names[k]}"); w()
        for f in parts[k]["findings"]:
            w("- " + esc(f if isinstance(f, str) else json.dumps(f, ensure_ascii=False)))
    open(os.path.join(OUT, "knowledge-map.md"), "w", encoding="utf-8").write(W.getvalue())
    json.load(open(os.path.join(OUT, "sources.json"), encoding="utf-8"))
    print("domains", len(DOMAINS), "topics", ntop, "subtopics", nsub, "sources", n, "verified", nv, "snippet", nsn, "eric", neric,
          "gapsrc", len(gapsrc), "capture", len(capture), "gaps", sum(len(parts[k].get('gaps', [])) for k in parts),
          "spec", sum(1 for s in src if s['_top'] == 'Specialist references'), by_type, by_role)
    for d in DOMAINS: print(len(canon[d]), d)

main()
