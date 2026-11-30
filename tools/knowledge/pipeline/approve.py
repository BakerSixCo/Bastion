"""Verify or approve explicitly selected cards against the latest released gate proof."""

from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline


OWNER_QUEUE = "origin/claude/hello-e9r4rq:docs/chatgpt-tasks/QUEUE.md"
APPROVER = f"pipeline {pipeline.RELEASE_VERSION}"
STAMP = f"Card pipeline {pipeline.RELEASE_VERSION} passed the planted-error test"
ROUND_REF = re.compile(r"refs/heads/chatgpt/card-mutation-round([1-9][0-9]*)\Z")
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
VETO = pipeline.PIPELINE / "veto.txt"
DIGEST = pipeline.ROOT / "docs/chatgpt-tasks/card-digest.md"
LOCK = pipeline.PIPELINE / ".approval-lock"
PROOF_NAME = "release-proof.json"
KEY_NAME = "released-key.json"


def stamp_present(text):
    for line in text.splitlines():
        stripped = re.sub(r"^[-*] ", "", line.strip())
        if stripped.startswith("**") and stripped.endswith("**"):
            stripped = stripped[2:-2]
        if stripped in {STAMP, f"{STAMP}."}:
            return True
    return False


def release_is_authorized():
    try:
        record = pipeline.invoke(["git", "show", OWNER_QUEUE], timeout=20)
        return record.returncode == 0 and stamp_present(record.stdout.decode("utf-8"))
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return False


def approved_card(raw, verdict):
    if verdict.get("status") != "ready" or verdict.get("card_sha256") != pipeline.tracked_digest(raw):
        return None
    version = verdict.get("card_version")
    gates = verdict.get("gates", {})
    if (verdict.get("pipeline") != pipeline.PIPELINE_NAME or not isinstance(version, str)
            or not pipeline.VERSION.fullmatch(version) or not isinstance(gates, dict)
            or set(gates) != set(pipeline.GATES)
            or any(not isinstance(result, dict) or result.get("pass") is not True
                   or result.get("state") != "passed" or result.get("reasons") != []
                   or result.get("card_version") != version for result in gates.values())):
        return None
    card = pipeline.json_object(raw)
    if card.get("status") not in ("draft", "reviewed") or card.get("id") != verdict.get("id"):
        return None
    return {**card, "status": "approved", "approved_by": APPROVER, "approval_verdict": verdict}


def git_output(*args):
    result = pipeline.invoke(["git", *args], timeout=20)
    if result.returncode:
        raise ValueError("Could not verify the published mutation-round refs")
    return result.stdout


def latest_packet():
    refs = git_output("for-each-ref", "--format=%(refname) %(objectname)",
                      "refs/heads/chatgpt/card-mutation-round*").decode("ascii")
    rounds = []
    for line in refs.splitlines():
        name, revision = line.split()
        match = ROUND_REF.fullmatch(name)
        if match and HEX40.fullmatch(revision):
            rounds.append((int(match[1]), revision))
    for number, revision in sorted(rounds, reverse=True):
        path = f"tools/knowledge/pipeline/mutants-r{number}/packet-index.txt"
        if git_output("ls-tree", "-r", "--name-only", revision, "--", path):
            packet_revision = git_output("log", "-1", "--format=%H", revision, "--", path).decode("ascii").strip()
            if not HEX40.fullmatch(packet_revision):
                raise ValueError("Could not pin the latest published mutation index")
            return packet_revision, git_output("show", f"{packet_revision}:{path}")
    raise ValueError("No published fresh mutation round")


def valid_version_label(value):
    return (isinstance(value, str) and 0 < len(value) <= 200 and value == value.strip()
            and value.isprintable() and "`" not in value)


def require_score(value, total, label):
    if (not isinstance(value, dict) or value.keys() != {"caught", "total"}
            or type(value["caught"]) is not int or type(value["total"]) is not int
            or value["caught"] != total or value["total"] != total):
        raise ValueError(f"The latest mutation round needs 100% attributable coverage for {label}")


