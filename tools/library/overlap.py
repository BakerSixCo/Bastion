"""Audit and build a source overlap map from the accepted library sections."""
from __future__ import annotations

import argparse
from calendar import monthrange
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import unicodedata


MEDICAL = frozenset({
    "first-aid", "trauma-care", "burns", "wound-care", "eye-injury", "cold-injury", "heat-illness",
    "altitude-illness", "envenomation", "drowning", "infection", "medicines", "obstetrics",
    "cbrn-medical", "triage", "caregiving",
})
STOP = frozenset("""
a an and are as at be by can could did do does for from had has have how if in into is it its may
more most no not of on one or other our should some such than that the their them then there these
they this those to under use was were what when where which who will with would you your
figure table section chapter page document publication appendix manual part used using
""".split())
MODEL_ID = "bge-small-en-v1.5/5c38ec7/openvino-cls-l2/512/v1"
CASES = Path(__file__).with_name("overlap-conflicts.json")
SIMILARITY = 0.83  # Initial floor; conflict locators are evaluation only.
MIN_TERMS = 2
LEXICAL_CANDIDATES = 64

# Verified against these bytes. This is comparison metadata, not a register edit.
CONTENT_DATES = json.loads(Path(__file__).with_name("overlap-content-dates.json").read_text(encoding="utf-8"))


def json_digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(data.encode("ascii")).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def word_list(value):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold())


def terms(value):
    return {w for w in word_list(value) if len(w) >= 3 and w not in STOP and w.isalpha()}


def contains(text, phrase):
    phrase = " ".join(word_list(phrase))
    if not phrase:
        raise ValueError("an empty conflict anchor is ambiguous")
    return f" {phrase} " in f" {' '.join(word_list(text))} "


