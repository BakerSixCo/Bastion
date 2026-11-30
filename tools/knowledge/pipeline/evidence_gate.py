"""Bind the reviewed G2 ledger to identical card text and the installed kit manifest."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys
import tempfile


sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline
import source_checks


DEFAULT_REPORT = pipeline.ROOT / "docs/chatgpt-tasks/cards-evidence-1-report.md"
DEFAULT_MANIFEST = pipeline.ROOT / "tools/kit/sources.json"
REVIEW_REF = re.compile(r"^Reviewed the \d+ draft cards at origin \x60([0-9a-f]{7,40})\x60", re.M)
CARD_SECTION = re.compile(r"^### ([a-z0-9-]+)[ \t]*$", re.M)
LEDGER_ROW = re.compile(
    r"^\| ([^|\r\n]+) \| (supported|scope|protected|unresolved|stale|mismatch) \|", re.M
)
POSITION = re.compile(r"([AWC])([1-9][0-9]*)(?:[-\u2013]([AWC])([1-9][0-9]*))?\Z")
PROVENANCE = re.compile(r"^\*\*Quote provenance\.\*\* (.+)\.$", re.M)
COUNT = re.compile(r"([0-9]+) ([a-z-]+(?: [a-z-]+)*)\Z")
SOURCE_REVIEW = re.compile(r"^<!-- source-check review -->\r?$\n^\x60\x60\x60json\r?$\n"
                           r"(.*?)^\x60\x60\x60\r?$", re.M | re.S)
REVIEWED_FIELDS = ("kind", "title", "answer", "warnings", "quotes", "conflict")
SUPPORTED_PROVENANCE = {"bounded source text", "normalized source text"}
REVIEW_REASONS = {
    "mismatch": "Mismatch with installed evidence",
    "stale": "Stale evidence",
    "scope": "Needs a scope decision against matched evidence",
    "unresolved": "Evidence remains unresolved",
    "protected": "Evidence was outside the review boundary",
}


def git_blob(ref, path):
    proc = pipeline.invoke(["git", "show", f"{ref}:{path}"], timeout=20)
    if proc.returncode:
        raise ValueError(f"Evidence snapshot has no {path} at {ref}")
    return proc.stdout


def evidence_sections(report):
    ref = REVIEW_REF.search(report)
    if not ref:
        raise ValueError("Evidence report has no pinned card snapshot")
    headings = list(CARD_SECTION.finditer(report))
    sections = {}
    for index, heading in enumerate(headings):
        key = heading[1]
        end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
        if key in sections:
            raise ValueError(f"Duplicate evidence section: {key}")
        sections[key] = report[heading.end():end]
    return ref[1], sections


def positions(text):
    result = set()
    for part in text.split(","):
        match = POSITION.fullmatch(part.strip())
        if not match:
            raise ValueError(f"Unrecognised evidence position: {part.strip()}")
        kind, first, last_kind, last = match.groups()
        stop = int(last or first)
        if (last_kind and kind != last_kind) or stop < int(first):
            raise ValueError(f"Invalid evidence range: {part.strip()}")
        row = {(kind, index) for index in range(int(first), stop + 1)}
        if row & result:
            raise ValueError(f"Duplicate evidence positions at {part.strip()}")
        result.update(row)
    return result


def expected_positions(card):
    answer, warnings = card["answer"], card.get("warnings", [])
    conflict = card.get("conflict")
    if not isinstance(answer, list) or not isinstance(warnings, list):
        raise ValueError("Invalid answer or warning field shape")
    return {
        (kind, index)
        for kind, items in (("A", answer), ("W", warnings), ("C", [conflict] if conflict else []))
        for index in range(1, len(items) + 1)
    }


def evidence_reasons(card, section):
    seen = set()
    findings = defaultdict(list)
    for text, disposition in LEDGER_ROW.findall(section):
        row = positions(text)
        if row & seen:
            raise ValueError(f"Duplicate field positions at {text}")
        seen.update(row)
        if disposition != "supported":
            findings[disposition].append(text)
    if seen != expected_positions(card):
        raise ValueError("Evidence ledger does not cover all answer, warning and conflict lines")

    reasons = [
        f"{REVIEW_REASONS[disposition]} at {', '.join(findings[disposition])}."
        for disposition in REVIEW_REASONS if findings[disposition]
    ]
    quote_summary = PROVENANCE.findall(section)
    if len(quote_summary) != 1:
        raise ValueError("Quote provenance summary is missing or ambiguous")
    counts = {}
    for piece in quote_summary[0].split(", "):
        count = COUNT.fullmatch(piece)
        if not count or count[2] in counts:
            raise ValueError("Invalid quote provenance counts")
        counts[count[2]] = int(count[1])
    total = counts.pop("total", None)
    if total != len(card["quotes"]) or sum(counts.values()) != total:
        raise ValueError("Quote provenance does not cover every attached quote")
    for label, count in counts.items():
        if count and label not in SUPPORTED_PROVENANCE:
            reasons.append(f"Quote provenance needs review: {count} {label}.")
    return reasons


def source_review(section, card):
    blocks = SOURCE_REVIEW.findall(section)
    if section.count("<!-- source-check review -->") != len(blocks) or len(blocks) > 1:
        raise ValueError("invalid or repeated source-check review block")
    if not blocks:
        return None
    review = pipeline.json_object(blocks[0].encode("utf-8"))
    if review.keys() - {"line_quotes", "decisions"} or not review:
        raise ValueError("source-check review requires quote bindings or decisions")
    positions = {f"{kind}{index}": None for kind, index in expected_positions(card) if kind != "C"}
    quotes = {f"Q{i}": quote for i, quote in enumerate(card["quotes"], 1)}
    source_checks.valid_bindings(review.get("line_quotes", {}), positions, quotes)
    decisions = review.get("decisions", {})
    if not isinstance(decisions, dict) or any(
            not key.startswith(("order:", "warning:")) or not isinstance(reason, str) or not reason.strip()
            for key, reason in decisions.items()):
        raise ValueError("source-check decisions need an order or warning ID with a written reason")
    return review


def write_evidence(paths, results, report, manifest):
    review_text = report.read_text(encoding="utf-8")
    ref, sections = evidence_sections(review_text)
    expected_manifest = pipeline.json_object(git_blob(ref, "tools/kit/sources.json"))
    current_manifest = pipeline.json_object(manifest.read_bytes())
    kit_matches = current_manifest == expected_manifest
    kit_digest = pipeline.json_digest(current_manifest)
    out = pipeline.protect_output(results / "G2")
    reviewer = f"Lane D {report.stem} at {ref}, {pipeline.PIPELINE_NAME}"
    records = {}
    with tempfile.TemporaryDirectory(prefix=".card-evidence-", dir=pipeline.ROOT) as tmp:
        snapshots = Path(tmp)
        loaded, errors = pipeline.load_cards(paths, snapshots)
        versions, fingerprint_error = pipeline.find_versions(
            pipeline.find_tool("perl"), snapshots, set(loaded)
        )
        for path in paths:
            card_id = path.stem
            version = versions.get(card_id)
            ledger_source_checks = None
            raw, card = loaded.get(card_id, (None, {}))
            if version is None:
                reasons = [errors.get(card_id) or fingerprint_error]
            elif not kit_matches:
                reasons = ["The kit manifest changed after the evidence review."]
            else:
                try:
                    reviewed = pipeline.json_object(
                        git_blob(ref, f"tools/knowledge/cards/{card_id}.json")
                    )
                    if any(card.get(field) != reviewed.get(field) for field in REVIEWED_FIELDS):
                        raise ValueError("Card evidence differs from the reviewed snapshot")
                    if card_id not in sections:
                        raise ValueError("Card has no reviewed evidence section")
                    reasons = evidence_reasons(card, sections[card_id])
                    ledger_source_checks = source_review(sections[card_id], card)
                    if path.read_bytes() != raw:
                        reasons = ["Card changed during the evidence import."]
                        ledger_source_checks = None
                except (KeyError, OSError, TypeError, ValueError) as exc:
                    reasons = [f"Fresh evidence review required: {exc}."]
            if reasons and version is not None:
                reasons.append(f"Evidence ledger: {report.name}#{card_id}.")
            result = pipeline.gate_record(not reasons, reasons, reviewer, version)
            result["kit_manifest_sha256"] = kit_digest
            if raw is not None:
                result["card_sha256"] = pipeline.tracked_digest(raw)
            if ledger_source_checks is not None:
                result["source_checks"] = ledger_source_checks
            pipeline.write_json(out / f"{card_id}.json", result)
            records[card_id] = result
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cards", nargs="*", type=Path)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--kit-manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--results", type=Path, default=pipeline.RESULTS)
    args = parser.parse_args()
    try:
        results = write_evidence(
            pipeline.card_paths(args.cards), args.results, args.report, args.kit_manifest
        )
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    passed = sum(item["pass"] for item in results.values())
    print(f"G2: {passed} cleared, {len(results) - passed} need evidence review")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
