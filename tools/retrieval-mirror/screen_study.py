"""Screen one-factor retrieval variants on the approved PC tuning inputs."""
import argparse
from contextlib import ExitStack, closing
from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3
import sys
from time import perf_counter

from build_index import DEFAULT_KIT
from cap_study import QueryZims, TimedRetriever, distribution, load_cases
from historic_scoring import matching_passages
from zim_search import ZimLibrary


CORPORA = ("kit-questions.json", "kit-coverage-v1.json")
DEFAULT_TARGET = 700


@dataclass(frozen=True)
class Variant:
    name: str
    index: Path
    cap: int | None
    chunk_target: int
    markdown_headings: bool = False


def parse_variant(spec):
    try:
        name, info = spec.split("=", 1)
        parts = info.split(",")
        markdown_headings = parts[-1] == "headings"
        if markdown_headings:
            parts.pop()
        if len(parts) not in (2, 3) or not name or not parts[0]:
            raise ValueError(spec)
        index, cap_value, *target = parts
        cap = None if cap_value.lower() in {"none", "unlimited", "0"} else int(cap_value)
        chunk_target = int(target[0]) if target else DEFAULT_TARGET
        if (cap is not None and cap <= 0) or chunk_target <= 0:
            raise ValueError(spec)
    except ValueError:
        raise argparse.ArgumentTypeError("Expected NAME=INDEX,CAP[,CHUNK_TARGET][,headings].") from None
    return Variant(name, Path(index).resolve(), cap, chunk_target, markdown_headings)


def variant_details(variant, db):
    return {
        "index": str(variant.index),
        "candidate_cap": variant.cap,
        "chunk_target": variant.chunk_target,
        "markdown_headings": variant.markdown_headings,
        "index_bytes": variant.index.stat().st_size,
        "documents": db.execute("SELECT COUNT(*) FROM docs").fetchone()[0],
        "chunks": db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0],
    }


def evaluate_case(db, zims, case, variant):
    mirror = TimedRetriever(db, zims, candidate_cap=variant.cap, chunk_target=variant.chunk_target,
                            markdown_headings=variant.markdown_headings)
    mirror.library_ms = 0
    started = perf_counter()
    passages = mirror.retrieve(case["question"])
    elapsed = (perf_counter() - started) * 1_000
    supports = matching_passages(case, passages)
    supporting_ids = {id(passage) for passage in supports} if supports is not None else set()
    selected = [{
        "rank": rank,
        "file": passage.file,
        "heading": passage.heading,
        "title": passage.title,
        "chunk": passage.chunk,
        "score": passage.score,
        "zim_path": passage.zim_path,
        "anchor_support": id(passage) in supporting_ids,
    } for rank, passage in enumerate(passages, start=1)]
    return {"hit": bool(supports) if supports is not None else None, "passages": selected,
            "library_ms": mirror.library_ms, "warm_retrieval_ms": elapsed}


def report_case(case):
    return {key: case[key] for key in ("id", "topic", "question", "expected_file")}


def summarize(results, names, baseline):
    summaries = {}
    for name in names:
        topics = {}
        losses = []
        gains = []
        trap_count = 0
        trap_responses = 0
        trap_passages = 0
        for case in results:
            outcome = case["variants"][name]
            old_hit = case["variants"][baseline]["hit"]
            topic = topics.setdefault(case["topic"], {"hits": 0, "scored": 0})
            hit = outcome["hit"]
            if hit is None:
                trap_count += 1
                trap_passages += len(outcome["passages"])
                trap_responses += bool(outcome["passages"])
                continue
            topic["scored"] += 1
            topic["hits"] += hit
            if old_hit is True and not hit:
                losses.append(report_case(case))
            if old_hit is False and hit:
                gains.append(report_case(case))
        measurements = [case["variants"][name] for case in results]
        summaries[name] = {
            "topics": topics,
            "hits": sum(topic["hits"] for topic in topics.values()),
            "scored": sum(topic["scored"] for topic in topics.values()),
            "regressions": losses,
            "gains": gains,
            "traps": trap_count,
            "trap_responses": trap_responses,
            "trap_passages": trap_passages,
            "library_ms": distribution([r["library_ms"] for r in measurements]),
            "warm_retrieval_ms": distribution([r["warm_retrieval_ms"] for r in measurements]),
        }
    return summaries


def read_prior(path):
    if path is None:
        return {"baseline": None, "variants": {}, "corpora": {}}
    return json.loads(path.read_bytes())


def study(variants, baseline, eval_dir, zims, previous):
    details = dict(previous["variants"])
    if any(variant.name in details for variant in variants):
        raise ValueError("A new variant name already appears in the prior results.")
    baseline = baseline or previous["baseline"] or variants[0].name
    names = list(details) + [variant.name for variant in variants]
    if baseline not in names or len(set(names)) != len(names):
        raise ValueError("Expected distinct variant names and a known baseline.")

    output = {"baseline": baseline, "variants": details, "corpora": {}}
    with ExitStack() as stack:
        databases = {}
        for variant in variants:
            if variant.index not in databases:
                databases[variant.index] = stack.enter_context(closing(sqlite3.connect(
                    variant.index.as_uri() + "?mode=ro", uri=True)))
            details[variant.name] = variant_details(variant, databases[variant.index])

        for filename in CORPORA:
            cases, digest = load_cases(eval_dir / filename)
            old_corpus = previous["corpora"].get(filename)
            if old_corpus is not None and old_corpus["sha256"] != digest:
                raise ValueError(f"Prior results use a different {filename}.")
            measurements = {row["id"]: row for row in old_corpus["cases"]} if old_corpus is not None else {}
            if old_corpus is not None and set(measurements) != {case["id"] for case in cases}:
                raise ValueError(f"Prior results have different case IDs for {filename}.")
            results = []
            for index, case in enumerate(cases):
                started = perf_counter()
                query_zims = QueryZims(zims, case["question"])
                prep_ms = (perf_counter() - started) * 1_000
                old = measurements.get(case["id"], {})
                merged = dict(old.get("variants", {}))
                prep_history = [*old.get("zim_preparation_ms", []), prep_ms]
                # Balance cache order effects when reranking the same question.
                offset = index % len(variants)
                for variant in variants[offset:] + variants[:offset]:
                    merged[variant.name] = evaluate_case(databases[variant.index], query_zims, case, variant)
                results.append({**report_case(case), "variants": merged, "zim_preparation_ms": prep_history})
                if (index + 1) % 25 == 0 or index + 1 == len(cases):
                    print(f"{filename} {index + 1}/{len(cases)}", file=sys.stderr, flush=True)
            output["corpora"][filename] = {
                "sha256": digest, "cases": results, "summary": summarize(results, names, baseline),
            }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", type=parse_variant, action="append", required=True,
                        metavar="NAME=INDEX,CAP[,CHUNK_TARGET][,headings]")
    parser.add_argument("--baseline")
    parser.add_argument("--prior", type=Path)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--eval-dir", type=Path, default=Path(__file__).resolve().parents[1] / "model-eval")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = study(args.variant, args.baseline, args.eval_dir, ZimLibrary.kit(args.kit), read_prior(args.prior))
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(encoded, end="")
    else:
        args.output.write_text(encoded, encoding="utf-8")


if __name__ == "__main__":
    main()