def load_sections(path):
    indexed = {}
    with path.open(encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            section = json.loads(line)
            if (not section["doc"].startswith("docs/") or
                    not re.fullmatch(r"[a-f0-9]{64}", section["sha256"]) or
                    not section["pages"] or any(type(page) is not int or page < 1 for page in section["pages"]) or
                    not section["text"].strip()):
                raise ValueError("invalid PDF section provenance or text")
            # Include the input to the embedder and the original page locator.
            key = json_digest({name: section[name] for name in
                              ("doc", "sha256", "pages", "path", "kind", "text", "boxes")})
            indexed.setdefault(key, section)
    if not indexed:
        raise ValueError("section input is empty")
    return indexed


def model_text(section):
    return "\n".join((Path(section["doc"]).stem, " / ".join(section["path"]), section["text"]))


def database(path):
    connection = sqlite3.connect(path)
    with connection:
        connection.execute("CREATE TABLE IF NOT EXISTS vectors (model TEXT, id TEXT, data BLOB NOT NULL,"
                           " PRIMARY KEY (model, id))")
    return connection


def bge_scorer(model):
    mirror = Path(__file__).resolve().parents[1] / "retrieval-mirror"
    sys.path.insert(0, str(mirror))
    try:
        from context_models import OnnxScorer
        return OnnxScorer(model, "bge", device="NPU")
    finally:
        sys.path.pop(0)


def embed(args):
    import numpy as np

    records = load_sections(args.sections)
    connection = database(args.vectors)
    completed = {row[0] for row in connection.execute("SELECT id FROM vectors WHERE model=?", (MODEL_ID,))}
    pending = [(key, records[key]) for key in sorted(records.keys() - completed)]
    print(f"{len(records) - len(pending)} already embedded, {len(pending)} pending.", flush=True)
    if not pending:
        return
    scorer = bge_scorer(args.model)
    for start in range(0, len(pending), 8):
        batch = pending[start:start + 8]
        values = scorer.encode([model_text(section) for _, section in batch])[:, 0]
        scales = np.linalg.norm(values, axis=1, keepdims=True)
        if not np.isfinite(values).all() or not np.isfinite(scales).all() or (scales <= 0).any():
            raise ValueError("BGE returned an invalid embedding")
        values = (values / scales).astype("<f4", copy=False)
        with connection:
            connection.executemany("INSERT OR IGNORE INTO vectors VALUES (?,?,?)",
                                   [(MODEL_ID, pair[0], vector.tobytes()) for pair, vector in zip(batch, values)])
        if start % 512 == 0 or start + len(batch) == len(pending):
            print(f"Embedded {start + len(batch)}/{len(pending)} new sections.", flush=True)


def read_vectors(path, keys):
    import numpy as np

    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as connection:
        rows = connection.execute("SELECT id,data FROM vectors WHERE model=?", (MODEL_ID,))
        vectors = {key: np.frombuffer(value, dtype="<f4") for key, value in rows if key in keys}
    absent = keys - vectors.keys()
    if absent:
        raise ValueError(f"{len(absent)} input sections have no validated {MODEL_ID} embedding")
    if any(value.shape != (384,) or not np.isfinite(value).all() or
           not .98 <= float(value @ value) <= 1.02 for value in vectors.values()):
        raise ValueError("vector store contains invalid BGE small embeddings")
    return vectors


def lexical_edges(records, vectors, cosine_floor):
    vocabulary = defaultdict(set)
    by_key = {}
    for key, section in records.items():
        own = terms(" ".join(section["path"]) + " " + section["text"])
        by_key[key] = own
        for term in own:
            vocabulary[term].add(key)
    n = len(records)
    posting_cap = max(64, min(768, math.ceil(.025 * n)))
    weights = {term: math.log1p(n / len(postings)) for term, postings in vocabulary.items()
               if len(postings) <= posting_cap}
    visited = set()
    for key in sorted(records):
        counts = Counter()
        support = defaultdict(set)
        anchors = sorted(by_key[key] & weights.keys(), key=lambda term: (-weights[term], term))[:16]
        for term in anchors:
            for other in vocabulary[term]:
                if not (other == key or records[key]["doc"] == records[other]["doc"] or
                        records[key]["sha256"] == records[other]["sha256"]):
                    counts[other] += weights[term]
                    support[other].add(term)
        ranked = sorted((other for other in counts if len(support[other]) >= MIN_TERMS),
                        key=lambda other: (-counts[other], other))
        for other in ranked[:LEXICAL_CANDIDATES]:
            pair = tuple(sorted((key, other)))
            if pair in visited:
                continue
            visited.add(pair)
            cosine = float(vectors[key] @ vectors[other])
            if cosine >= cosine_floor:
                yield (*pair, round(cosine, 7), sorted(support[other]))


def complete_groups(keys, edges):
    """Prevent a shared general passage from bridging two different questions."""
    links = {tuple(sorted((a,b))) for a,b,_,_ in edges}
    parents = {key:key for key in keys}
    members = {key:{key} for key in keys}
    for left,right,similarity,shared in sorted(edges, key=lambda e: (-e[2],e[0],e[1])):
        a,b = parents[left], parents[right]
        if a == b or not all(tuple(sorted((i,j))) in links for i in members[a] for j in members[b]):
            continue
        if len(members[a]) < len(members[b]):
            a,b = b,a
        for marker in members[b]:
            parents[marker] = a
        members[a].update(members.pop(b))
    return [sorted(group) for group in members.values() if len(group) > 1]


def issuer_index(path):
    if path is None:
        return {}
    payload = read_json(path)
    collection = payload if isinstance(payload, list) else payload.get("entries", payload.get("documents", []))
    index = {}
    for observation in collection:
        digest = observation.get("sha256")
        name = observation.get("doc") or observation.get("file") or observation.get("phone")
        if name and digest:
            index[Path(name).name, digest] = observation
    return index


MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
MONTH_DATE = re.compile(
    r"\b(?:(\d{1,2})\s+)?"
    r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
    r"(?:\s+(\d{1,2}),?)?\s+(\d{4})\b", re.I,
)
ISO_DATE = re.compile(r"(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?")
NON_EDITION_DATE = re.compile(
    r"\b(?:reviewed|(?:last|next) review|review (?:date|due)|"
    r"(?:came|comes|coming) into (?:operation|effect|force)|effective|"
    r"(?:entered|enters|entering) into (?:force|effect))\b", re.I,
)
PRINTING = re.compile(r"\b(?:reprint(?:ed|ing)?|printing)\b", re.I)
REVISION = re.compile(r"\b(?:revised|revisions?)\b", re.I)
VOLUME_RANGE = re.compile(
    r"\bvol(?:ume)?s\.?\s+\d+\s*(?:[-‐‑‒–—]|to|through|and|&)\s*\d+\b", re.I,
)


def date_bounds(year, month=None, day=None):
    """Preserve the source's precision instead of filling in its missing digits."""
    try:
        year = int(year)
        if month is None:
            return date(year, 1, 1), date(year, 12, 31)
        month = int(month)
        if day is None:
            return date(year, month, 1), date(year, month, monthrange(year, month)[1])
        value = date(year, month, int(day))
        return value, value
    except ValueError:
        return None


def printed_interval(entry):
    text = ((entry.get("editionPrinted") or {}).get("text") or "").strip()
    # A date printed on one volume cannot date a multi-volume catalog entry.
    if any(VOLUME_RANGE.search(entry.get(key) or "") for key in ("title", "file")):
        return None
    if NON_EDITION_DATE.search(text) or (PRINTING.search(text) and not REVISION.search(text)):
        return None
    text = re.sub(r"[‐‑‒–—]", "-", text)
    # CFR edition headers use US month-day-year order, with a two-digit year in this register.
    match = re.fullmatch(r"(\d{1,2})-(\d{1,2})-(\d{2})\s+Edition", text, re.I)
    registered = ISO_DATE.fullmatch(entry.get("edition") or "")
    if match and registered and re.match(r"\d+ CFR\b", Path(entry.get("file", "")).name):
        month, day, short_year = match.groups()
        reference_year = int(registered[1])
        offset = (int(short_year) - reference_year + 50) % 100 - 50
        return date_bounds(reference_year + offset, month, day) if offset != -50 else None

    years = set(re.findall(r"\b(?:18|19|20)\d{2}\b", text))
    if len(years) != 1:
        return None
    year, = years
    intervals = set()
    for leading, month, trailing, found_year in MONTH_DATE.findall(text):
        if found_year != year:
            continue
        if leading and trailing:
            return None
        intervals.add(date_bounds(found_year, MONTHS.index(month[:3].lower()) + 1,
                                  leading or trailing or None))
    for match in re.finditer(r"\b(\d{4})-(\d{2})(?:-(\d{2}))?\b", text):
        if match[1] == year:
            intervals.add(date_bounds(*match.groups()))
    if intervals:
        return next(iter(intervals)) if len(intervals) == 1 else None
    return date_bounds(year)


def edition_interval(entry):
    verified = CONTENT_DATES.get(entry.get("sha256"))
    if verified:
        match = ISO_DATE.fullmatch(verified["date"] or "")
        return date_bounds(*match.groups()) if match else None
    if "edition-printed-differs" in entry.get("flags", []):
        return printed_interval(entry)
    match = ISO_DATE.fullmatch((entry.get("edition") or "").strip())
    return date_bounds(*match.groups()) if match else None


def is_review_due(interval, today):
    if interval is None:
        return True
    year = today.year - 5
    limit = date(year, today.month, min(today.day, monthrange(year, today.month)[1]))
    return interval[0] < limit


def classify_group(keys, records, by_source, observations, today):
    def values(key):
        section = records[key]
        src_key = Path(section["doc"]).name, section["sha256"]
        entry = by_source.get(src_key, {})
        issuer = observations.get(src_key, {})
        return section, entry, issuer

    info = {key: values(key) for key in keys}
    results = {key: ("historic" if "historic" in info[key][1].get("flags", []) else "see-also")
               for key in keys}
    live = [key for key in keys if results[key] != "historic"]
    if len(live) < 2:
        return results, None
    contexts = {(info[key][1].get("audience"), info[key][0].get("setting"), info[key][0].get("subject"))
                for key in live}
    if len(contexts) != 1 or not all(next(iter(contexts))):
        return results, {"reason": "audience_setting_or_subject_unresolved", "sections": live}
    audience, setting, subject = next(iter(contexts))

    configured = {}
    outdated = set()
    for key in live:
        section, entry, issuer = info[key]
        authority = next((item for item in entry.get("subjects", []) if item["area"] == subject), {})
        if not authority:
            return results, {"reason": "authority_missing", "sections": live, "subject": subject}
        old = authority.get("outdated", {})
        if ((old.get("evidence") and not old.get("cards")) or
                (issuer.get("status") in {"superseded", "rescinded"} and
                 issuer.get("evidence") and (issuer.get("index_url") or issuer.get("url")) and
                 (issuer.get("checked") or issuer.get("date")))):
            outdated.add(key)
        configured[key] = authority["class"], edition_interval(entry)
    eligible = [key for key in live if key not in outdated and
                (subject not in MEDICAL or not is_review_due(configured[key][1], today))]
    dedicated = [key for key in eligible if configured[key][0] == 1]
    if not eligible or len(dedicated) > 1:
        return results, {"reason": "authority_unresolved", "sections": live, "subject": subject}
    best_class = min(configured[key][0] for key in eligible)
    best = [key for key in eligible if configured[key][0] == best_class]
    if len(best) > 1:
        intervals = [configured[key][1] for key in best]
        if all(interval is not None for interval in intervals):
            best = [key for key in best if all(other == key or
                    configured[key][1][0] > configured[other][1][1] for other in best)]
    if len(best) != 1:
        return results, {"reason": "edition_order_unresolved", "sections": live, "subject": subject}
    winner, = best
    results[winner] = "current"
    if subject in MEDICAL:
        other = sorted(set(live) - {winner})
        return results, {"reason": "medical_currency_review", "sections": other,
                         "proposed_current": winner, "explicitly_outdated": sorted(outdated), "subject": subject}
    for key in outdated:
        results[key] = "older-guidance"
    return results, None


def assert_notes(cases, cards):
    actual = {}
    for path in sorted(cards.glob("*.json")):
        card = read_json(path)
        if note := card.get("conflict"):
            actual[card["id"]] = hashlib.sha256(note.encode("utf-8")).hexdigest()
    if actual != cases["notice_hashes"]:
        changed = sorted(key for key in actual.keys() | cases["notice_hashes"].keys()
                         if actual.get(key) != cases["notice_hashes"].get(key))
        raise ValueError(f"card conflict registry needs re-review: {', '.join(changed)}")
    labelled = {row["card"] for row in cases["cases"]}
    if actual.keys() != labelled | set(cases["controls"]) or labelled & set(cases["controls"]):
        raise ValueError("every conflict note must have a case or an explicit control")


def audit(cases, records, groups):
    by_doc = defaultdict(dict)
    for key, row in records.items():
        by_doc[row["doc"],row["sha256"]][key] = row
    group_ids = {key: i for i, group in enumerate(groups) for key in group}
    diagnostics = []
    for case in cases["cases"]:
        first, second = case["sides"]
        identities = [(side["phone"],side["sha256"]) for side in (first,second)]
        located = [sorted(key for key, row in by_doc[identity].items() if contains(row["text"], side["anchor"]))
                   for identity,side in zip(identities, (first,second))]
        absent = [side["phone"] for identity,side in zip(identities,(first,second)) if not by_doc[identity]]
        sets = [{group_ids[key] for key in side if key in group_ids} for side in located]
        if identities[0] == identities[1]:
            result = "within_document"
        elif absent:
            result = "source_missing"
        elif not all(located):
            result = "passage_missing"
        elif not (sets[0] & sets[1]):
            result = "different_groups"
        else:
            result = "grouped"
        diagnostics.append({"card": case["card"], "issue": case["issue"], "result": result,
                            "sources": [side["phone"] for side in (first,second)],
                            "missing_sources": absent, "matched_sections": located})
    return diagnostics


def check_corpus(path, records, preview):
    plan = read_json(path)
    wanted = {(item["phone"],item["sha256"]) for item in plan["items"]
              if item["phone"].startswith("docs/") and item["phone"].endswith(".pdf")}
    actual = {(row["doc"],row["sha256"]) for row in records.values()}
    if not actual <= wanted:
        raise ValueError("sections contain PDFs or digests absent from the phone plan")
    if actual != wanted and not preview:
        raise ValueError(f"section corpus is missing {len(wanted - actual)} phone-plan PDFs")
    return len(wanted), len(actual)


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", suffix=".part",
                                     newline="\n", delete=False) as stream:
        temp = Path(stream.name)
        json.dump(payload, stream, indent=2, ensure_ascii=True, allow_nan=False)
        stream.write("\n")
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def register_by_sha(path):
    matches = defaultdict(list)
    for row in read_json(path)["entries"]:
        matches[row["sha256"]].append(row)
    return matches


