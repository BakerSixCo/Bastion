"""Score section JSONL against the frozen library parse sample."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re
import sys
import unicodedata


GOLD = Path(__file__).with_name("parse-sample") / "gold.json"
KINDS = {"prose", "table", "list", "warning"}


def exact(text):
    """Keep the characters that affect wording, values, units, and punctuation."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def tokens(text):
    # Loose tokenisation only locates a likely passage. It never grades a value.
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold().replace("\xad", ""))


def anchor_found(anchor, candidate):
    needle = " ".join(tokens(anchor))
    haystack = " ".join(tokens(candidate))
    return bool(needle) and f" {needle} " in f" {haystack} "


def path_signature(path):
    def display_key(heading):
        # Keep punctuation, numbers and depth. Treat only typographic variants as equal.
        text = unicodedata.normalize("NFKC", heading).casefold()
        text = re.sub(r"[‐‑‒–—]", "-", text)
        text = re.sub(r"\s+([,;)\]])", r"\1", text)
        return " ".join(re.sub(r"([(\[])\s+", r"\1", text).split())
    return tuple(display_key(heading) for heading in path)


def coordinates_valid(section):
    return bool(section["boxes"]) and all(
        len(box) == 5 and box[0] in section["pages"] and
        all(isinstance(x, (float, int)) and math.isfinite(x) for x in box) and
        box[1] < box[3] and box[4] < box[2]
        for box in section["boxes"]
    )


def table_links(expected, observed):
    """Associate table records without using the gold heading path or pass status."""
    wanted = [Counter(tokens(" ".join(cell for row in t["rows"] for cell in row))) for t in expected]
    actual = [Counter(tokens(t["text"])) for t in observed]
    scored = []
    for i, (gold, counts) in enumerate(zip(expected, wanted)):
        for j, (candidate, seen) in enumerate(zip(observed, actual)):
            shared = sum((counts & seen).values())
            denominator = sum((counts | seen).values())
            similarity = shared / denominator if denominator else 0
            caption = gold["caption"]
            same_caption = bool(caption) and anchor_found(caption, candidate.get("caption", ""))
            if same_caption or similarity >= 0.25:
                scored.append((same_caption, similarity, i, j))
    used = set()
    linked = {}
    for _, _, i, j in sorted(scored, reverse=True):
        if i not in linked and j not in used:
            linked[i] = observed[j]
            used.add(j)
    return linked


def cells_match(rows, candidate):
    incoming = candidate.get("cells", []) if candidate else []
    total = sum(len(row) for row in rows)
    matches = 0
    for i, row in enumerate(rows):
        if i >= len(incoming):
            break
        matches += sum(exact(left) == exact(right) for left, right in zip(row, incoming[i]))
    shape = [len(row) for row in incoming] == [len(row) for row in rows]
    return matches, total, shape and matches == total


def visible_as_one_table(rows, candidate):
    if candidate is None:
        return False
    incoming = Counter(tokens(candidate["text"]))
    expected = Counter(tokens(" ".join(cell for row in rows for cell in row)))
    return bool(expected) and not (expected - incoming)


