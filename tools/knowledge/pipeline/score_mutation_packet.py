"""Freeze gate outcomes before opening the private planted-error key."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_mutation_packet as packet
import run
from run_mutation_g1 import public_fixtures


ADMIN_FAILURES = re.compile(
    r"scoring failed|invalid model|fingerprint|fresh evidence review required|"
    r"result is missing|validator failed|unreadable|no reviewed evidence|"
    r"kit manifest changed|could not be validated|unavailable",
    re.I,
)
AVAILABLE = {"pass", "flag"}


def result_status(path, version):
    try:
        raw = path.read_bytes()
        record = run.json_object(raw)
    except FileNotFoundError:
        return {"status": "missing"}
    except (OSError, ValueError):
        return {"status": "invalid"}
    passed, reasons, by = record.get("pass"), record.get("reasons"), record.get("by")
    if (record.get("card_version") != version or type(passed) is not bool
            or not isinstance(reasons, list)
            or not all(isinstance(reason, str) and reason.strip() for reason in reasons)
            or not isinstance(by, str) or not by.strip() or bool(reasons) == passed):
        return {"status": "invalid", "sha256": packet.digest(raw)}
    status = "pass" if passed else "flag"
    if not passed and any(ADMIN_FAILURES.search(reason) for reason in reasons):
        status = "unavailable"
    return {"status": status, "sha256": packet.digest(raw), "by": by, "reasons": reasons}


def freeze(results):
    paths = public_fixtures()
    versions = run.json_object((packet.FIXTURES.parent / "mutation-versions.json").read_bytes())
    if set(versions) != {path.stem for path in paths}:
        raise ValueError("Fixture fingerprints do not match the public packet")
    outcomes = {}
    for path in paths:
        card_id = path.stem
        version = versions[card_id]
        if not isinstance(version, str) or not run.VERSION.fullmatch(version):
            raise ValueError("Fixture fingerprint is malformed")
        gates = {gate: result_status(results / gate / path.name, version) for gate in run.GATES}
        drafter = run.json_object(path.read_bytes()).get("drafted_by", "")
        banned = {"gpt"} | run.families(drafter or "")
        families = {}
        for gate in ("G3", "G4"):
            record = gates[gate]
            if record["status"] not in AVAILABLE:
                continue
            known = run.families(record["by"])
            if len(known) != 1 or known & banned:
                record["status"] = "invalid"
            else:
                families[gate], = known
        if len(families) == 2 and families["G3"] == families["G4"]:
            for gate in families:
                gates[gate]["status"] = "invalid"
        outcomes[card_id] = gates
    return {
        "packet_sha256": packet.digest(packet.PACKET.read_bytes()),
        "fixtures": outcomes,
    }


def exact_g1(result):
    return result["status"] == "flag" and any(
        reason.startswith("numbers not in the quotes:")
        or reason.startswith("quote not found word for word in ")
        for reason in result.get("reasons", ())
    )


def summarize(frozen, key, attribution=None):
    outcomes = frozen["fixtures"]
    if set(key) != set(outcomes):
        raise ValueError("Frozen outcomes and sealed key identify different fixtures")
    controls = {}
    mutants = {}
    for fixture, entry in key.items():
        if entry["role"] == "original-control":
            if entry["source_id"] in controls:
                raise ValueError("Duplicate original control")
            controls[entry["source_id"]] = fixture
        elif entry["role"] == "mutant" and entry["defect"] in packet.CATEGORIES:
            mutants[fixture] = entry
        else:
            raise ValueError("Unexpected sealed-key entry")
    if any(case["source_id"] not in controls for case in mutants.values()):
        raise ValueError("A mutant has no original control")
    attribution = attribution or {}
    if not set(attribution) <= set(mutants):
        raise ValueError("Only blinded mutant IDs may receive defect attribution")
    inspected = {}
    per_gate = {}
    categories = {kind: Counter() for kind in packet.CATEGORIES}
    for fixture, case in mutants.items():
        answer = outcomes[fixture]
        before = outcomes[controls[case["source_id"]]]
        target_results = attribution.get(fixture, {})
        attributable = set()
        for gate, item in target_results.items():
            if (gate not in run.GATES or not isinstance(item, str) or not item.strip()
                    or answer[gate]["status"] != "flag" or before[gate]["status"] not in AVAILABLE):
                raise ValueError(f"Invalid independent attribution for {fixture} {gate}")
            attributable.add(gate)
        if before["G1"]["status"] == "pass" and exact_g1(answer["G1"]):
            attributable.add("G1")
        complete = all(answer[gate]["status"] in AVAILABLE and before[gate]["status"] in AVAILABLE
                       for gate in run.GATES)
        inspected[fixture] = {"attributed": sorted(attributable), "complete_pair": complete}
        category = categories[case["defect"]]
        category["cases"] += 1
        category["attributed"] += bool(attributable)
        category["complete_pair"] += complete
    for gate in run.GATES:
        baseline = Counter(outcomes[fixture][gate]["status"] for fixture in controls.values())
        mutant = Counter(outcomes[fixture][gate]["status"] for fixture in mutants)
        per_gate[gate] = {
            "controls": dict(baseline),
            "mutants": dict(mutant),
            "paired_new_flags": sum(
                outcomes[controls[case["source_id"]]][gate]["status"] == "pass"
                and outcomes[fixture][gate]["status"] == "flag"
                for fixture, case in mutants.items()
            ),
            "attributed_detections": sum(gate in item["attributed"] for item in inspected.values()),
        }
    complete = sum(item["complete_pair"] for item in inspected.values())
    return {
        "controls": len(controls),
        "mutants": len(mutants),
        "complete_pairs": complete,
        "attributed_detections": sum(bool(item["attributed"]) for item in inspected.values()),
        "full_test_possible": complete == len(mutants),
        "per_gate": per_gate,
        "per_category": {kind: dict(counts) for kind, counts in categories.items()},
        "unattributed": [fixture for fixture, verdict in inspected.items() if not verdict["attributed"]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=run.RESULTS)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--attribution", type=Path)
    args = parser.parse_args()
    try:
        if args.snapshot.exists():
            raise ValueError("Use a new snapshot file for each frozen scoring round")
        snapshot = freeze(args.results)
        run.write_json(run.protect_output(args.snapshot), snapshot)
        public = run.json_object(packet.PACKET.read_bytes())
        raw_key = packet.SEAL.read_bytes()
        if packet.digest(raw_key) != public["key_sha256"]:
            raise ValueError("The private scoring key does not match the public seal")
        private = run.json_object(raw_key)
        if private["round"] != public["round"]:
            raise ValueError("Scoring key belongs to a different fixture round")
        attribution = run.json_object(args.attribution.read_bytes()) if args.attribution else None
        scored = summarize(snapshot, private["cards"], attribution)
        missed = scored.pop("unattributed")
        summary = args.snapshot.with_name(f"{args.snapshot.stem}-summary.json")
        run.write_json(summary, scored)
        if scored["full_test_possible"]:
            run.write_json(args.snapshot.with_name(f"{args.snapshot.stem}-unattributed.json"), missed)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(scored, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