def source_entry(register, name, digest):
    candidates = register.get(digest, ())
    exact = [row for row in candidates if Path(row["file"]).name == Path(name).name]
    remaining = exact or candidates
    if len(remaining) > 1:
        ids = ", ".join(sorted(row["id"] for row in remaining))
        raise ValueError(f"{name}: ambiguous source register digest {digest} ({ids})")
    return remaining[0] if remaining else None


def choose_candidate(rows, today):
    """Nominate at most one entry in a comparable medical scope."""
    eligible = []
    undated_classes = set()
    for entry, authority in rows:
        flag = authority.get("outdated", {})
        if "historic" in entry.get("flags", []) or (flag.get("evidence") and not flag.get("cards")):
            continue
        interval = edition_interval(entry)
        if interval is None:
            undated_classes.add(authority["class"])
        elif not is_review_due(interval, today):
            eligible.append((entry,authority,interval))
    if not eligible:
        return None,"no_eligible"
    rank = min(item[1]["class"] for item in eligible)
    if rank in undated_classes:
        return None,"undated_peer"
    candidates = [item for item in eligible if item[1]["class"] == rank]
    if len(candidates) == 1:
        return candidates[0][0],"single"
    if rank > 1:
        newest = [item for item in candidates if all(
            other is item or item[2][0] > other[2][1] for other in candidates)]
        if len(newest) == 1:
            return newest[0][0],"single"
    return None,"tie"


