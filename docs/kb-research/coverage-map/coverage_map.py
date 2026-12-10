"""Build the offline BASTION library coverage map from a read-only kit."""
import argparse
import csv
import json
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, urlunsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESEARCH = ROOT / "docs/kb-research"
APP = ROOT / "android/app/src/main"
OLD_INDEX = ROOT / "tools/archive/2026-12-02/index"
DOCS = {".pdf", ".epub", ".md", ".markdown", ".txt", ".html", ".htm"}
DATA = {".7z", ".csv", ".gz", ".json", ".tif", ".tiff", ".xlsx", ".zip"}
FIELD_FIRST = (1, 6, 2, 5, 20, 7, 8, 9, 3, 4, 22, 24, 26, 36)
FIELD_DOMAINS = set(FIELD_FIRST)
FIELD_TOPIC_ORDER = {
    1: ("Emergency shelter", "Thermoregulation", "Emergency signaling", "Emergency evacuation",
        "Wilderness navigation", "Fire safety and heat management", "Cold-weather survival",
        "Wilderness survival", "Search and rescue", "Disaster preparedness"),
    6: ("First aid", "Emergency medical care", "Trauma medicine", "Wilderness medicine",
        "Infection control", "Medication safety", "Healthcare in resource-limited environments",
        "Sterilization", "Community healthcare", "Medical equipment maintenance"),
    2: ("Water purification and filtration", "Waterborne disease prevention", "Water storage and distribution",
        "Water quality testing", "Personal and communal hygiene", "Latrines and septic systems",
        "Rainwater harvesting", "Gravity-fed water systems", "Well construction and maintenance"),
    5: ("Food safety", "Foodborne illnesses", "Food rationing", "Long-term food storage", "Infant nutrition",
        "Canning", "Dehydration", "Poisonous plant and fungi identification", "Cooking",
        "Macronutrients and micronutrients"),
    20: ("Off-grid energy systems", "Battery technologies", "Photovoltaic energy", "Energy conservation",
         "Human power", "Energy efficiency", "Microgrids", "Hydroelectric power", "Wind energy",
         "Solar thermal energy"),
}
TRUSTED = {"OWN", "OFFICIAL", "REFERENCE"}
GOVERNMENT = {"us-federal", "us-state", "foreign-government", "intergovernmental",
              "us-federal (contractor-prepared)"}
TIER_ORDER = {tier: i for i, tier in enumerate(
    ("OWN", "OFFICIAL", "REFERENCE", "HISTORIC", "FORUM", "UNRATED"))}
STATES = ("covered", "thin", "missing")
MAX_DOCUMENTS = 4
FIELD_ZIMS = ("appropedia_", "energypedia_", "ifixit_", "medlineplus.gov_",
              "nhs.uk_", "wikipedia_en_medicine_", "wwwnc.cdc.gov_")
