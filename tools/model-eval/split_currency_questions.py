"""Reproduce the currency corpus split, keeping related topics, source pairs and cited pages together."""

import argparse
import hashlib
import json
from pathlib import Path
import random
from itertools import combinations

SEED = 2026120503


def leakage_keys(row):
    acceptable = row["expected"]["sources"]
    older = row["must_not_rank_above"]
    keys = {("topic", row["group"])}
    for ref in [*acceptable, *older]:
        unit = "file_page" if "file_page" in ref else "file_line"
        keys.add((unit, ref["sha256"], ref[unit]))
    pairs = [(a, b) for a in acceptable for b in older]
    if row["expected"]["mode"] == "side_by_side":
        pairs.extend(combinations(acceptable, 2))
    for a, b in pairs:
        keys.add(("pair", *sorted((a["sha256"], b["sha256"]))))
    return keys


def partition(rows, seed):
    components = []
    for row in sorted(rows, key=lambda item: item["id"]):
        keys = leakage_keys(row)
        connected = [(k, v) for k, v in components if k & keys]
        components = [(k, v) for k, v in components if not k & keys]
        members = [row]
        for attached_keys, attached_members in connected:
            keys.update(attached_keys)
            members.extend(attached_members)
        components.append((keys, members))

    if len(components) < 2:
        raise ValueError("The corpus has no independent holdout component")
    components.sort(key=lambda pair: min(row["id"] for row in pair[1]))
    random.Random(seed).shuffle(components)

    # Pick the attainable size closest to one quarter, with the seeded order breaking ties.
    candidates = {0: ()}
    for index, (_, members) in enumerate(components):
        for count, selected in list(candidates.items()):
            candidates.setdefault(count + len(members), (*selected, index))
    target = len(rows) / 4
    count = min((n for n in candidates if 0 < n < len(rows)), key=lambda n: (abs(n-target), n))
    held = set(candidates[count])
    batches = [
        [row for index, (_, members) in enumerate(components) if (index in held) == holdout
         for row in members]
        for holdout in (False, True)
    ]
    return [sorted(batch, key=lambda row: row["id"]) for batch in batches]


def encode(rows, seed):
    data = {"schema": 2, "seed": seed, "questions": rows}
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--input", type=Path, help="Optional unsplit JSON object with a questions array")
    parser.add_argument("--write", action="store_true", help="Write the two splits and holdout digest")
    args = parser.parse_args()
    names = ("currency-questions.json", "currency-questions-holdout.json")
    paths = [args.directory / name for name in names]
    inputs = [args.input] if args.input else paths
    rows = [row for path in inputs for row in json.loads(path.read_bytes())["questions"]]
    if len(rows) != len({row["id"] for row in rows}):
        raise ValueError("Duplicate question ID")
    data = [encode(batch, SEED) for batch in partition(rows, SEED)]
    digest = hashlib.sha256(data[1]).hexdigest()
    digest_path = args.directory / "currency-questions-holdout.sha256"
    records = [*zip(paths, data), (digest_path, (digest + "\n").encode("ascii"))]
    for path, raw in records:
        if args.write:
            path.write_bytes(raw)
        elif path.read_bytes().replace(b"\r\n", b"\n") != raw:
            raise ValueError(f"Split output differs: {path.name}")
    print(f"{len(json.loads(data[0])['questions'])} tuning, {len(json.loads(data[1])['questions'])} holdout")


if __name__ == "__main__":
    main()
