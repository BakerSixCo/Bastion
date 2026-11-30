"""Run the card gates and write evidence without changing cards."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hostile_review
import source_checks


ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE = ROOT / "tools/knowledge"
PIPELINE = KNOWLEDGE / "pipeline"
CARDS = KNOWLEDGE / "cards"
RESULTS = PIPELINE / "results"
BUILD = KNOWLEDGE / "build.pl"
SYNC = KNOWLEDGE / "review/sync.pl"
RELEASE_VERSION = "v2"
PIPELINE_NAME = f"card pipeline {RELEASE_VERSION}"
GATES = ("G1", "G2", "G3", "G4", "G5", "G6")
COMPLETE_GATE_STATES = {"passed", "flagged"}
HOSTILE_GATES = ("G3", "G4")
CARD_ID = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
VERSION = re.compile(r"[0-9a-f]{16}\Z")
BUILD_SUMMARY = re.compile(r"^1 card file\(s\), 0 problem\(s\), [01] approved card\(s\) written to ", re.M)
FAMILY_NAMES = {
    "gpt": r"chatgpt|openai|gpt",
    "claude": r"anthropic|claude|fable|opus|sonnet|haiku",
    "qwen": r"qwen",
    "gemma": r"gemma",
    "phi": r"phi",
    "mistral": r"mistral|mixtral|codestral",
    "llama": r"llama",
    "deepseek": r"deepseek",
    "gemini": r"gemini",
    "grok": r"grok",
}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def json_object(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys,
                     parse_constant=reject_constant)
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")
    return obj


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=path.parent,
        prefix=f".{path.name}.", suffix=".tmp", delete=False,
    ) as handle:
        staged = Path(handle.name)
        try:
            json.dump(value, handle, ensure_ascii=False, allow_nan=False, indent=2)
            handle.write("\n")
            handle.close()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def find_tool(name):
    found = shutil.which(name)
    if found or os.name != "nt":
        return found
    git = shutil.which("git")
    if git:
        install = Path(git).resolve().parents[1]
        for folder in ("usr/bin", "ucrt64/bin", "mingw64/bin"):
            found = shutil.which(name, path=str(install / folder))
            if found:
                return found
    return None


def card_paths(inputs):
    files = []
    for path in inputs or (CARDS,):
        path = path.resolve()
        if path.is_dir():
            files.extend(sorted(path.glob("*.json")))
        elif path.is_file() and path.suffix == ".json":
            files.append(path)
        else:
            raise ValueError(f"Expected a card JSON file or directory: {path}")
    if not files:
        raise ValueError("No cards found")
    ids = [path.stem for path in files]
    if any(not CARD_ID.fullmatch(card_id) for card_id in ids):
        raise ValueError("Card filenames must have lower-case, hyphenated identifiers")
    if len(set(ids)) != len(ids):
        raise ValueError("Card identifiers must be unique in a run")
    return files


def relative_temp(path):
    return path.relative_to(ROOT).as_posix()


def tracked_digest(raw):
    return hashlib.sha256(raw).hexdigest()


def json_digest(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return tracked_digest(canonical.encode("utf-8"))


def manifest_digest(path):
    return json_digest(json_object(path.read_bytes()))


def invoke(command, **kwargs):
    return subprocess.run(command, cwd=ROOT, capture_output=True, check=False, **kwargs)


def find_versions(perl, directory, expected):
    if not expected:
        return {}, None
    if not perl:
        return {}, "Perl is unavailable for the review fingerprint"
    try:
        proc = invoke([perl, str(SYNC), "fingerprint", relative_temp(directory)], timeout=60)
        if proc.returncode != 0:
            return {}, f"Review fingerprint command failed (exit {proc.returncode})"
        versions = json_object(proc.stdout)
        if set(versions) != expected or any(
            not isinstance(version, str) or not VERSION.fullmatch(version)
            for version in versions.values()
        ):
            return {}, "Review fingerprint command returned invalid card versions"
        return versions, None
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {}, f"Review fingerprints unavailable ({type(exc).__name__})"


def gate_record(passed, reasons, by, version, *, state=None):
    return {
        "pass": passed,
        "reasons": reasons,
        "by": by,
        "card_version": version,
        "state": state or ("passed" if passed else "flagged"),
    }


def failed(reason, version, by=PIPELINE_NAME, *, state="blocked"):
    return gate_record(False, [reason], by, version, state=state)


def build_findings(stdout, card_id):
    reasons = []
    prefix = f"problem: {card_id}: "
    for line in stdout.decode("utf-8", errors="replace").splitlines():
        if not line.startswith(prefix):
            continue
        reason = line[len(prefix):]
        if reason.startswith("quote not found word for word in "):
            reason = reason.split(": '", 1)[0]
        elif reason.startswith("quote too short:"):
            reason = "Quote is too short"
        reasons.append(reason)
    return list(dict.fromkeys(reasons))


def build_error(returncode):
    if returncode:
        return f"Card validator failed (exit {returncode})"
    return "Card validator did not report one checked card"


def build_reasons(stdout, card_id, returncode):
    return build_findings(stdout, card_id) or [build_error(returncode)]


def run_build(perl, pdftotext, build, kit_docs, scratch, card_id, raw, card, version):
    try:
        by = f"knowledge/build.pl sha256:{tracked_digest(build.read_bytes())}"
    except OSError:
        return failed("Card validator is unavailable", version)
    if not perl:
        return failed("Perl is unavailable for the card validator", version, by)
    if not kit_docs.is_dir():
        return failed("Kit documents directory is unavailable", version, by)
    quotes = card.get("quotes")
    if not pdftotext and isinstance(quotes, list) and any(
        isinstance(quote, dict) and str(quote.get("doc", "")).lower().endswith(".pdf")
        for quote in quotes
    ):
        return failed("pdftotext is unavailable for the PDF quotes", version, by)

    stage = scratch / card_id
    stage_cards = stage / "cards"
    stage_cards.mkdir(parents=True)
    (stage_cards / f"{card_id}.json").write_bytes(raw)
    product = stage / "checked.json"
    environment = dict(os.environ, KNOWLEDGE_ROOT=relative_temp(stage),
                       KNOWLEDGE_OUT=relative_temp(product), KIT_DOCS=kit_docs.as_posix())
    if pdftotext:
        environment["PATH"] = str(Path(pdftotext).parent) + os.pathsep + environment.get("PATH", "")
    try:
        proc = invoke([perl, str(build), "-v"], env=environment, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return failed(f"Card validator could not finish ({type(exc).__name__})", version, by)
    if proc.returncode or not product.is_file() or not BUILD_SUMMARY.search(
        proc.stdout.decode("utf-8", errors="replace")
    ):
        findings = build_findings(proc.stdout, card_id)
        if findings:
            return gate_record(False, findings, by, version)
        return failed(build_error(proc.returncode), version, by)
    return gate_record(True, [], by, version)


def read_gate(path, version, *, kit_digest=None, card_digest=None):
    try:
        result = json_object(path.read_bytes())
    except FileNotFoundError:
        return failed("Gate result is missing", version, state="missing")
    except (OSError, ValueError):
        return failed("Gate result is unreadable or invalid JSON", version, state="invalid")
    by = result.get("by")
    reasons = result.get("reasons")
    passed = result.get("pass")
    if (type(passed) is not bool or not isinstance(by, str) or not by.strip()
            or not isinstance(reasons, list)
            or not all(isinstance(reason, str) and reason.strip() for reason in reasons)):
        return failed("Gate result has invalid pass, reasons or reviewer metadata", version, state="invalid")
    if result.get("card_version") != version or version is None:
        return failed("Gate result applies to a different card fingerprint", version, by, state="stale")
    if card_digest is not None and result.get("card_sha256") != card_digest:
        return failed("Gate result applies to different card bytes", version, by, state="stale")
    evidence_digest = result.get("kit_manifest_sha256")
    if "kit_manifest_sha256" in result and (kit_digest is None or evidence_digest != kit_digest):
        return failed("Gate evidence applies to a different or unavailable kit manifest",
                      version, by, state="stale")
    if passed and reasons:
        return gate_record(False, ["Gate marked pass but also reported findings", *reasons],
                           by, version, state="invalid")
    if not passed and not reasons:
        return failed("Gate reported a failure without a reason", version, by, state="invalid")
    return gate_record(passed, reasons, by, version)


def families(label):
    return {
        family for family, aliases in FAMILY_NAMES.items()
        if re.search(r"(?<![a-z0-9])(?:" + aliases + r")(?=[\W\d_]|$)", label, re.I)
    }


def review_qualifications(results):
    paths = {gate: protect_output(results / "qualification") / f"{gate}.json"
             for gate in HOSTILE_GATES}
    qualifications = {}
    if not any(path.is_file() for path in paths.values()):
        return qualifications
    try:
        from approve import latest_packet
        revision, packet_raw = latest_packet()
        packet = json_object(packet_raw)
    except (OSError, ValueError) as exc:
        return {gate: str(exc) for gate in HOSTILE_GATES}
    for gate, path in paths.items():
        try:
            raw = path.read_bytes()
            record = hostile_review.validate_qualification(
                json_object(raw), gate, revision, packet_raw, packet,
            )
            qualifications[gate] = record, tracked_digest(raw)
        except (OSError, ValueError) as exc:
            qualifications[gate] = str(exc)
    return qualifications


def check_reviewers(gates, card, version, card_digest, card_id, gate_dirs, qualifications):
    drafter = card.get("drafted_by")
    drafter_families = families(drafter) if isinstance(drafter, str) else set()
    identities = {}
    for gate in HOSTILE_GATES:
        result = gates[gate]
        if result["state"] not in COMPLETE_GATE_STATES:
            continue
        by = result["by"]
        try:
            qualified = qualifications.get(gate)
            if not isinstance(qualified, tuple):
                raise ValueError(qualified or "no fresh planted-error qualification result")
            receipt = json_object((gate_dirs[gate] / f"{card_id}.json").read_bytes())
            if receipt.get("card_version") != version or (receipt.get("reasons"), receipt.get("pass")) != (result["reasons"], result["pass"]):
                raise ValueError("hostile review receipt changed during the check")
            identity = hostile_review.matches_receipt(
                receipt, *qualified, card, card_digest,
            )
            family, session = identity
            reviewer_families = families(by)
            if reviewer_families and reviewer_families != {family}:
                raise ValueError("reviewer family does not match its recorded identity")
            if (family in drafter_families or family == card.get("drafter_family")
                    or session in (card.get("drafter_session"), drafter)):
                raise ValueError("hostile reviewer must be independent of the drafter")
            identities[gate] = identity
        except (OSError, ValueError) as exc:
            gates[gate] = failed(str(exc), version, by, state="invalid")
    if len(identities) == 2:
        first, second = identities.values()
        if first[0] == second[0] or first[1] == second[1]:
            for gate in identities:
                gates[gate] = failed("hostile reviews require different model families and sessions",
                                     version, gates[gate]["by"], state="invalid")


def checked_build_version(build):
    try:
        hashes = [hostile_review.text_sha256(path)
                  for path in (build, Path(__file__), Path(source_checks.__file__))]
    except OSError:
        return None
    return "knowledge/build.pl and source checks sha256:" + json_digest(hashes)


def check_source_rules(gate, card, card_digest, version, kit_digest, sources, path, gate_version):
    if gate_version is not None:
        gate["by"] = gate_version
    if not gate["pass"]:
        return
    if not kit_digest or not gate_version:
        gate.update(failed("Source checks require a verified kit manifest and validator version",
                           version, gate["by"]))
        return
    try:
        try:
            review = json_object(path.read_bytes())
        except FileNotFoundError:
            review = {}
        source_review = review.get("source_checks")
        if source_review is None:
            source_review = {}
        elif (review.get("card_sha256") != card_digest or review.get("card_version") != version
              or review.get("kit_manifest_sha256") != kit_digest):
            raise ValueError("source-check review applies to a different card or kit manifest")
        checked_review = read_gate(path, version, kit_digest=kit_digest, card_digest=card_digest)
        if source_review and checked_review["state"] not in COMPLETE_GATE_STATES:
            raise ValueError("source check needs a valid G2 ledger receipt")
        if not isinstance(source_review, dict) or source_review.keys() - {"line_quotes", "decisions"}:
            raise ValueError("source-check review is invalid")
        findings = source_checks.inspect_card(card, sources.locate, source_review.get("line_quotes"))
        remaining = source_checks.apply_decisions(findings, source_review.get("decisions", {}))
    except (KeyError, OSError, TypeError, ValueError) as exc:
        gate.update(failed(f"Source checks could not finish: {exc}", version, gate["by"]))
        return
    if remaining:
        gate.update(gate_record(False, [value.description() for value in remaining], gate["by"], version))


def load_cards(paths, snapshots):
    loaded = {}
    errors = {}
    for path in paths:
        card_id = path.stem
        try:
            raw = path.read_bytes()
            card = json_object(raw)
            if card.get("id") != card_id:
                raise ValueError("Card identifier does not match its filename")
            quote_docs = card.get("quotes")
            if isinstance(quote_docs, list):
                for quote in quote_docs:
                    doc = quote.get("doc") if isinstance(quote, dict) else None
                    if not isinstance(doc, str) or not doc or "\\" in doc or ":" in doc:
                        raise ValueError("Quote document must be a relative kit path")
                    if Path(doc).is_absolute() or ".." in Path(doc).parts:
                        raise ValueError("Quote document must stay in the kit")
            (snapshots / path.name).write_bytes(raw)
            loaded[card_id] = (raw, card)
        except (OSError, ValueError) as exc:
            errors[card_id] = f"Invalid card input: {exc}"
    return loaded, errors


def protect_output(path):
    path = path.resolve()
    protected = (CARDS, KNOWLEDGE / "flows", ROOT / "tools/kit", ROOT / "android")
    if any(path.is_relative_to(folder.resolve()) for folder in protected):
        raise ValueError(f"Results must be written outside protected paths: {path}")
    return path


def evaluate(paths, results, kit_docs, *, build=BUILD):
    results = protect_output(results)
    gate_dirs = {gate: protect_output(results / gate) for gate in (*GATES, "verdict")}
    perl, pdftotext = find_tool("perl"), find_tool("pdftotext")
    try:
        manifest = json_object((kit_docs.parent / "sources.json").read_bytes())
        entries = source_checks.manifest_files(manifest)
        kit_digest = json_digest(manifest)
    except (OSError, ValueError):
        entries, kit_digest = {}, None
    source_reader = source_checks.SourceText(kit_docs, pdftotext, entries)
    qualifications = review_qualifications(results)
    build_version = checked_build_version(build)
    with tempfile.TemporaryDirectory(prefix=".card-pipeline-", dir=ROOT) as tmp:
        scratch = Path(tmp)
        snapshots = scratch / "fingerprints"
        snapshots.mkdir()
        loaded, errors = load_cards(paths, snapshots)
        versions, fingerprint_error = find_versions(perl, snapshots, set(loaded))
        verdicts = {}
        for path in paths:
            card_id = path.stem
            version = versions.get(card_id)
            raw, card = loaded.get(card_id, (None, {}))
            if raw is None:
                gates = {gate: failed(errors[card_id], None) for gate in GATES}
            elif version is None:
                gates = {gate: failed(fingerprint_error, None) for gate in GATES}
            else:
                card_digest = tracked_digest(raw)
                gates = {"G1": run_build(perl, pdftotext, build, kit_docs, scratch, card_id,
                                         raw, card, version)}
                gates.update({
                    gate: read_gate(
                        gate_dirs[gate] / f"{card_id}.json", version, kit_digest=kit_digest,
                        card_digest=card_digest if gate in (*HOSTILE_GATES, "G6") else None,
                    )
                    for gate in GATES[1:]
                })
                check_source_rules(gates["G1"], card, card_digest, version, kit_digest,
                                   source_reader, gate_dirs["G2"] / f"{card_id}.json", build_version)
                check_reviewers(gates, card, version, card_digest, card_id, gate_dirs, qualifications)
                try:
                    unchanged = path.read_bytes() == raw
                except OSError:
                    unchanged = False
                if not unchanged:
                    gates = {
                        gate: failed("Card changed during the gate run", version, result["by"], state="stale")
                        for gate, result in gates.items()
                    }
            verdict = {
                "id": card_id,
                "pipeline": PIPELINE_NAME,
                "card_version": version,
                "card_sha256": tracked_digest(raw) if raw is not None else None,
                "status": "ready" if all(gates[gate]["pass"] for gate in GATES) else "needs-fix",
                "missing_gates": [gate for gate in GATES if gates[gate]["state"] not in COMPLETE_GATE_STATES],
                "flagged_gates": [gate for gate in GATES if gates[gate]["state"] == "flagged"],
                "gates": gates,
            }
            filename = f"{card_id}.json"
            write_json(gate_dirs["G1"] / filename, gates["G1"])
            write_json(gate_dirs["verdict"] / filename, verdict)
            verdicts[card_id] = verdict
    return verdicts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cards", nargs="*", type=Path, help="Card files or directories (default: original cards)")
    parser.add_argument("--kit-docs", type=Path, default=Path(os.environ.get("KIT_DOCS", ROOT / "tools/kit/docs")))
    parser.add_argument("--results", type=Path, default=RESULTS, help="Gate input and verdict output directory")
    args = parser.parse_args()
    try:
        verdicts = evaluate(card_paths(args.cards), args.results, args.kit_docs.resolve())
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    ready = sum(verdict["status"] == "ready" for verdict in verdicts.values())
    print(f"{len(verdicts)} card(s): {ready} ready, {len(verdicts) - ready} need fixes")
    for card_id, verdict in verdicts.items():
        parts = []
        missing = []
        for gate in verdict["missing_gates"]:
            detail = verdict["gates"][gate]["state"]
            if gate in HOSTILE_GATES:
                detail += ", qualified independent reviewer"
            missing.append(f"{gate} ({detail})")
        if missing:
            parts.append("gate results needed " + ", ".join(missing))
        if verdict["flagged_gates"]:
            parts.append("Findings " + ", ".join(verdict["flagged_gates"]))
        print(f"{card_id} - " + ". ".join(parts or ["all six gates passed"]))
    return 0 if ready == len(verdicts) else 1


if __name__ == "__main__":
    raise SystemExit(main())