NOTE_ALIASES = {
    "ATP 3-50.21": "Army-ATP-3-50.21-",
    "ATP 4-02.11": "Army-ATP-4-02.11-",
    "ATP 4-02.83": "Army-ATP-4-02.83-",
    "ATP 4-02.85": "Army-ATP-4-02.85-",
    "ATP 4-25.12": "Army-ATP-4-25.12-",
    "FM 7-22": "Army-FM-7-22-",
    "TC 21-3": "Army-TC-21-3-",
    "TC 4-02.3": "Army-TC-4-02.3-",
    "TB MED 507": "Army-TB-MED-507-",
    "TB MED 508": "Army-TB-MED-508-",
    "TB MED 577": "Army-TB-MED-577-",
    "TB MED 593": "Army-TB-MED-593-",
    "FEMA P-2064": "FEMA-Are-You-Ready-",
    "Nuclear Detonation Planning Guidance": "FEMA-Nuclear-Detonation-Planning-",
    "First 72 Hours": "FEMA-Nuclear-Detonation-First-72-",
    "ORNL-5037": "ORNL-5037-",
    "Idaho regulations": "Idaho-Big-Game-",
    "Ship's Medicine Chest": "HHS-Ships-Medicine-",
    "JTS Altitude Emergencies": "JTS-CPG-Altitude_Emergencies_",
    "JTS Burn": "JTS-CPG-Burn_Management_",
    "JTS Drowning": "JTS-CPG-Drowning_Management_",
    "JTS Circulation": "JTS-CPG-Drowning_Management_",
    "JTS Eye Trauma": "JTS-CPG-Eye_Trauma_",
    "JTS Frostbite": "JTS-CPG-Frostbite_and_",
    "JTS Hypothermia": "JTS-CPG-Hypothermia_",
    "JTS Nursing": "JTS-CPG-Nursing_Interventions_",
    "JTS Ocular Injuries": "JTS-CPG-Ocular_Injuries_",
    "JTS Prolonged Casualty Care": "JTS-CPG-Prolonged_Casualty_Care_",
    "JTS Sepsis": "JTS-CPG-Sepsis_Management_",
    "JTS Snakebite": "JTS-CPG-Snakebite_",
    "JTS Spider": "JTS-CPG-Spider_and_Scorpion_",
    "JTS Traumatic Brain Injury": "JTS-CPG-Traumatic_Brain_Injury_",
    "JTS Wound Management": "JTS-CPG-Wound_Management_",
    "WHO-ICRC Basic Emergency Care": "WHO-ICRC-Basic-",
    "WHO BEC": "WHO-ICRC-Basic-",
    "WHO Model List": "WHO-Model-List-Essential-Medicines-",
    "FDA Guidance": "FDA-Potassium-Iodide-Guidance-",
    "FDA Q&A": "FDA-Potassium-Iodide-QA-",
    "PNW-GTR-393": "Wild-Edible-Mushrooms-Blue-Mountains-",
}


