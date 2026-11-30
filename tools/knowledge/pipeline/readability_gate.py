"""Score visible draft text with a reviewed short-card clarity rubric and textstat."""

from __future__ import annotations

import argparse
from importlib.metadata import version as package_version
import math
from pathlib import Path
import re
import sys
import tempfile


sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline


MAX_GRADE = 8.0
MAX_WORDS = 35
POLICY = "short-card clarity 1"
BODY_FIELDS = {"A": "answer", "W": "warnings"}
NUMBER = re.compile(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|half|twice)\b", re.I)
WORD = re.compile(r"[^\W\d_]+(?:[-’'][^\W\d_]+)*", re.UNICODE)
REFERENCE_KEYS = frozenset(("cdc-ccindex", "ahrq-pemat"))
ITEMS = {
    "main_message": ("One stated purpose and one central message", ("CDC", "PEMAT")),
    "start": ("The main message or applicable first action comes first", ("CDC", "PEMAT")),
    "plain_language": ("Plain and direct language with unfamiliar terms explained", ("CDC", "PEMAT")),
    "action_steps": ("Applicable actions are addressed to the reader in usable steps", ("CDC", "PEMAT")),
    "sequence": ("Information and applicable steps follow a logical, manageable order", ("PEMAT",)),
    "clear_numbers": ("Numbers identify their quantity, units and governing conditions", ("CDC", "PEMAT")),
    "no_calculation": ("The intended reader need not calculate a result", ("CDC", "PEMAT")),
}


def read_textstat():
    import nltk

    # A missing corpus must fail locally before textstat can attempt a download.
    nltk.data.find("corpora/cmudict")
    import textstat

    textstat.set_lang("en_US")
    return textstat.flesch_kincaid_grade, package_version("textstat")


def visible_lines(card):
    title = card.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Card title is missing")
    visible = {"T": title}
    for key, name in BODY_FIELDS.items():
        items = card.get(name, [])
        if (not isinstance(items, list) or (key == "A" and not items)
                or any(not isinstance(t, str) or not t.strip() for t in items)):
            raise ValueError(f"Malformed card {name} field")
        visible.update({f"{key}{i}": t for i, t in enumerate(items, 1)})
    return visible


def line_grades(lines, grade_text):
    output = {}
    for label, text in lines.items():
        grade = grade_text(text)
        if isinstance(grade, bool) or not isinstance(grade, (int, float)) or not math.isfinite(grade):
            raise ValueError(f"{label}: textstat did not produce a finite grade")
        output[label] = {"grade": round(max(0.0, grade), 2), "words": len(WORD.findall(text))}
        if label != "T":
            output[label]["over_grade"] = grade > MAX_GRADE
            output[label]["over_length"] = output[label]["words"] > MAX_WORDS
    return output


def reference_errors(references):
    if not isinstance(references, dict) or set(references) - REFERENCE_KEYS:
        return ["Invalid checklist reference metadata"]
    problems = []
    for name in sorted(REFERENCE_KEYS):
        item = references.get(name)
        if item is None:
            problems.append(f"Checklist reference is unavailable: {name}")
        elif (not isinstance(item, dict) or not isinstance(item.get("sha256"), str)
              or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])
              or not isinstance(item.get("title"), str) or not item["title"].strip()):
            problems.append(f"Checklist reference is invalid: {name}")
    return problems


def verified_references(references, directory):
    if not isinstance(references, dict) or set(references) - REFERENCE_KEYS:
        raise ValueError("Invalid checklist reference metadata")
    verified = {}
    for name, item in references.items():
        if not isinstance(item, dict):
            raise ValueError(f"Invalid checklist reference metadata: {name}")
        path = item.get("file")
        if not isinstance(path, str) or not path.strip():
            raise ValueError(f"Missing local checklist reference path: {name}")
        raw = (directory / path).read_bytes()
        if pipeline.tracked_digest(raw) != item.get("sha256"):
            raise ValueError(f"Checklist reference digest changed: {name}")
        verified[name] = {key: item[key] for key in ("title", "sha256") if key in item}
    return verified


def rubric_scores(lines, card, review):
    raw_checks = review.get("checks")
    if not isinstance(raw_checks, dict) or raw_checks.keys() != ITEMS.keys():
        raise ValueError("Missing or incomplete CDC and PEMAT checklist review")
    scope = review.get("actionable")
    if type(scope) is not bool or (card.get("kind") == "protocol" and not scope):
        raise ValueError("Checklist must identify an actionable protocol")
    number_bearing = any(NUMBER.search(line) for line in lines.values())
    stats = {source: {"passed": 0, "applicable": 0} for source in ("CDC", "PEMAT")}
    reasons = []
    for item, (criterion, sources) in ITEMS.items():
        raw = raw_checks[item]
        if not isinstance(raw, dict) or set(raw) != {"score", "line", "reason"}:
            raise ValueError(f"Malformed checklist item: {item}")
        score, label, note = (raw[k] for k in ("score", "line", "reason"))
        applicable = number_bearing if item in {"clear_numbers", "no_calculation"} else (
            scope if item == "action_steps" else True
        )
        if not isinstance(note, str) or not note.strip() or label not in lines:
            raise ValueError(f"Checklist item needs a line and explanation: {item}")
        if not applicable:
            if score is not None:
                raise ValueError(f"Inapplicable checklist item must be marked not applicable: {item}")
        elif type(score) is not int or score not in (0, 1):
            raise ValueError(f"Checklist item must have a score of 0 or 1: {item}")
        else:
            for source in sources:
                stats[source]["applicable"] += 1
                stats[source]["passed"] += score
            if not score:
                reasons.append(f"{label} {criterion}. {note}")
    return stats, reasons


