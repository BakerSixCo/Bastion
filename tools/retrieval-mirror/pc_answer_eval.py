"""Run the checked-answer gate on the PC and compare the recorded phone cohort."""

import argparse
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from hashlib import file_digest, sha256
import json
from pathlib import Path
import sqlite3
from subprocess import check_output
from tempfile import NamedTemporaryFile
from time import monotonic

from build_index import DEFAULT_KIT
from pc_answer_check import CheckFailure, check
from pc_answer_llama import LlamaRequestError, LlamaServer, MODEL_FILENAME
from pc_answer_prompts import (
    ANSWER_MAX_TOKENS,
    ANSWER_SYSTEM,
    JUDGE_MAX_TOKENS,
    JUDGE_SCHEMA,
    JUDGE_SYSTEM,
    NO_ANSWER,
    QUERY_PLAN_MAX_TOKENS,
    QUERY_PLAN_SCHEMA,
    QUERY_PLAN_SYSTEM,
    answer_prompt,
    judge_prompt,
    judge_responds,
    parse_query_plan,
    query_plan_prompt,
)
from retrieve import Retriever
from zim_search import ZimLibrary


REPO = Path(__file__).resolve().parents[2]
PHONE_ROOT = REPO.parent / "Bastion-chatgpt"
PHONE_REPORT = PHONE_ROOT / "android/build/checked-answer-eval-1"
PHONE_FIXTURE = "checked-answer-eval-1-15a3c7b7.json"
FIXTURE_SHA = "2578562c5abce663182596f7d0108a40080aa58421a3671a15bc3a8d1f13c735"
PHONE_RESULTS_SHA = "efddba486f4c9ef36798eac6fa1a3aee7cb7aa8327858def68a0cb01f791f0bc"
PHONE_REVIEW_SHA = "ecec89c83143703385b681078e43301f78ab582c75d6dd1cf99b14026c9df8a2"
PHONE_DB = PHONE_ROOT / "tools/kit/out/device-db/bastion.db"
PHONE_DB_SHA = "59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146"
PHONE_HISTORIC = "60936ea:android/app/src/main/assets/library/historic.json"
HISTORIC_SHA = "22cdd53267dd893a3210b812ae7abd639ec2775575e223ae23c86551aad08b4f"
PC_MODEL_SHA = "8e30dff3ac4c8434c49a7036fa15564bdbb6044e42bf04550bf1a096ad7e6a52"
PORT_REVISION = "3ed8e061750d83ea1eeb0a2a4533816517426d5d"
ARCHIVE_NAMES = {
    "irp.fas.org_en_military-medicine_2026-10.zim",
    "nhs.uk_en_medicines_2026-09b.zim",
    "wikipedia_en_medicine_nopic_2026-10.zim",
    "wwwnc.cdc.gov_en_all_2024-11.zim",
}


@dataclass(frozen=True)
class GateResult:
    shown: str
    passages: tuple
    failed: CheckFailure | None
    stage: str
    missing: tuple[str, ...] = ()

    @property
    def is_answer(self):
        return self.failed is None


def two_paths(model, question, search, on_stage=None, known_plan=None, *, on_call=None):
    """Kotlin CheckedAnswer.twoPaths using the same original question for both prompts."""
    notify = on_stage or (lambda _stage: None)
    record = on_call or (lambda _stage, _text, _error: None)

    def constrained(stage, system, prompt, schema, limit):
        try:
            text = model.generate_json(system, prompt, schema, limit)
        except Exception as error:
            record(stage, None, error)
            return None
        record(stage, text, None)
        return text

    def check_path(passages, stage, restated):
        draft = model.generate(ANSWER_SYSTEM, answer_prompt(question, passages), ANSWER_MAX_TOKENS)
        record(f"{stage}-answer", draft, None)
        decision = check(question, draft, passages, restated=restated)
        if not decision.is_answer:
            return decision.shown, decision.failed, tuple(decision.missing)
        response = constrained(
            f"{stage}-judge", JUDGE_SYSTEM, judge_prompt(question, decision.shown), JUDGE_SCHEMA, JUDGE_MAX_TOKENS,
        )
        if not judge_responds(response):
            return NO_ANSWER, CheckFailure.OFF_TARGET, ()
        return decision.shown, None, ()

    notify("Understanding the question\u2026")
    plan = known_plan
    if plan is None:
        raw_plan = constrained(
            "plan", QUERY_PLAN_SYSTEM, query_plan_prompt(question), QUERY_PLAN_SCHEMA, QUERY_PLAN_MAX_TOKENS,
        )
        plan = parse_query_plan(raw_plan) if raw_plan is not None else None
    if plan is None:
        return GateResult(NO_ANSWER, (), CheckFailure.REFUSAL, "plan")

    notify(f"Searching for \u201c{plan.keyword}\u201d\u2026")
    restated_passages = tuple(search(plan.keyword, True))
    if not restated_passages:
        return GateResult(NO_ANSWER, (), CheckFailure.REFUSAL, "restated-search")
    notify("Writing the answer\u2026")
    shown, failure, missing = check_path(restated_passages, "restated", plan.standalone)
    if failure is not None:
        return GateResult(NO_ANSWER, restated_passages, failure, "restated", missing)

    notify("Cross-checking with a second search\u2026")
    raw_passages = tuple(search(question, False))
    if not raw_passages:
        return GateResult(NO_ANSWER, restated_passages, CheckFailure.REFUSAL, "raw-search")
    _, failure, missing = check_path(raw_passages, "raw", plan.standalone)
    if failure is not None:
        return GateResult(NO_ANSWER, restated_passages, failure, "raw", missing)
    return GateResult(shown, restated_passages, None, "both")