def referenced_sources(cards, cases, register):
    all_rows = [row for candidates in register.values() for row in candidates]
    names = {Path(row["file"]).name for row in all_rows}
    references = defaultdict(set)
    misses = defaultdict(set)
    ambiguous = defaultdict(set)
    for path in sorted(cards.glob("*.json")):
        card = read_json(path)
        if not (note := card.get("conflict")):
            continue
        key = card["id"]
        searchable = " ".join(word_list(note))
        for quote in card["quotes"]:
            doc = Path(quote["doc"]).name
            (references if doc in names else misses)[doc].add(key)
        for alias, filename_prefix in NOTE_ALIASES.items():
            phrase = " ".join(word_list(alias))
            if f" {phrase} " not in f" {searchable} ":
                continue
            matching = {name for name in names if name.startswith(filename_prefix)}
            if len(matching) == 1:
                references[matching.pop()].add(key)
            elif not matching:
                misses[alias].add(key)
            else:
                ambiguous[alias].add(key)
    for case in cases["cases"]:
        for side in case["sides"]:
            doc = Path(side["phone"]).name
            entry = source_entry(register,side["phone"],side["sha256"])
            (references if entry else misses)[doc].add(case["card"])
    return (
        {name:sorted(keys) for name,keys in sorted(references.items())},
        {name:sorted(keys) for name,keys in sorted(misses.items())},
        {name:sorted(keys) for name,keys in sorted(ambiguous.items())},
    )