def score_card(raw, card, fingerprint, review, references, grade_text, engine):
    digest = pipeline.tracked_digest(raw)
    by = "Lane D G6 clarity review"
    identity = pipeline.json_digest({
        "policy": POLICY, "script_sha256": pipeline.tracked_digest(Path(__file__).read_bytes()),
        "engine": engine, "references": references, "max_grade": MAX_GRADE, "max_words": MAX_WORDS,
    })
    result = {
        "card_sha256": digest,
        "gate_version": f"{POLICY} sha256:{identity}",
        "policy": POLICY,
        "engine": engine,
        "references": references,
    }
    findings = reference_errors(references)
    try:
        if not fingerprint or not pipeline.VERSION.fullmatch(fingerprint):
            raise ValueError("Official card fingerprint is unavailable")
        lines = visible_lines(card)
        grades = line_grades(lines, grade_text)
        result["lines"] = grades
        for label, grade in grades.items():
            if grade.get("over_grade"):
                findings.append(f"{label} reading grade {grade['grade']:g} exceeds {MAX_GRADE:g}")
            if grade.get("over_length"):
                findings.append(f"{label} has {grade['words']} words, above the {MAX_WORDS}-word line limit")
        if not isinstance(review, dict) or review.get("card_sha256") != digest:
            raise ValueError("Checklist review is missing or applies to different card bytes")
        stats, reasons = rubric_scores(lines, card, review)
        result["rubric"] = stats
        result["checks"] = review["checks"]
        findings.extend(reasons)
    except (TypeError, ValueError) as exc:
        findings.append(str(exc))
    result.update(pipeline.gate_record(not findings, findings, by, fingerprint))
    return result


def evaluate(paths, review_path, results):
    data = pipeline.json_object(review_path.read_bytes())
    if type(data.get("schema")) is not int or data["schema"] != 1 or not isinstance(data.get("cards"), dict):
        raise ValueError("Invalid G6 review file")
    references = verified_references(data.get("references"), review_path.parent)
    try:
        grade, installed_version = read_textstat()
        engine = f"textstat {installed_version} Flesch-Kincaid en_US"
        engine_error = None
    except (ImportError, LookupError, OSError) as exc:
        grade = None
        engine = None
        engine_error = f"Offline textstat unavailable ({type(exc).__name__})"

    destination = pipeline.protect_output(results / "G6")
    receipts = {}
    with tempfile.TemporaryDirectory(prefix=".g6-", dir=pipeline.ROOT) as tmp:
        loaded, errors = pipeline.load_cards(paths, Path(tmp))
        fingerprints, fingerprint_error = pipeline.find_versions(pipeline.find_tool("perl"), Path(tmp), set(loaded))
        for path in paths:
            id = path.stem
            raw, card = loaded.get(id, (None, None))
            problems = [x for x in (errors.get(id), engine_error, fingerprint_error) if x]
            fingerprint = fingerprints.get(id)
            if problems:
                receipt = pipeline.gate_record(False, problems, "Lane D G6 clarity review", fingerprint,
                                               state="blocked")
                receipt["card_sha256"] = pipeline.tracked_digest(raw) if raw is not None else None
            else:
                receipt = score_card(raw, card, fingerprint, data["cards"].get(id), references, grade, engine)
                if path.read_bytes() != raw:
                    receipt = {**receipt, **pipeline.gate_record(False, ["Card changed during G6 review"],
                                                                 receipt["by"], fingerprint, state="stale")}
            pipeline.write_json(destination / path.name, receipt)
            receipts[id] = receipt
    return receipts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cards", nargs="*", type=Path, help="Card JSON files or directories")
    parser.add_argument("--review", required=True, type=Path, help="Exact-card checklist JSON")
    parser.add_argument("--results", type=Path, default=pipeline.RESULTS)
    args = parser.parse_args(argv)
    try:
        receipts = evaluate(pipeline.card_paths(args.cards), args.review, args.results)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    passed = sum(record["pass"] for record in receipts.values())
    print(f"G6: {passed} cleared, {len(receipts) - passed} need readability review")
    return 0 if passed == len(receipts) else 1


if __name__ == "__main__":
    raise SystemExit(main())