def digest_file(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def pinned_json(path, expected_sha):
    if digest_file(path) != expected_sha:
        raise ValueError(f"Input hash mismatch for {path}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_cohort(capture):
    cases = pinned_json(capture / PHONE_FIXTURE, FIXTURE_SHA)["cases"]
    phone_rows = pinned_json(capture / "case-results.json", PHONE_RESULTS_SHA)
    ids = [row["id"] for row in cases]
    if len(ids) != 155 or len(set(ids)) != 155 or ids != [row["id"] for row in phone_rows]:
        raise ValueError("Expected the exact 155 ordered fixture cases and phone results")
    citations = pinned_json(capture / "review-queue.json", PHONE_REVIEW_SHA)
    citations_by_id = {row["id"]: row["evidence"] for row in citations}
    shown_ids = {row["id"] for row in phone_rows if not row["exact_no_answer"]}
    if len(citations_by_id) != len(citations) or set(citations_by_id) != shown_ids:
        raise ValueError("Expected cited evidence for all 43 displayed phone cases")
    return cases, phone_rows, citations_by_id


def body_digest(text):
    return sha256(" ".join(text.split()).casefold().encode("utf-8")).hexdigest()


def source_locator(passage):
    return {
        "index": passage.index, "file": passage.file, "label": passage.label,
        "ordinal": passage.chunk, "tier": passage.tier.name, "zim_path": passage.zim_path,
        "normalized_body_sha256": body_digest(passage.plain_text),
    }


def run_case(model, retriever, case):
    calls = []
    searches = []
    stages = []
    errors = []

    def read(wording, restated):
        passages = retriever.retrieve(wording, k=5)
        searches.append({
            "path": "restated" if restated else "raw", "wording": wording,
            "passages": [source_locator(p) for p in passages],
        })
        return passages

    def record(stage, output, error):
        if error is None:
            calls.append({"call": stage, "output": output})
        else:
            errors.append(error)

    started = monotonic()
    result = two_paths(model, case["question"], read, stages.append, on_call=record)
    if errors:
        # A failed server request is a failed run, not a comparable model refusal.
        raise LlamaRequestError(f"Cannot compare {case['id']} due to a model request error") from errors[0]
    return {
        "id": case["id"], "cat": case["cat"], "topic": case["topic"],
        "stage": result.stage, "failed": result.failed.value if result.failed else None,
        "missing": result.missing, "shown": result.shown,
        "exact_no_answer": result.shown == NO_ANSWER, "seconds": round(monotonic() - started, 3),
        "stages": stages, "model_calls": calls, "searches": searches,
    }


def failure(row):
    value = row["failed"]
    return None if value in (None, "None", "") else value


_BOUNDARIES = {
    "plan": 0, "restated-search": 1, "restated": 2, "raw-search": 3, "raw": 4, "both": 5,
}


def cite_comparison(pc, phone_citations):
    if not phone_citations:
        return None
    restated = next((row for row in pc.get("searches", ()) if row["path"] == "restated"), None)
    if restated is None:
        return None
    passages = restated["passages"]
    bodies = {source["normalized_body_sha256"] for source in passages}
    positions = {(source["index"], source["normalized_body_sha256"]) for source in passages}
    matched = []
    same_slot = []
    absent = []
    for citation in phone_citations:
        index = citation["index"]
        fingerprint = body_digest(citation["text"])
        if fingerprint in bodies:
            matched.append(index)
        else:
            absent.append(index)
        if (index, fingerprint) in positions:
            same_slot.append(index)
    return {"matched_saved_citations": matched, "matched_same_index": same_slot, "absent_saved_citations": absent}


def compare(run, phone_rows, phone_citations=None):
    lookup = {row["id"]: row for row in phone_rows}
    result = Counter(compared=0, shown=0, stage=0, reason=0, terminal_tuple=0)
    differences = []
    phone_citations = phone_citations or {}
    pair_counts = Counter()
    for pc in run["results"]:
        phone = lookup[pc["id"]]
        visible_agrees = pc["exact_no_answer"] == phone["exact_no_answer"]
        stage_agrees = pc["stage"] == phone["stage"]
        reason_agrees = failure(pc) == failure(phone)
        all_agree = visible_agrees and stage_agrees and reason_agrees
        result["compared"] += 1
        result["shown"] += visible_agrees
        result["stage"] += stage_agrees
        result["reason"] += reason_agrees
        result["terminal_tuple"] += all_agree
        pair_counts[phone["stage"], pc["stage"]] += 1
        if not all_agree:
            boundary = min((phone["stage"], pc["stage"]), key=_BOUNDARIES.__getitem__)
            evidence = cite_comparison(pc, phone_citations.get(pc["id"]))
            differences.append({
                "id": pc["id"], "shown_agrees": visible_agrees,
                "phone_stage": phone["stage"], "pc_stage": pc["stage"],
                "phone_reason": failure(phone), "pc_reason": failure(pc),
                "earliest_observed_divergence": boundary,
                "restated_evidence": evidence,
                "cause": (
                    "Captured phone evidence differs. Its effect on the decision needs review."
                    if evidence and evidence["absent_saved_citations"]
                    else "Undetermined from the saved phone trace."
                ),
            })
    return {
        "cohort": len(phone_rows), "agreement": dict(result),
        "stage_pairs": [{"phone": phone, "pc": pc, "count": n} for (phone, pc), n in sorted(pair_counts.items())],
        "disagreements": differences,
    }


def write_checkpoint(path, payload):
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as output:
        staged = Path(output.name)
        try:
            json.dump(payload, output, ensure_ascii=False, indent=2)
            output.write("\n")
        except (OSError, ValueError, TypeError):
            output.close()
            staged.unlink(missing_ok=True)
            raise
    try:
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path, default=PHONE_REPORT, help="Directory with the pinned phone cohort and results")
    parser.add_argument("--db", type=Path, default=PHONE_DB, help="Path to the exact immutable phone export")
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT, help="Kit folder with the four lean ZIMs")
    parser.add_argument("--port", type=int, default=8098, help="Dedicated llama.cpp listener on 127.0.0.1")
    parser.add_argument("--output", type=Path, required=True, help="Resumable JSON checkpoint")
    parser.add_argument("--compare-only", action="store_true", help="Summarize a previous checkpoint without a model")
    parser.add_argument("--ids", nargs="+", help="Optional subset of exact case IDs for a smoke run")
    args = parser.parse_args(argv)

    cases, phone_rows, phone_citations = load_cohort(args.capture)
    previous = json.loads(args.output.read_text(encoding="utf-8")) if args.output.exists() else None
    if args.compare_only:
        if previous is None:
            parser.error("--compare-only requires an existing checkpoint")
        print(json.dumps(compare(previous, phone_rows, phone_citations), ensure_ascii=False, indent=2))
        return 0

    requested = set(args.ids) if args.ids else {row["id"] for row in cases}
    if requested - {row["id"] for row in cases}:
        parser.error("The subset includes unknown case IDs")
    if digest_file(args.db) != PHONE_DB_SHA:
        parser.error("The library database does not match the pinned phone export")
    raw_historic = check_output(["git", "show", PHONE_HISTORIC], cwd=REPO)
    if sha256(raw_historic).hexdigest() != HISTORIC_SHA:
        parser.error("The historic policy does not match the pinned phone baseline")
    model = LlamaServer(args.port)
    try:
        serving = model.verify()
        expected_model = (args.kit / "pc-eval/models" / MODEL_FILENAME).resolve()
        loaded_model = Path(serving.pop("model_path")).resolve()
        if loaded_model != expected_model or digest_file(expected_model) != PC_MODEL_SHA:
            parser.error("The server's GGUF does not match the pinned local E2B artifact")
        serving["model_sha256"] = PC_MODEL_SHA
        zims = ZimLibrary.kit(args.kit)
        if {Path(path).name for path in zims.open} != ARCHIVE_NAMES:
            parser.error("The ZIM inventory does not match the pinned phone cohort")
        metadata = {
            "port_revision": PORT_REVISION, "model": serving, "fixture_sha256": FIXTURE_SHA,
            "phone_results_sha256": PHONE_RESULTS_SHA, "phone_review_sha256": PHONE_REVIEW_SHA,
            "device_db_sha256": PHONE_DB_SHA,
            "historic_sha256": HISTORIC_SHA, "archives": sorted(ARCHIVE_NAMES), "cap": 20000,
        }
        checkpoint = previous or {"metadata": metadata, "results": []}
        if checkpoint["metadata"] != metadata:
            parser.error("The existing checkpoint was created with different inputs")
        done = {row["id"] for row in checkpoint["results"]}
        with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as connection:
            search = Retriever(connection, zims, candidate_cap=20000, historic_filenames=json.loads(raw_historic))
            for case in cases:
                if case["id"] not in requested or case["id"] in done:
                    continue
                row = run_case(model, search, case)
                checkpoint["results"].append(row)
                checkpoint["comparison"] = compare(checkpoint, phone_rows, phone_citations)
                write_checkpoint(args.output, checkpoint)
                print(f"{row['id']} {row['stage']} {row['failed'] or 'SHOWN'} {row['seconds']:.1f}s", flush=True)
    except LlamaRequestError as error:
        print(f"PC answer eval stopped at the local model server: {error}")
        return 2
    print(json.dumps(compare(checkpoint, phone_rows, phone_citations)["agreement"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
