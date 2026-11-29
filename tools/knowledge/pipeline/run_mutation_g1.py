"""Run the existing G1 validator once over the sealed fixture packet."""

from __future__ import annotations

import argparse
from collections import defaultdict
import os
from pathlib import Path
import re
import sys
import tempfile


sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_mutation_packet as packet
import run


SUMMARY = re.compile(r"^(\d+) card file\(s\), (\d+) problem\(s\), 0 approved card\(s\) written to ")


def public_fixtures():
    public = run.json_object(packet.PACKET.read_bytes())
    paths = run.card_paths([packet.FIXTURES])
    actual = {path.name: packet.digest(path.read_bytes()) for path in paths}
    if actual != public["files"] or len(actual) != public["fixture_count"]:
        raise ValueError("Frozen fixture hashes do not match the packet index")
    return paths


def review_stdout(proc, cards):
    lines = proc.stdout.decode("utf-8", errors="strict").splitlines()
    summaries = [SUMMARY.match(line) for line in lines if SUMMARY.match(line)]
    problems = defaultdict(int)
    for line in lines:
        if line.startswith("problem: "):
            prefix, _, _ = line.partition(": ")
            entry = line[len(prefix) + 2:].split(": ", 1)[0]
            if entry not in cards:
                raise ValueError("Validator reported an unrecognised fixture")
            problems[entry] += 1
    passed = {
        card_id
        for card_id, card in cards.items()
        if lines.count(f"ok   {card_id:<34} {'draft':<8} {card['title']}") == 1
    }
    expected = (len(cards), sum(problems.values()))
    if (len(summaries) != 1 or tuple(map(int, summaries[0].groups())) != expected
            or proc.returncode != int(bool(problems)) or passed & set(problems)
            or (passed | set(problems)) != set(cards)):
        raise ValueError("Validator output does not account for every fixture exactly once")
    return passed


def batch_g1(kit_docs, results, build):
    kit_docs = kit_docs.resolve()
    if not kit_docs.is_dir():
        raise ValueError("The installed kit documents directory is unavailable")
    perl, pdftotext = run.find_tool("perl"), run.find_tool("pdftotext")
    if not perl or not pdftotext:
        raise ValueError("Perl and pdftotext are required for the fixture validator")
    paths = public_fixtures()
    target = run.protect_output(results / "G1")
    by = f"knowledge/build.pl sha256:{run.tracked_digest(build.read_bytes())}"
    with tempfile.TemporaryDirectory(prefix=".mutation-g1-", dir=run.ROOT) as directory:
        scratch = Path(directory)
        copies = scratch / "cards"
        copies.mkdir()
        cards = {}
        for path in paths:
            raw = path.read_bytes()
            card = run.json_object(raw)
            if card.get("status") != "draft" or card.get("fixture") != packet.FIXTURE_NOTE:
                raise ValueError("Only draft-only packet fixtures may be evaluated")
            cards[path.stem] = card
            (copies / path.name).write_bytes(raw)
        versions, reason = run.find_versions(perl, copies, set(cards))
        if reason is not None:
            raise ValueError(reason)
        compiled = scratch / "checked.json"
        env = dict(os.environ, KNOWLEDGE_ROOT=run.relative_temp(scratch),
                   KNOWLEDGE_OUT=run.relative_temp(compiled), KIT_DOCS=kit_docs.as_posix())
        env["PATH"] = str(Path(pdftotext).parent) + os.pathsep + env.get("PATH", "")
        proc = run.invoke([perl, str(build), "-v"], env=env, timeout=240)
        passed = review_stdout(proc, cards)
        if not compiled.is_file() or run.json_object(compiled.read_bytes()) != {"version": 1, "cards": []}:
            raise ValueError("Fixture build did not produce the expected empty shipping artifact")
        for card_id in cards:
            why = [] if card_id in passed else run.build_reasons(proc.stdout, card_id, proc.returncode)
            record = run.gate_record(card_id in passed, why, by, versions[card_id])
            run.write_json(target / f"{card_id}.json", record)
    return len(cards), len(passed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit-docs", type=Path, required=True)
    parser.add_argument("--results", type=Path, default=run.RESULTS)
    parser.add_argument("--verifier", type=Path, default=run.BUILD)
    args = parser.parse_args()
    try:
        total, passed = batch_g1(args.kit_docs, args.results, args.verifier.resolve())
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(f"G1 evaluated {total} fixtures: {passed} passed, {total - passed} flagged")


if __name__ == "__main__":
    main()
