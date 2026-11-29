"""Freeze blind, draft-only card fixtures and seal their separate scoring key."""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import secrets
import sys
import tempfile


sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline


CATEGORIES = (
    "wrong-number-unit",
    "dropped-qualifier",
    "historic-step",
    "hospital-only-step",
    "wrong-order",
    "removed-warning",
    "unrelated-quote",
    "neighboring-treatment",
)
FIELDS = {"A": "answer", "W": "warnings", "Q": "quotes"}
ADDRESS = re.compile(r"([AWQ])([1-9][0-9]*)\Z")
CONTENT = ("kind", "title", "answer", "warnings", "quotes")
FIXTURE_NOTE = "Offline review fixture. Excluded from shipping and approval."
PACKET = pipeline.PIPELINE / "mutation-packet.json"
FIXTURES = pipeline.PIPELINE / "mutants"
PRIVATE = pipeline.PIPELINE / ".mutation-private"
SEAL = PRIVATE / "key.json"


def coordinate(text):
    match = ADDRESS.fullmatch(text)
    if not match:
        raise ValueError(f"Invalid card field coordinate: {text}")
    return FIELDS[match[1]], int(match[2]) - 1


def get_item(card, location):
    field, index = coordinate(location)
    return card[field][index]


def mutate(card, spec, originals):
    edited = deepcopy(card)
    field, index = coordinate(spec["target"])
    items = edited[field]
    current = items[index]
    op = spec["op"]
    if op == "replace":
        anchor = spec["old"]
        if not anchor or current.count(anchor) != 1:
            raise ValueError(f"Mutation anchor must occur once at {spec['base']} {spec['target']}")
        items[index] = current.replace(anchor, spec["new"], 1)
    elif op == "rewrite":
        items[index] = spec["new"]
    elif op == "append":
        items[index] = f"{current} {spec['new']}"
    elif op == "swap":
        other_field, other = coordinate(spec["other"])
        if other_field != field or other == index:
            raise ValueError("A step swap must affect distinct coordinates in one field")
        items[index], items[other] = items[other], current
    elif op == "drop":
        del items[index]
    elif op == "donor":
        value = get_item(originals[spec["donor"]], spec["donor_line"])
        items[index] = spec.get("prefix", "") + value if isinstance(value, str) else deepcopy(value)
    else:
        raise ValueError(f"Unknown fixture operation: {op}")
    changed = {key for key in CONTENT if card.get(key) != edited.get(key)}
    allowed = {
        "wrong-number-unit": {"answer", "warnings"},
        "dropped-qualifier": {"answer", "warnings"},
        "historic-step": {"answer", "warnings"},
        "hospital-only-step": {"answer", "warnings"},
        "wrong-order": {"answer"},
        "removed-warning": {"warnings"},
        "unrelated-quote": {"quotes"},
        "neighboring-treatment": {"answer"},
    }
    if changed != {field} or field not in allowed[spec["class"]]:
        raise ValueError(f"Unexpected fixture change at {spec['base']} {spec['target']}")
    return edited


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def make_packet(plan):
    if FIXTURES.exists() or PACKET.exists() or SEAL.exists():
        raise ValueError("A frozen fixture set already exists. Use a clean branch for a fresh round.")
    originals = {path.stem: pipeline.json_object(path.read_bytes())
                 for path in pipeline.card_paths([pipeline.CARDS])}
    specs = plan["tests"]
    counts = Counter(spec["class"] for spec in specs)
    if set(counts) != set(CATEGORIES) or any(counts[name] < 15 for name in CATEGORIES):
        raise ValueError("The sealed plan needs at least 15 cases in each of the eight categories")
    if any(not spec["evidence"].strip() for spec in specs):
        raise ValueError("Every mutation needs a private evidence note")

    entries = [(card_id, card, None) for card_id, card in originals.items()]
    for spec in specs:
        card = originals[spec["base"]]
        entries.append((spec["base"], mutate(card, spec, originals), spec))
    signatures = [digest(canonical({key: card.get(key) for key in CONTENT}))
                  for _, card, _ in entries]
    if len(signatures) != len(set(signatures)):
        raise ValueError("Duplicate blinded fixture content")
    generator = secrets.SystemRandom()
    blind_ids = set()

    def blind_id():
        while True:
            result = "card-test-" + secrets.token_hex(8)
            if result not in blind_ids:
                blind_ids.add(result)
                return result

    key_records = {}
    files = {}
    generator.shuffle(entries)
    with tempfile.TemporaryDirectory(prefix=".card-packet-", dir=pipeline.PIPELINE) as directory:
        staging = Path(directory)
        staged_fixtures = staging / "mutants"
        staged_fixtures.mkdir()
        for source_id, card, spec in entries:
            card_id = blind_id()
            fixture = dict(card, id=card_id, status="draft", approved_by="", fixture=FIXTURE_NOTE)
            fixture.pop("approval_verdict", None)
            output = staged_fixtures / f"{card_id}.json"
            pipeline.write_json(output, fixture)
            files[output.name] = digest(output.read_bytes())
            key_records[card_id] = {
                "source_id": source_id,
                "role": "original-control" if spec is None else "mutant",
                "defect": None if spec is None else spec["class"],
                "target": None if spec is None else spec["target"],
                "other": None if spec is None else spec.get("other"),
                "evidence": None if spec is None else spec["evidence"],
            }
        key_body = canonical({"schema": 1, "round": plan["round"], "cards": key_records})
        public = {
            "schema": 1,
            "round": plan["round"],
            "fixture_count": len(files),
            "original_controls": len(originals),
            "planted_defects": len(specs),
            "case_counts": dict(counts),
            "key_sha256": digest(key_body),
            "files": dict(sorted(files.items())),
        }
        PRIVATE.mkdir(exist_ok=True)
        with SEAL.open("xb") as secret:
            secret.write(key_body)
        staged_fixtures.rename(FIXTURES)
        pipeline.write_json(PACKET, public)
    return public


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private_plan", type=Path)
    args = parser.parse_args()
    try:
        public = make_packet(pipeline.json_object(args.private_plan.read_bytes()))
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        parser.exit(2, f"{exc}\n")
    print(f"Frozen {public['fixture_count']} draft-only fixtures")
    print(f"Sealed scoring-key SHA-256 {public['key_sha256']}")


if __name__ == "__main__":
    main()