def register_audit(args):
    cases = read_json(args.cases)
    assert_notes(cases,args.cards)
    plan = read_json(args.plan)["items"]
    planned = [row for row in plan if row["phone"].startswith("docs/")
               and row["phone"].lower().endswith(".pdf")]
    register = register_by_sha(args.register)
    missed = []
    matched = Counter()
    areas = defaultdict(list)
    for item in sorted(planned,key=lambda row:row["phone"]):
        entry = source_entry(register,item["phone"],item["sha256"])
        if not entry:
            missed.append({"doc":item["phone"],"sha256":item["sha256"],"part":item["part"]})
            continue
        matched[item["part"]] += 1
        for subject in entry.get("subjects", []):
            if subject["area"] in MEDICAL:
                areas[subject["area"]].append((entry,subject))

    results = {}
    for area, rows in sorted(areas.items()):
        by_scope = defaultdict(list)
        by_audience = defaultdict(list)
        unknown_audience = []
        unknown_setting = []
        for entry, authority in rows:
            audience = entry.get("audience")
            setting = authority.get("setting") or entry.get("setting")
            if not audience:
                unknown_audience.append(entry["file"])
            if not setting:
                unknown_setting.append(entry["file"])
            if audience:
                by_audience[audience].append((entry,authority))
                if setting:
                    by_scope[audience,setting].append((entry,authority))

        def nominations(buckets):
            groups = []
            for scope, candidates in sorted(buckets.items()):
                winner, reason = choose_candidate(candidates,args.as_of)
                groups.append({"scope":scope, "reason":reason, "documents":len(candidates),
                               "candidate":winner["file"] if winner else None})
            return groups

        results[area] = {
            "documents":len(rows), "no_audience":sorted(unknown_audience), "no_setting":sorted(unknown_setting),
            "recorded_scope":nominations(by_scope), "audience_only_projection":nominations(by_audience),
        }

    medical_entries = {entry["sha256"]: entry for rows in areas.values() for entry, _ in rows}
    date_counts = dict.fromkeys(("missing_or_unparseable", "older_than_five_years", "within_review_window"), 0)
    for entry in medical_entries.values():
        interval = edition_interval(entry)
        if interval is None:
            date_counts["missing_or_unparseable"] += 1
        elif is_review_due(interval, args.as_of):
            date_counts["older_than_five_years"] += 1
        else:
            date_counts["within_review_window"] += 1

    refs, absent, ambiguous = referenced_sources(args.cards,cases,register)
    payload = {
        "as_of":args.as_of.isoformat(),"phone_pdfs":len(planned),"matched_by_part":dict(matched),
        "inputs":{field:json_digest(read_json(getattr(args,field))) for field in ("plan","register","cases")},
        "unregistered_pdfs":missed,"medical":results,"conflict_references":refs,
        "medical_date_counts": date_counts,
        "verified_content_dates": {digest: item for digest, item in CONTENT_DATES.items()
                                   if digest in register},
        "missing_conflict_references":absent,"ambiguous_conflict_references":ambiguous,
    }
    write_json(args.output,payload)
    print(f"{sum(matched.values())}/{len(planned)} PDFs registered, {len(absent)} unresolved source references.")
    return 0