# These goal labels combine distinct subjects. A match on just one reviewed alias
# is useful evidence, but it cannot establish the coverage call on its own.
PARTIAL_ALIAS_TOPICS = {
    "Fire safety and heat management", "Orienteering and cartography",
    "Flood, earthquake, wildfire and volcanic hazards", "Equipment maintenance and repair",
    "Well construction and maintenance", "Water purification and filtration",
    "Water storage and distribution", "Latrines and septic systems",
    "Personal and communal hygiene", "Seed saving and preservation",
    "Poisonous plant and fungi identification", "Macronutrients and micronutrients",
    "Nuclear energy principles and safety", "Pumps and pumping systems", "Vaccination science",
    "Gravity-fed water systems",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def parse_goal(path):
    domains = []
    levels = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        heading = re.fullmatch(r"### (\d+)\. (.+)", line)
        level = re.fullmatch(r"\* Level ([0-8]): (.+)", line)
        if heading:
            current = {"id": int(heading[1]), "name": heading[2], "topics": []}
            domains.append(current)
        elif line.startswith("### "):
            current = None
        elif current and line.startswith("* "):
            current["topics"].append(line[2:])
        elif level:
            levels[int(level[1])] = level[2]
    if [d["id"] for d in domains] != list(range(1, 41)) or set(levels) != set(range(9)):
        raise ValueError("Expected the library goal's 40 numbered domains and levels 0–8")
    return domains, levels


def parse_tier_rules(path):
    code = path.read_text(encoding="utf-8").split("private val ZIM_RULES:", 1)[1]
    code = code.split("/** Tier of a ZIM", 1)[0]
    rules = [
        (re.compile(json.loads(literal), re.IGNORECASE), tier)
        for literal, tier in re.findall(r'Regex\(("(?:[^"\\]|\\.)*"), RegexOption.IGNORE_CASE\) to (\w+)', code)
    ]
    if not rules or len(rules) != code.count("Regex("):
        raise ValueError("Could not read every SourceTier ZIM rule")
    return rules


def zim_tier(name, rules):
    return next((tier for pattern, tier in rules if pattern.search(name)), "UNRATED")


def doc_tier(path, dest, register_tier, historic):
    filename = PurePosixPath(dest or path).name
    if filename in historic:
        return "HISTORIC"
    if (dest or path).startswith("docs/reference/"):
        return "REFERENCE"
    if dest or path.startswith("docs/"):
        return "OWN"
    if register_tier == "reference":
        return "REFERENCE"
    if register_tier == "own":
        return "OWN"
    return "UNRATED"


def normalize(text):
    return " ".join(re.findall(r"[^\W_]+", text.casefold().replace("’", "'"), re.UNICODE))


def title_key(text):
    return " ".join(text.lower().replace("_", " ").split())


def terms(text):
    """Individual goal labels remain intact unless a reviewed alias is provided."""
    return normalize(text).split()


def web_url(url):
    if not isinstance(url, str) or any(c.isspace() for c in url):
        return None
    parsed = urlsplit(url)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        return None
    return urlunsplit((parsed.scheme, parsed.netloc.lower(), parsed.path.rstrip("/"),
                       parsed.query, ""))


def catalog(archive_index):
    """Metadata by relative kit path, plus notices on files in the build manifest."""
    manifests = read_json(ROOT / "tools/kit-manifest.json")["items"]
    libraries = read_json(RESEARCH / "library/manifest.json")["files"]
    register = read_json(ROOT / "tools/kit/sources.json")["entries"]
    capture = read_json(RESEARCH / "library/webcap.json")["sites"].values()
    zims = read_json(RESEARCH / "library/zims.json")["zims"]
    kiwix = {r["file"]: r for r in read_json(RESEARCH / "kiwix-catalog.json")["entries"]}
    old_zims = read_json(OLD_INDEX / "topics/zim.json")
    old_files = {r["source"].removeprefix("tools/kit/"): r for r in archive_index
                 if r["source"].startswith("tools/kit/")}
    by_hash = {r["sha256"]: r for r in register if r.get("sha256")}
    issuers = {r["id"]: r.get("issuerType") for r in read_json(RESEARCH / "merged-sources.json")}
    gapfill = {f"GF-{r['id']}": r for r in read_json(RESEARCH / "gapfill/gapfill.json")}
    metadata = {}
    for r in manifests:
        metadata[r["file"]] = {**r, "key": "kit manifest title"}
    for path, r in old_files.items():
        rec = r.get("register") or {}
        if path.startswith("docs/") or r["category"] == "zim":
            metadata[path] = {**metadata.get(path, {}), **rec, "bytes": r["bytes"], "sha256": r["sha256"]}
            if path.startswith("docs/"):
                metadata[path]["key"] = "kit document register title"
    for r in libraries:
        if r["status"] == "ok":
            path = "library/files/" + r["file"]
            gap = gapfill.get(r["id"], {})
            issuer_type = issuers.get(r["id"]) or gap.get("publisherType")
            expected_tier = None
            if issuer_type:
                expected_tier = "own" if issuer_type in GOVERNMENT else "reference"
            metadata[path] = {
                "tier": expected_tier, "publisher": gap.get("publisher"), "licence": gap.get("licence"),
                **r, **by_hash.get(r["sha256"], {}),
                "library_id": r["id"], "key": "library manifest or register title",
            }
    for r in zims:
        if r["status"] == "ok":
            metadata["library/zim/" + r["file"]] = {**r, "key": "Kiwix catalogue title"}
    for r in capture:
        if r.get("zimCheck") == "ok":
            metadata["library/web/" + r["zim"]] = {
                **r, "title": r["name"], "key": "web capture register title"}
    for path, r in metadata.items():
        name = PurePosixPath(path).name
        if name.endswith(".zim") and "seeds" not in r:
            old = old_zims.get("files/zim/" + name, {}).get("meta", {})
            entry = kiwix.get(name, {})
            r["title"] = old.get("Title") or entry.get("title") or r.get("title")
            r["publisher"] = old.get("Creator") or r.get("publisher")
            r["description"] = old.get("Description") or entry.get("summary")
            r["key"] = "ZIM metadata title" if old else "Kiwix catalogue or kit manifest title"
    return metadata, manifests


def files_in(kit):
    for path in kit.glob("*.zim"):
        if path.is_file():
            yield path
    for directory in ("docs", "library/files", "library/zim", "library/web"):
        for path in (kit / directory).rglob("*"):
            suffix = path.suffix.lower()
            if suffix in DOCS | {".zim"} or directory == "library/files" and suffix in DATA:
                if path.is_file():
                    yield path


def inventory(kit, metadata, plan, rules, historic):
    items = {}
    planned = {r["pc"]: r for r in plan["items"]}
    retired = {r["file"].replace("\\", "/") for r in plan["retired"]}
    retired_zims = {PurePosixPath(r["file"]).name for r in plan["retiredZims"]}
    for path in sorted(files_in(kit)):
        relative = path.relative_to(kit).as_posix()
        meta = metadata.get(relative, {})
        size = path.stat().st_size
        phone = planned.get(relative, {})
        dest = phone.get("phone") if phone.get("bytes") == size else None
        digest = meta.get("sha256") if size == meta.get("bytes") else None
        if dest:
            digest = phone["sha256"]
        kind = "zim" if path.suffix.lower() == ".zim" else (
            "document" if path.suffix.lower() in DOCS else "data")
        tier = zim_tier(path.name, rules) if kind == "zim" else (
            doc_tier(relative, dest, meta.get("tier"), historic) if kind == "document" else None)
        status = "superseded" if relative in retired or path.name in retired_zims else "in inventory"
        item = {"path": relative, "bytes": size, "kind": kind, "tier": tier,
                "title": meta.get("title") or path.stem, "status": status}
        for key in ("edition", "publisher", "description", "licence"):
            if meta.get(key):
                item[key] = meta[key]
        if dest:
            item["phone_plan_path"] = dest
        if digest:
            item["catalogue_sha256"] = digest
        ids = sorted(set(filter(None, [meta.get("library_id"), *meta.get("sources", []),
                                      *(r["id"] for r in meta.get("seeds", []))])))
        if ids:
            item["source_ids"] = ids
        items[relative] = item
    return items


def make_hit(path, title, kind, direct, locator=None):
    hit = {"item": path, "label": title, "kind": kind, "direct": direct}
    if locator:
        hit["locator"] = locator
    return hit


def title_evidence(kit, items, metadata, archive):
    """Index significant title terms; retain only one evidence pointer per file and topic."""
    evidence = defaultdict(list)

    def add(hit, normalized=None):
        words = (normalized or normalize(hit["label"])).split()
        for word in set(words):
            evidence[word].append((words, hit))

    active = {}
    for path, item in items.items():
        if item["status"] == "superseded":
            continue
        if digest := item.get("catalogue_sha256"):
            active[digest] = min(active.get(digest, path), path)
        meta = metadata.get(path, {})
        if item["kind"] in {"document", "data"}:
            registered = meta.get("title")
            add(make_hit(path, item["title"], meta.get("key", "document filename"),
                         bool(registered) and item["kind"] == "document"))
            if registered and normalize(registered) != normalize(PurePosixPath(path).stem):
                add(make_hit(path, PurePosixPath(path).stem, "document filename", False))
            if Path(path).suffix.lower() in {".md", ".markdown"} and item["bytes"] <= 1_000_000:
                for n, line in enumerate((kit / path).read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
                    heading = re.fullmatch(r" {0,3}#{1,6} +(.{3,150}?) *#* *", line)
                    if heading:
                        add(make_hit(path, heading[1], "Markdown heading", True, f"line {n}"))
        else:
            add(make_hit(path, item["title"], meta.get("key", "ZIM filename"), False))
            for seed in meta.get("seeds", []):
                add(make_hit(path, seed["title"], "web capture seed title", False, seed["url"]))

    old_docs = {}
    for r in archive:
        if r["category"] in {"kit-docs", "kit-docs-reference"}:
            name = PurePosixPath(r["source"]).name
            if name in old_docs:
                old_docs[name] = None  # The topic TSV identifies documents by basename only.
            else:
                old_docs[name] = active.get(r["sha256"])
    with (OLD_INDEX / "topics.tsv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            path = old_docs.get(row["source"])
            label, method = row["topic"], row["method"]
            if (path and 3 <= len(label) <= 150 and not re.match(r"^\s*\([a-z0-9]+\)", label)
                    and method in {"outline", "contents", "headings", "markdown"}):
                label_without_number = re.sub(r"^(chapter|appendix|part|section) [\w.]+\s*[-:.]\s*", "", label,
                                              flags=re.IGNORECASE)
                add(make_hit(path, label, f"archived document {method}", method != "headings",
                             "PDF page " + row["page"] if row["page"] else None),
                    normalize(label_without_number))
    return evidence


def match(words, phrase):
    width = len(phrase)
    return any(words[i:i + width] == phrase for i in range(len(words) - width + 1))


def coverage_call(hits):
    if any(h["direct"] and h["tier"] in TRUSTED for h in hits):
        return "covered"
    return "thin" if hits else "missing"


def domain_call(subtopics):
    calls = {entry["coverage"] for entry in subtopics}
    if len(calls) == 1:
        return calls.pop()
    return "thin"


def rank_hit(hit):
    return (not hit["direct"], TIER_ORDER.get(hit["tier"], len(TIER_ORDER)),
            hit["kind"] == "document filename", not hit["exact"], hit["item"],
            hit["kind"], hit["label"], hit.get("locator", ""))


def find_hits(topic, aliases, items, index, db, zims):
    hits = {}
    for variant in [topic, *aliases]:
        phrase = terms(variant)
        for words, evidence in index[phrase[0]]:
            if not match(words, phrase):
                continue
            exact = words == phrase
            # A one-word match inside a larger title needs a reviewed, more specific alias.
            if len(phrase) == 1 and not exact:
                continue
            partial = variant != topic and topic in PARTIAL_ALIAS_TOPICS
            hit = {**evidence, "exact": exact, "matched_as": variant, "tier": items[evidence["item"]]["tier"],
                   "direct": evidence["direct"] and not partial}
            if partial:
                hit["scope_note"] = "Title or heading matches part of the compound topic."
            if hit["item"] not in hits or rank_hit(hit) < rank_hit(hits[hit["item"]]):
                hits[hit["item"]] = hit
        if db:
            row = db.execute("select zim from titles where t = ?", (title_key(variant),)).fetchone()
            if row and (path := zims.get(row[0])):
                hit = {**make_hit(path, title_key(variant), "indexed ZIM entry title", False),
                       "exact": True, "matched_as": variant, "tier": items[path]["tier"]}
                if path not in hits or rank_hit(hit) < rank_hit(hits[path]):
                    hits[path] = hit
    return sorted(hits.values(), key=rank_hit)


def distinct_hits(hits, items):
    best = []
    seen = set()
    for hit in hits:
        item = items[hit["item"]]
        key = (item["kind"], normalize(hit["label"]))
        identity = item.get("catalogue_sha256") or hit["item"]
        if key not in seen and identity not in seen:
            seen.update((key, identity))
            best.append(hit)
    return best


def candidate_pool(items, metadata):
    active = [path for path, item in items.items() if item["status"] == "in inventory"]
    present_ids = {i for path in active for i in items[path].get("source_ids", [])}
    present_titles = {normalize(items[path]["title"]) for path in active}
    present_urls = {web_url(metadata.get(path, {}).get("url")) for path in active}
    present_urls.update(web_url(seed["url"]) for path in active
                        for seed in metadata.get(path, {}).get("seeds", []))
    source_rows = read_json(RESEARCH / "gapfill/gapfill.json")
    candidates = []
    for row in source_rows:
        if row["verdict"] != "include" or row["share"] != "yes":
            continue
        licence = row["licence"]
        url = web_url(row.get("download")) or web_url(row.get("editionSource"))
        if (not licence or not url or "not read" in licence.casefold() or "not opened" in licence.casefold()
                or normalize(row["title"]) in present_titles or url in present_urls
                or present_ids.intersection({"GF-" + row["id"], *(row.get("sourceIds") or [])})):
            continue
        if row.get("format") == "ZIM" or row["id"].startswith(("wikipedia-", "wikibooks-", "wikiversity-")):
            continue
        candidates.append({
            "id": row["id"], "title": row["title"], "publisher": row["publisher"],
            "licence_as_recorded": licence, "url": url, "licence_evidence": row.get("licenceQuote"),
            "source_register": "docs/kb-research/gapfill/gapfill.json",
        })
    for row in read_json(RESEARCH / "merged-sources.json"):
        licence = row.get("licence") or ""
        small = licence.casefold()
        url = web_url(row.get("url"))
        if (row["id"] in present_ids or not url or url in present_urls
                or normalize(row["title"]) in present_titles
                or row.get("link", {}).get("status") != "ok" or row["issuerType"] != "us-federal"
                or not re.search(r"public domain|public-domain", small)
                or re.search(r"not redistributable|permission needed|unclear|not stated", small)
                or not re.search(r"pdf|epub|csv|download|data", row["format"], flags=re.IGNORECASE)):
            continue
        candidates.append({
            "id": row["id"], "title": row["title"], "publisher": row["issuer"],
            "licence_as_recorded": licence, "url": url,
            "source_register": "docs/kb-research/merged-sources.json",
        })
    return candidates


def candidates_for(topic, aliases, candidates, explicit):
    ranked = []
    for candidate in candidates:
        name = terms(candidate["title"])
        matches = [
            len(terms(variant)) for variant in [topic, *aliases]
            if len(terms(variant)) >= 2 and match(name, terms(variant))
        ]
        if candidate["id"] in explicit or matches:
            ranked.append((candidate["id"] not in explicit, -max(matches, default=0),
                           candidate["id"], candidate))
    selected = {}
    for _, _, _, candidate in sorted(ranked):
        selected.setdefault(candidate["url"], candidate)
    return list(selected.values())[:2]


def gap_sort_key(gap):
    domain, topic = gap["domain"], gap["topic"]
    domain_rank = FIELD_FIRST.index(domain) if domain in FIELD_DOMAINS else len(FIELD_FIRST)
    field_topics = FIELD_TOPIC_ORDER.get(domain, ())
    topic_rank = field_topics.index(topic) if topic in field_topics else len(field_topics)
    return domain_rank, topic_rank, gap["coverage"] != "missing", gap["id"]


def storage(items):
    size = sum(item["bytes"] for item in items)
    return {"files": len(items), "bytes": size, "GB": round(size / 1_000_000_000, 6)}


def select_field(domains, items):
    chosen = {path for path, item in items.items()
              if item.get("phone_plan_path") and item["status"] == "in inventory"
              and PurePosixPath(path).name.startswith(FIELD_ZIMS)}
    for domain in domains:
        if domain["id"] not in FIELD_DOMAINS:
            continue
        for topic in domain["topics"]:
            eligible = [
                h for h in topic["evidence"]
                if h["direct"] and h["tier"] in TRUSTED
                and items[h["item"]]["kind"] == "document"
                and items[h["item"]].get("phone_plan_path")
            ]
            chosen.update(h["item"] for h in eligible[:2])
    return sorted(chosen)


def build(kit):
    goal, levels = parse_goal(ROOT / "docs/library-goal.md")
    rules = parse_tier_rules(APP / "java/com/bastion/terminal/ai/SourceTier.kt")
    historic = set(read_json(APP / "assets/library/historic.json"))
    archive = read_json(OLD_INDEX / "manifest.json")["entries"]
    metadata, manifests = catalog(archive)
    plan = read_json(kit / "phone-plan.json")
    items = inventory(kit, metadata, plan, rules, historic)
    index = title_evidence(kit, items, metadata, archive)
    judgements = read_json(HERE / "topic-review.json")
    by_topic = {r["topic"]: r for r in judgements}
    if len(by_topic) != len(judgements):
        raise ValueError("Duplicate topic-review entries")
    unused = set(by_topic) - {topic for d in goal for topic in d["topics"]}
    if unused:
        raise ValueError(f"Topic review references unknown topics: {sorted(unused)}")
    candidates = candidate_pool(items, metadata)
    db_file = kit / "library-index/zim-titles.db"
    zims, domains, gaps = {}, [], []
    with closing(sqlite3.connect(db_file.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        indexed_zims = dict(db.execute("select file, titles from zims"))
        for path, item in sorted(items.items()):
            name = PurePosixPath(path).name
            if item["kind"] == "zim" and item["status"] == "in inventory" and name in indexed_zims:
                zims.setdefault(name, path)
        for domain in goal:
            subtopics = []
            number = domain["id"]
            for ordinal, topic in enumerate(domain["topics"], 1):
                review = by_topic.get(topic, {})
                aliases = review.get("aliases", [])
                hits = find_hits(topic, aliases, items, index, db, zims)
                # Domain 31 uses history/reference collection entries and general philosophy.
                if number == 31:
                    hits = [h for h in hits if h["kind"] == "indexed ZIM entry title"
                            and PurePosixPath(h["item"]).name.startswith(
                                ("wikipedia_", "wikibooks_", "wikisource_", "wikiversity_", "gutenberg_", "vikidia_"))
                            and "medicine_" not in h["item"]]
                call = coverage_call(hits)
                unique = distinct_hits(hits, items)
                direct = [h for h in unique if h["direct"] and h["tier"] in TRUSTED]
                weak = [h for h in unique if not (h["direct"] and h["tier"] in TRUSTED)]
                shown = direct + weak[:MAX_DOCUMENTS]
                contextual_levels = review.get("levels", []) if shown else []
                entry_levels = contextual_levels if call == "covered" else []
                for hit in shown:
                    if hit["direct"] and hit["tier"] in TRUSTED:
                        hit["levels"] = entry_levels
                topic_levels = entry_levels
                topic_id = f"{number:02d}.{ordinal:02d}"
                entry = {"id": topic_id, "topic": topic, "coverage": call, "levels": topic_levels,
                         "item_ids": sorted({h["item"] for h in shown}), "evidence": shown,
                         "matched_items": len(hits)}
                if contextual_levels:
                    entry["level_basis"] = review["basis"]
                    if not entry_levels:
                        entry["levels_with_thin_evidence"] = contextual_levels
                if call == "missing":
                    entry["evidence_note"] = "No qualifying title, heading or archive seed match in the scanned holdings."
                subtopics.append(entry)
                if call != "covered":
                    options = [] if number == 31 else candidates_for(
                        topic, aliases, candidates, review.get("candidates", []))
                    gap = {"id": topic_id, "domain": number, "topic": topic, "coverage": call,
                           "candidates": options}
                    if not options:
                        gap["candidate_note"] = ("History and comparative reference only." if number == 31
                                                 else "No additional title-matched, share-cleared source identified offline.")
                    gaps.append(gap)
            domains.append({**domain, "topics": subtopics, "coverage": domain_call(subtopics),
                            "counts": {state: sum(r["coverage"] == state for r in subtopics) for state in STATES},
                            "levels": sorted({level for r in subtopics for level in r["levels"]}),
                            "counts_by_level": {
                                level: {
                                    "covered": sum(level in r["levels"] for r in subtopics),
                                    "thin": sum(level in r.get("levels_with_thin_evidence", []) for r in subtopics),
                                }
                                for level in levels
                            },
                            "item_ids": sorted({path for r in subtopics for path in r["item_ids"]})})

    gaps.sort(key=gap_sort_key)
    for rank, gap in enumerate(gaps, 1):
        gap["rank"] = rank
    field_paths = select_field(domains, items)
    current_plan = [item for item in items.values() if "phone_plan_path" in item]
    absent = [r["file"] for r in manifests if r["kind"] in {"reference", "doc"} and r["file"] not in items]
    return {
        "schema_version": 1,
        "goal": "docs/library-goal.md",
        "levels": levels,
        "method": {
            "covered": "A direct topic match in a registered document title or usable heading of an OWN, OFFICIAL or REFERENCE holding. This is topical presence at inventory depth.",
            "thin": "Only a title-level ZIM or capture signal, a filename, an inferred heading, or historic, forum or unrated evidence. Mixed calls also give a domain a thin rating.",
            "missing": "No match in the accessible metadata or indexes. Unindexed material may hold it.",
            "levels": "Reviewed estimates of the infrastructure a matched topic serves. Direct title or heading matches are assigned levels where reviewed; thin matches carry tentative level cues separately. Empty assignments mean undetermined. Level counts do not assume each topic applies to every level.",
            "evidence_limit": "All distinct direct matches plus up to four weaker references per topic. Matches with identical labels within a file kind or the same catalogue hash are represented once. The index keeps one ZIM per normalized title and can include redirects. Filename and seed evidence does not verify content.",
            "scope": "Kit root ZIMs, kit docs, and active library files, ZIMs and web captures. Known superseded items count in physical storage and are omitted from coverage. No content or currency adjudication.",
            "candidate_policy": "Up to two sources from the offline gap-fill register with share=yes, or from the prior reviewed federal source register with recorded public-domain terms and a successful link check. Local IDs, titles and URLs screen for existing holdings. Files and third-party rights require review at accession.",
            "tier_policy": "ZIM tiers follow Kotlin rule order. Document tiers use the shipped historic list and normal kit or phone placement. Unplanned holdings with a registered issuer have a projected placement tier via the existing phone-plan rules. Unclassified holdings are UNRATED.",
            "priority_order": list(FIELD_FIRST),
            "field_topic_order": FIELD_TOPIC_ORDER,
            "gap_ranking": "Field domain order, then the listed immediate field uses within each priority domain. For equally prioritized topics, missing precedes thin and goal order breaks ties.",
            "indexed_zims_available": sorted(zims),
            "unindexed_zims": sorted(path for path, item in items.items()
                                     if item["kind"] == "zim" and path not in zims.values()),
        },
        "storage": {
            "phone_field_subset": {**storage([items[path] for path in field_paths]), "items": field_paths,
                                   "basis": "Scenario using selected specialist ZIMs and up to two direct, phone-plan-eligible documents per topic in the field domains. A file is counted once."},
            "full_base_station_archive": {**storage(list(items.values())),
                                          "basis": "Physical payload of the inventoried current kit, including retained superseded files and archive datasets. Includes physical duplicates if stored under multiple paths.",
                                          "by_kind": {kind: storage([r for r in items.values() if r["kind"] == kind])
                                                      for kind in ("zim", "document", "data")}},
            "existing_phone_plan_payload_on_disk": {**storage(current_plan), "listed_files": len(plan["items"]),
                                                    "basis": "Matching path and size in the existing PC phone plan. Device storage was not inspected."},
            "excludes": ["apps", "embeddings and models", "maps managed outside the reading inventory",
                         "speech", "staging and dropped files", "working indexes and caches"],
        },
        "manifest_reference_files_absent": sorted(absent),
        "inventory": items,
        "domains": domains,
        "gaps": gaps,
    }


def write_summary(result, output):
    domains, gaps = result["domains"], result["gaps"]
    counts = Counter(r["coverage"] for d in domains for r in d["topics"])
    sizes = result["storage"]
    full = sizes["full_base_station_archive"]
    phone = sizes["phone_field_subset"]
    plan = sizes["existing_phone_plan_payload_on_disk"]
    lines = [
        "# BASTION kit library coverage",
        "",
        f"The offline inventory found **{counts['covered']} covered**, **{counts['thin']} thin** and "
        f"**{counts['missing']} missing** subtopics across {len(domains)} domains. These are title and heading "
        "findings. Missing means the checked evidence did not surface a match.",
        "",
        f"The field subset would use **{phone['GB']:.2f} GB** across {phone['files']:,} existing files. "
        f"The full current library payload is **{full['GB']:.2f} GB** across {full['files']:,} files. "
        f"The existing phone plan lists {plan['listed_files']:,} items and has {plan['files']:,} matching "
        f"local files totaling {plan['GB']:.2f} GB. Totals use decimal GB and exclude external map packs, "
        "models, apps and index overhead.",
        "",
        "## Field priorities",
        "",
        "| Domain | Covered | Thin | Missing | Assigned levels |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    by_number = {d["id"]: d for d in domains}
    for number in FIELD_FIRST[:5]:
        domain = by_number[number]
        count = domain["counts"]
        assigned = ", ".join(str(level) for level in domain["levels"]) or "Undetermined"
        lines.append(
            f"| {domain['name']} | {count.get('covered', 0)} | {count.get('thin', 0)} | "
            f"{count.get('missing', 0)} | {assigned} |")
    lines.extend(["", "First gaps in each of the five field priorities", ""])
    for number in FIELD_FIRST[:5]:
        examples = [r["topic"] for r in gaps if r["domain"] == number][:3]
        if examples:
            lines.append(f"- **{by_number[number]['name']}** — " + ", ".join(examples) + ".")
    lead_count = sum(bool(r["candidates"]) for r in gaps)
    lead_text = "one gap" if lead_count == 1 else f"{lead_count} gaps"
    first_lead = next((r for r in gaps if r["candidates"]), None)
    if first_lead:
        candidate = first_lead["candidates"][0]
        lines.extend(["", f"The first candidate for later review is **{candidate['title']}** "
                      f"for **{first_lead['topic']}**. [{candidate['publisher']}]({candidate['url']})"])
    lines.extend([
        "",
        f"The [coverage map](coverage-map-1.json) records the titles, headings, tiers and level assignments. "
        f"It lists {lead_text} with offline licence leads. "
        "The religion entries are restricted to history and reference.",
        "",
        "A direct document title or usable heading can establish topical coverage. A ZIM entry title or "
        "capture seed alone gives thin evidence. Scope, currency and suitability for field use require "
        "source review. Levels describe infrastructure served where the title or heading evidence supports "
        "an assignment.",
        "",
    ])
    output.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", required=True, type=Path, help="Path to the existing BASTION kit")
    parser.add_argument("--output", type=Path, default=HERE, help="Output directory")
    args = parser.parse_args()
    result = build(args.kit.resolve())
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "coverage-map-1.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    write_summary(result, args.output / "coverage-map-1.md")


if __name__ == "__main__":
    main()
