"""Validate hostile-review checklists and measured reviewer eligibility."""

from __future__ import annotations

import hashlib
from pathlib import Path
import re


PROMPT = Path(__file__).with_name("hostile-checklist.txt")
ROUND = re.compile(r"card-mutation-round([1-9][0-9]*)\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
FAMILY = re.compile(r"[a-z][a-z0-9-]*\Z")
REF = re.compile(r"[0-9a-f]{40}\Z")
QUOTE = re.compile(r"Q[1-9][0-9]*\Z")


def text_sha256(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def token(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def valid_score(score, maximum):
    return type(score) is int and 0 <= score <= maximum


def validate_qualification(record, gate, packet_revision, packet_raw, packet):
    versions = ("reviewer", "session", "gate_version")
    name = packet.get("round")
    round_number = ROUND.fullmatch(name) if isinstance(name, str) else None
    if round_number is None or int(round_number[1]) < 3:
        raise ValueError("reviewer requires a round later than the released tuning packet")
    checklist_sha = text_sha256(PROMPT)
    if (type(record.get("schema")) is not int or record["schema"] != 1 or record.get("gate") != gate
            or not all(token(record.get(key)) for key in versions)
            or not matches(FAMILY, record.get("family"))
            or not matches(REF, packet_revision)
            or record.get("packet_revision") != packet_revision
            or record.get("packet_index_sha256") != hashlib.sha256(packet_raw).hexdigest()
            or record.get("key_sha256") != packet.get("key_sha256")
            or not matches(HEX64, record.get("key_sha256"))
            or record.get("frozen_checklist_sha256") != checklist_sha
            or not matches(HEX64, record.get("frozen_reviews_sha256"))):
        raise ValueError("reviewer result is missing an exact identity, checklist freeze or fresh packet binding")
    planted = packet.get("planted_defects")
    controls = packet.get("original_controls")
    if type(planted) is not int or planted <= 0 or type(controls) is not int or controls <= 0:
        raise ValueError("reviewer result applies to an invalid packet")
    counts = record.get("scores")
    per_class = record.get("per_class")
    classes = packet.get("class_counts")
    if (not isinstance(counts, dict)
            or counts.keys() != {"caught", "missed", "unique_catches", "controls_flagged", "controls_passed"}
            or not valid_score(counts.get("caught"), planted)
            or not valid_score(counts.get("missed"), planted)
            or counts["caught"] + counts["missed"] != planted
            or not valid_score(counts.get("unique_catches"), counts["caught"])
            or not valid_score(counts.get("controls_flagged"), controls)
            or not valid_score(counts.get("controls_passed"), controls)
            or counts["controls_flagged"] + counts["controls_passed"] != controls
            or not isinstance(classes, dict) or not classes
            or not isinstance(per_class, dict) or classes.keys() != per_class.keys()
            or not all(type(total) is int and total >= 1 and valid_score(per_class[name], total)
                       for name, total in classes.items())
            or sum(per_class.values()) != counts["caught"]):
        raise ValueError("reviewer result does not cover all planted classes and controls")
    if record.get("qualified") is not True or record.get("blind_to_key") is not True:
        raise ValueError("reviewer has no independent blind planted-error qualification")
    if counts["caught"] == 0:
        raise ValueError("reviewer was not qualified on the planted-error test")
    return record


def checklist_findings(checklist, card):
    if not isinstance(checklist, dict) or checklist.keys() != {"pairs", "lines", "unmapped_warnings"}:
        raise ValueError("hostile review requires the card-specific checklist")
    answers = [f"A{i}" for i in range(1, len(card.get("answer", [])) + 1)]
    warnings = [f"W{i}" for i in range(1, len(card.get("warnings", [])) + 1)]
    pairs = {f"{first}>{second}" for first, second in zip(answers, answers[1:])}
    if (not isinstance(checklist["pairs"], dict) or checklist["pairs"].keys() != pairs
            or not isinstance(checklist["lines"], dict)
            or checklist["lines"].keys() != set(answers + warnings)):
        raise ValueError("checklist must cover every adjacent answer pair and every answer or warning")
    findings = []
    for label, entry in checklist["pairs"].items():
        if (not isinstance(entry, dict) or entry.keys() != {"harmful_if_reversed", "reversed", "reason"}
                or type(entry["harmful_if_reversed"]) is not bool
                or type(entry["reversed"]) is not bool or not token(entry["reason"])):
            raise ValueError(f"{label} needs an explicit step-order judgment and reason")
        if entry["harmful_if_reversed"] and entry["reversed"]:
            findings.append(f"{label}: {entry['reason']}")
    max_quote = len(card["quotes"])
    for label, entry in checklist["lines"].items():
        if (not isinstance(entry, dict)
                or entry.keys() != {"quotes", "missing_conditions", "missing_warnings", "reason"}
                or not token(entry["reason"])
                or not isinstance(entry["quotes"], list)
                or any(not isinstance(q, str) or not QUOTE.fullmatch(q) or int(q[1:]) > max_quote
                       for q in entry["quotes"])):
            raise ValueError(f"{label} needs quote references and an explicit review reason")
        for field in ("missing_conditions", "missing_warnings"):
            items = entry[field]
            if not isinstance(items, list) or not all(token(item) for item in items):
                raise ValueError(f"{label} needs an explicit {field.replace('_', ' ')} list")
            findings.extend(f"{label}: {item}" for item in items)
    uncovered = checklist["unmapped_warnings"]
    if not isinstance(uncovered, list) or not all(token(item) for item in uncovered):
        raise ValueError("checklist needs an explicit list of uncovered source warnings")
    findings.extend(uncovered)
    return findings


def matches_receipt(receipt, result, result_sha, card, card_digest):
    if (receipt.get("by") != result["reviewer"]
            or receipt.get("reviewer_family") != result["family"]
            or receipt.get("reviewer_session") != result["session"]
            or receipt.get("gate_version") != result["gate_version"]
            or receipt.get("qualification_sha256") != result_sha
            or receipt.get("card_sha256") != card_digest):
        raise ValueError("receipt does not match its qualified reviewer or exact card bytes")
    findings = checklist_findings(receipt.get("checklist"), card)
    if findings and receipt.get("pass") is True:
        raise ValueError("hostile review passed despite unresolved checklist findings")
    return result["family"], result["session"]