def read_release(results):
    revision, packet_raw = latest_packet()
    packet = pipeline.json_object(packet_raw)
    key_hash = packet.get("key_sha256")
    classes = packet.get("class_counts")
    planted = packet.get("planted_defects")
    controls = packet.get("original_controls")
    files = packet.get("files")
    if (type(packet.get("schema")) is not int or packet["schema"] != 1
            or not isinstance(key_hash, str) or not HEX64.fullmatch(key_hash)
            or not isinstance(classes, dict) or not classes
            or any(not valid_version_label(k) or type(n) is not int or n < 1 for k, n in classes.items())
            or type(planted) is not int or planted != sum(classes.values())
            or type(controls) is not int or controls < 1
            or not isinstance(files, dict) or len(files) != planted + controls
            or any(not name.endswith(".json") or not pipeline.CARD_ID.fullmatch(name[:-5])
                   or not isinstance(h, str) or not HEX64.fullmatch(h) for name, h in files.items())
            or packet.get("fixture_count") != len(files)):
        raise ValueError("The latest public mutation index is incomplete or invalid")

    packet_hash = pipeline.tracked_digest(packet_raw)
    proof = pipeline.json_object((results / PROOF_NAME).read_bytes())
    if (type(proof.get("schema")) is not int or proof["schema"] != 1
            or proof.get("pipeline") != pipeline.PIPELINE_NAME
            or proof.get("packet_revision") != revision or proof.get("packet_index_sha256") != packet_hash
            or proof.get("key_sha256") != key_hash):
        raise ValueError("The release proof does not identify the latest published mutation round")
    versions = proof.get("gate_versions")
    if (not isinstance(versions, dict) or versions.keys() != set(pipeline.GATES)
            or any(not valid_version_label(v) for v in versions.values())):
        raise ValueError("The release proof requires an exact version for every gate")
    require_score(proof.get("combined"), planted, "the combined gates")
    per_class = proof.get("per_class")
    if not isinstance(per_class, dict) or per_class.keys() != classes.keys():
        raise ValueError("The release proof does not cover all published planted classes")
    for name, total in classes.items():
        require_score(per_class[name], total, name)
    released_key = (results / KEY_NAME).read_bytes()
    if pipeline.tracked_digest(released_key) != key_hash:
        raise ValueError("The released scoring key does not match the public seal")
    return proof


def parse_veto(raw):
    veto = set()
    for line in raw.decode("utf-8").splitlines():
        entry = line.partition("#")[0].strip()
        if entry and not pipeline.CARD_ID.fullmatch(entry):
            raise ValueError("The veto list contains an invalid card identifier")
        if entry:
            veto.add(entry)
    return veto


def selected_cards(ids):
    if len(ids) != len(set(ids)) or any(not pipeline.CARD_ID.fullmatch(i) for i in ids):
        raise ValueError("Provide unique original card IDs in lower-case hyphenated form")
    named = [pipeline.CARDS.resolve() / f"{i}.json" for i in ids]
    paths = pipeline.card_paths(named)
    if paths != named or any(p.parent != pipeline.CARDS.resolve() for p in paths):
        raise ValueError("Only original card files are eligible for approval")
    return paths


def plan_approval(paths, results, kit_docs, proof):
    sources = {p: p.read_bytes() for p in paths}
    versions = proof["gate_versions"]
    source_receipts = {}
    kit_hash = pipeline.manifest_digest(kit_docs.parent / "sources.json")
    with tempfile.TemporaryDirectory(prefix=".approval-check-", dir=pipeline.ROOT) as temp:
        scratch = Path(temp)
        for gate in pipeline.GATES[1:]:
            target = scratch / gate
            target.mkdir()
            for path, raw_card in sources.items():
                receipt_path = pipeline.protect_output(results / gate) / path.name
                raw = receipt_path.read_bytes()
                source_receipts[receipt_path] = raw
                record = pipeline.json_object(raw)
                if record.get("card_sha256") != pipeline.tracked_digest(raw_card):
                    raise ValueError(f"{path.stem} {gate} has no evidence for the exact current card")
                if record.get("gate_version", record.get("by")) != versions[gate]:
                    raise ValueError(f"{path.stem} {gate} version differs from the qualified gate")
                if gate == "G2" and record.get("kit_manifest_sha256") != kit_hash:
                    raise ValueError(f"{path.stem} G2 evidence applies to a different kit manifest")
                (target / path.name).write_bytes(raw)
        for gate in pipeline.HOSTILE_GATES:
            name = f"{gate}.json"
            receipt_path = pipeline.protect_output(results / "qualification") / name
            if receipt_path.is_file():
                raw = receipt_path.read_bytes()
                source_receipts[receipt_path] = raw
                (scratch / "qualification").mkdir(exist_ok=True)
                # Receipts are pinned to the original file bytes, including formatting.
                (scratch / "qualification" / name).write_bytes(raw)
        verdicts = pipeline.evaluate(paths, scratch, kit_docs)

    planned = {}
    for path, raw in sources.items():
        verdict = verdicts[path.stem]
        if verdict["gates"]["G1"].get("by") != versions["G1"]:
            raise ValueError(f"{path.stem} G1 version differs from the qualified validator")
        approval = approved_card(raw, verdict)
        if approval is None:
            bad = [g for g in pipeline.GATES if verdict["gates"][g].get("pass") is not True]
            raise ValueError(f"{path.stem} is not ready for approval" +
                             (f" ({', '.join(bad)})" if bad else ""))
        approval["approval_release"] = {
            key: proof[key] for key in ("packet_revision", "packet_index_sha256", "key_sha256", "gate_versions")
        }
        planned[path] = approval
    return sources, planned, source_receipts, kit_hash