def execute(args):
    cases = read_json(args.cases)
    assert_notes(cases, args.cards)
    records = load_sections(args.sections)
    expected, present = check_corpus(args.plan, records, args.preview)
    groups, links, reviews = [], [], []
    labels = {}
    if args.operation == "map":
        vectors = read_vectors(args.vectors, records.keys())
        links = list(lexical_edges(records, vectors, args.cosine))
        groups = complete_groups(records, links)
        register = register_by_sha(args.register)
        sources = {}
        for row in records.values():
            digest = row["sha256"]
            entry = source_entry(register,row["doc"],digest)
            if entry:
                sources[Path(row["doc"]).name,digest] = entry
        issuers = issuer_index(args.issuer)

        def info(key):
            row = records[key]
            return sources.get((Path(row["doc"]).name, row["sha256"]), {})
        missing_register = {records[key]["doc"] for key in records if not info(key)}
        if missing_register and not args.preview:
            raise ValueError(f"source register is missing {len(missing_register)} accepted PDFs")
        neighbors = {key for left,right,_,_ in links for key in (left,right)}
        labels = {key: ("historic" if "historic" in info(key).get("flags", []) else
                        "see-also" if key in neighbors else "unclassified" if args.preview
                        else "only-source") for key in records}
        for group in groups:
            unit, pending = classify_group(group, records, sources, issuers, args.as_of)
            if not args.preview:
                labels.update(unit)
            if pending:
                reviews.append({"group": json_digest(group), **pending})
    diagnostics = audit(cases,records,groups)
    payload = {"format":1, "mode":args.operation, "preview":args.preview, "model":MODEL_ID,
               "threshold":args.cosine, "as_of":args.as_of.isoformat(), "expected_documents":expected,
               "present_documents":present, "input_sections":len(records), "case_counts":dict(Counter(
                   row["result"] for row in diagnostics)), "conflicts":diagnostics, "review_queue":reviews,
               "groups":[{"id":json_digest(group),"sections":group} for group in groups],
               "links":[{"a":a,"b":b,"cosine":value,"shared":shared} for a,b,value,shared in links],
               "sections":{key:{**{k:row[k] for k in ("doc","sha256","pages","path","kind","boxes")},
                          "label":labels[key],
                          "edition":info(key).get("edition"),"audience":info(key).get("audience")}
                           for key,row in records.items() if key in labels}}
    write_json(args.output,payload)
    print(json.dumps({key:payload[key] for key in ("preview","present_documents","expected_documents","case_counts")}))
    return int(not args.preview and any(row["result"] != "grouped" for row in diagnostics))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation",required=True)
    worker = sub.add_parser("embed", help="resume the NPU BGE embeddings")
    worker.add_argument("--sections",type=Path,required=True)
    worker.add_argument("--vectors",type=Path,required=True)
    worker.add_argument("--model",type=Path,required=True)
    for command in ("map","audit"):
        run = sub.add_parser(command, help="build the map" if command == "map" else "audit available passages")
        run.add_argument("--sections",type=Path,required=True)
        run.add_argument("--cases",type=Path,default=CASES)
        run.add_argument("--cards",type=Path,required=True)
        run.add_argument("--plan",type=Path,required=True)
        run.add_argument("--output",type=Path,required=True)
        run.add_argument("--preview",action="store_true")
        run.add_argument("--as-of",type=date.fromisoformat,required=True)
        run.add_argument("--cosine",type=float,default=SIMILARITY)
        if command == "map":
            run.add_argument("--vectors",type=Path,required=True)
            run.add_argument("--register",type=Path,required=True)
            run.add_argument("--issuer",type=Path)
    reg = sub.add_parser("register",help="audit the source register without sections or embeddings")
    reg.add_argument("--plan",type=Path,required=True)
    reg.add_argument("--register",type=Path,required=True)
    reg.add_argument("--cards",type=Path,required=True)
    reg.add_argument("--cases",type=Path,default=CASES)
    reg.add_argument("--output",type=Path,required=True)
    reg.add_argument("--as-of",type=date.fromisoformat,required=True)
    args = parser.parse_args()
    try:
        if args.operation == "register":
            return register_audit(args)
        if args.operation == "embed":
            args.vectors.parent.mkdir(parents=True,exist_ok=True)
            embed(args)
            return 0
        if not 0 < args.cosine <= 1:
            parser.error("--cosine must be in (0, 1]")
        return execute(args)
    except (OSError,ValueError,KeyError,sqlite3.Error) as error:
        print(f"Overlap: {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