def score(gold, sections, covered=None):
    grouped = defaultdict(list)
    for row in sections:
        if row["kind"] not in KINDS or not row["pages"] or len(row["printed"]) != len(row["pages"]):
            raise ValueError(f"invalid section kind or page fields: {row['doc']}")
        if row["kind"] == "table" and not isinstance(row.get("cells"), list):
            raise ValueError(f"table is missing its cells matrix: {row['doc']}")
        for page in row["pages"]:
            grouped[row["doc"], row["sha256"], page].append(row)

    stats = Counter()
    failures = []
    for gold_page in gold["pages"]:
        name, sha256, page = (gold_page[k] for k in ("doc", "sha256", "page"))
        identity = (name, sha256, page)
        base = {"doc": name, "page": page}
        completed = grouped if covered is None else covered
        if identity in completed:
            stats["pages_covered"] += 1
        else:
            failures.append({**base, "issue": "missing_page"})
            continue
        records = grouped[identity]
        for row in records:
            stats["sections"] += 1
            stats["sections_with_valid_boxes"] += coordinates_valid(row)
        stats["printed_pages"] += 1
        labels = {row["printed"][row["pages"].index(page)] for row in records}
        stats["printed_labels_exact"] += bool(records) and labels == {gold_page["printed"]}

        tables = gold_page["tables"]
        observed_tables = [row for row in records if row["kind"] == "table"]
        assigned = table_links(tables, observed_tables)
        warning_matches = []
        for warning in gold_page["warnings"]:
            value = exact(warning["text"])
            matches = [row for row in records if row["kind"] != "table" and value in exact(row["text"])]
            warning_matches.append(matches)
            stats["warning_boxes"] += 1
            stats["warning_boxes_whole"] += bool(matches)
            if not matches:
                failures.append({**base, "issue": "warning_missing_changed_or_split",
                                 "heading": warning["path"], "anchor": warning["text"][:60]})

        for i, table in enumerate(tables):
            observed = assigned.get(i)
            match, count, equal = cells_match(table["rows"], observed)
            stats["tables"] += 1
            stats["table_cells"] += count
            stats["table_cells_exact"] += match
            stats["tables_exact"] += equal
            intact = visible_as_one_table(table["rows"], observed)
            stats["tables_whole"] += intact
            if table["dose_or_timing"]:
                stats["dose_or_timing_cells"] += count
                stats["dose_or_timing_cells_exact"] += match
            if not equal or not intact:
                failures.append({**base, "issue": "table_missing_changed_or_split",
                                 "table": i + 1, "cells_exact": match, "cells": count,
                                 "intact": intact, "record_found": observed is not None})

        table_index = -1
        warning_index = -1
        for passage in gold_page["passages"]:
            anchor = passage["anchor"]
            if passage["kind"] == "table":
                table_index += 1
                matches = [assigned[table_index]] if table_index in assigned else []
            elif passage["kind"] == "warning":
                warning_index += 1
                matches = warning_matches[warning_index]
                if not matches:
                    matches = [row for row in records if row["kind"] != "table" and anchor_found(anchor, row["text"])]
            else:
                matches = [row for row in records if row["kind"] != "table" and anchor_found(anchor, row["text"])]
            wanted = path_signature(passage["path"])
            paths = {path_signature(row["path"]) for row in matches}
            right = paths == {wanted}
            stats["heading_paths"] += 1
            stats["heading_paths_exact"] += right
            if not right:
                failures.append({**base, "issue": "heading_mismatch" if matches else "anchor_missing",
                                 "anchor": anchor, "expected": wanted, "observed": sorted(paths)})
            if "exact" in passage:
                precise = any(exact(passage["exact"]) in exact(candidate["text"]) for candidate in records)
                stats["exact_prose_spans"] += 1
                stats["exact_prose_spans_preserved"] += precise
                if not precise:
                    failures.append({**base, "issue": "exact_prose_span_missing_or_changed", "anchor": anchor})

    stats["pages_expected"] = len(gold["pages"])
    gates = {
        "all_pages_scored": stats["pages_covered"] == stats["pages_expected"] > 0,
        "heading_paths_at_least_95_percent": (stats["heading_paths"] > 0 and
            100 * stats["heading_paths_exact"] >= 95 * stats["heading_paths"]),
        "every_table_cell_exact": stats["table_cells"] > 0 and stats["tables_exact"] == stats["tables"],
        "exact_prose_spans_preserved": stats["exact_prose_spans"] == stats["exact_prose_spans_preserved"],
        "no_table_or_warning_split": (stats["tables_whole"] == stats["tables"] and
            stats["warning_boxes_whole"] == stats["warning_boxes"]),
    }
    return {"pass": all(gates.values()), "gates": gates, "counts": dict(stats), "failures": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sections", type=Path)
    parser.add_argument("--gold", type=Path, default=GOLD)
    parser.add_argument("--coverage", type=Path, help="document/hash/page triples for independently processed pages")
    parser.add_argument("--details", type=Path, help="write all failures and metrics as JSON")
    args = parser.parse_args()
    try:
        gold = json.loads(args.gold.read_text(encoding="utf-8"))
        with args.sections.open(encoding="utf-8") as stream:
            sections = [json.loads(line) for line in stream if line.strip()]
        covered = None
        if args.coverage:
            payload = json.loads(args.coverage.read_text(encoding="utf-8"))
            covered = {(page["doc"], page["sha256"], page["page"]) for page in payload["pages"]}
        report = score(gold, sections, covered)
        if args.details:
            args.details.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    except (KeyError, TypeError, ValueError, OSError) as error:
        print(f"Parse scorer: {error}", file=sys.stderr)
        return 1
    print(json.dumps({k: v for k, v in report.items() if k != "failures"}, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