def digest_content(previous, cards, proof):
    text = previous.decode("utf-8").rstrip() if previous else "# Card approval digest"
    when = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    lines = [
        text, "", f"## {when}", "",
        f"Approved by {APPROVER}. Mutation packet `{proof['packet_revision']}`. "
        f"Released key SHA-256 `{proof['key_sha256']}`.", "",
        "| Card | Review fingerprint | Reviewed card SHA-256 |",
        "| --- | --- | --- |",
    ]
    for path, card in cards.items():
        verdict = card["approval_verdict"]
        lines.append(f"| `{path.stem}` | `{verdict['card_version']}` | `{verdict['card_sha256']}` |")
    lines.extend(["", "Gate versions.", ""])
    lines.extend(f"- {gate} `{proof['gate_versions'][gate]}`" for gate in pipeline.GATES)
    return ("\n".join(lines) + "\n").encode("utf-8")


def atomic_bytes(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as handle:
        staged = Path(handle.name)
        try:
            handle.write(data)
            handle.close()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def current_bytes(path):
    return path.read_bytes() if path.exists() else None


def apply_approvals(sources, cards, proof):
    previous = {**sources, DIGEST: current_bytes(DIGEST)}
    encoded = {p: (json.dumps(c, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode("utf-8")
               for p, c in cards.items()}
    encoded[DIGEST] = digest_content(previous[DIGEST], cards, proof)
    applied = []
    try:
        for path, data in encoded.items():
            if current_bytes(path) != previous[path]:
                raise ValueError(f"{path.name} changed before approval was written")
            atomic_bytes(path, data)
            applied.append(path)
    except (OSError, ValueError):
        for path in reversed(applied):
            if current_bytes(path) == encoded[path]:
                if previous[path] is None:
                    path.unlink()
                else:
                    atomic_bytes(path, previous[path])
        raise


@contextmanager
def approval_lock():
    try:
        LOCK.mkdir()
    except FileExistsError as exc:
        raise ValueError("Another approval run holds the lock") from exc
    try:
        yield
    finally:
        LOCK.rmdir()


def execute(args):
    if not release_is_authorized():
        raise ValueError(f"Owner queue has no standalone release stamp: {STAMP}")
    paths = selected_cards(args.ids)
    results = pipeline.protect_output(args.results)
    with nullcontext() if args.verify else approval_lock():
        proof = read_release(results)
        veto_raw = VETO.read_bytes()
        vetoed = set(args.ids) & parse_veto(veto_raw)
        if vetoed:
            raise ValueError(f"Owner veto applies to {', '.join(sorted(vetoed))}")
        kit_docs = args.kit_docs.resolve()
        sources, cards, receipts, kit_hash = plan_approval(paths, results, kit_docs, proof)
        if (not release_is_authorized() or read_release(results) != proof or VETO.read_bytes() != veto_raw
                or pipeline.manifest_digest(kit_docs.parent / "sources.json") != kit_hash
                or any(p.read_bytes() != raw for p, raw in {**sources, **receipts}.items())):
            raise ValueError("Approval inputs changed during verification")
        if not args.verify:
            apply_approvals(sources, cards, proof)
    action = "verified for approval" if args.verify else "approved"
    print(f"{len(cards)} card(s) {action}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Verify without updating cards or the digest")
    parser.add_argument("ids", nargs="+", help="Original card IDs")
    parser.add_argument("--kit-docs", type=Path, default=Path(os.environ.get("KIT_DOCS", pipeline.ROOT / "tools/kit/docs")))
    parser.add_argument("--results", type=Path, default=pipeline.RESULTS)
    args = parser.parse_args(argv)
    try:
        execute(args)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
