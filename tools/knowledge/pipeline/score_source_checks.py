"""Attribute deterministic source-check changes to edits in a released tuning packet."""

import argparse
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline
import source_checks as checks


def card_lines(card):
    return {f"{kind}{i}": line for kind, field in (("A", "answer"), ("W", "warnings"))
            for i, line in enumerate(card.get(field, []), 1)}


def targets(record, side):
    return {line for edit in record["changed_locations"] for line in edit[side]
            if re.fullmatch(r"[AW][1-9][0-9]*", line)}


def relevant(row, record, before, after):
    kind = row["kind"]
    positions = row["positions"]
    category = record["class"]
    if kind == "order" and category == "wrong-order":
        left, right = positions[:2]
        older = list(before.values())
        return (bool({left, right} & targets(record, "after"))
                and older.count(after[left]) == older.count(after[right]) == 1
                and older.index(after[left]) > older.index(after[right]))
    if kind == "qualifier" and category in ("dropped-qualifier", "changed-age-weight-band",
                                            "wrong-number-unit", "related-line-swap"):
        changed = targets(record, "after")
        if positions[0] not in changed:
            return False
        source_phrase = row["reason"].split(": ", 1)[-1]
        old = before.get(positions[0], "")
        new = after[positions[0]]
        if set(checks.amounts(source_phrase)) & set(checks.amounts(old)):
            return not set(checks.amounts(source_phrase)).issubset(checks.amounts(new))
        source_text = checks.normalize(source_phrase)
        return source_text in checks.normalize(old) and source_text not in checks.normalize(new)
    if kind == "warning" and category in ("removed-warning", "contraindication-removed", "missing-step"):
        removed = {line: before[line] for line in targets(record, "before") if line in before}
        source_sentence = row["reason"].split(": ", 1)[-1]
        return (checks.warning_is_covered(source_sentence, removed)
                and not checks.warning_is_covered(source_sentence, after))
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("attribution", type=Path)
    parser.add_argument("cards", type=Path)
    parser.add_argument("findings", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--kit-docs", type=Path, help="Rebuild deterministic findings from installed documents")
    args = parser.parse_args()
    released = pipeline.json_object(args.attribution.read_bytes())
    checks_by_fixture = {}
    controls = Counter()
    classes = {}
    index = pipeline.json_object((args.cards / "packet-index.txt").read_bytes())
    expected = set(released["fixtures"]) | set(released["controls"])
    if {f"{i}.json" for i in expected} != index["files"].keys():
        raise ValueError("source-check score requires all fixtures and controls")
    if pipeline.tracked_digest((args.cards / "packet-index.txt").read_bytes()) != released["public_index_sha256"]:
        raise ValueError("packet differs from the released attribution index")
    cards = {}
    findings = {}
    source = None
    if args.kit_docs is not None:
        manifest = pipeline.json_object((args.kit_docs.parent / "sources.json").read_bytes())
        source = checks.SourceText(args.kit_docs, pipeline.find_tool("pdftotext"), checks.manifest_files(manifest))
    for item in sorted(expected):
        filename = item + ".json"
        raw = (args.cards / filename).read_bytes()
        if pipeline.tracked_digest(raw) != index["files"][filename]:
            raise ValueError(f"source-check score fixture changed: {filename}")
        card = pipeline.json_object(raw)
        cards[item] = card_lines(card)
        if source is not None:
            findings[item] = [asdict(row) for row in checks.inspect_card(card, source.locate)]
    if source is not None:
        pipeline.write_json(pipeline.protect_output(args.findings), findings)
    else:
        findings = pipeline.json_object(args.findings.read_bytes())
    if set(findings) != expected:
        raise ValueError("source-check score requires findings for the entire public packet")
    for fixture in released["controls"]:
        rows = findings[fixture]
        if rows:
            controls["G1 flag"] += 1
            controls.update({row["kind"] for row in rows})
    for fixture, record in released["fixtures"].items():
        control = record["paired_control"]
        before, after = cards[control], cards[fixture]
        prior = {row["key"] for row in findings[control]}
        attributable = [
            row["key"] for row in findings[fixture]
            if (row["kind"] in ("order", "qualifier") or row["key"] not in prior)
            and relevant(row, record, before, after)
        ]
        old = record["planted_catches"]
        category = record["class"]
        stats = classes.setdefault(category, Counter())
        stats.update({"total": 1, "prior_credited": bool(old), "expanded_G1": bool(attributable),
                      "newly_credited": not old and bool(attributable)})
        if attributable:
            checks_by_fixture[fixture] = {"class": category, "G1_source_findings": attributable,
                                          "previously_credited": bool(old)}
    pipeline.write_json(pipeline.protect_output(args.output), {"by_class": classes, "control_flags": controls,
                                     "attribution": checks_by_fixture})
    for category, counts in sorted(classes.items()):
        print(category, dict(counts))
    print("controls", dict(controls))


if __name__ == "__main__":
    main()
