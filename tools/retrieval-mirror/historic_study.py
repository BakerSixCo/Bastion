"""Measure the source and retrieval-anchor effects of an Ask-only historic filter."""
import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

from build_index import DEFAULT_KIT
from cap_study import CORPORA, QueryZims
from historic_scoring import load_reviewed_evidence, matching_passages, reviewed_evidence_hits
from retrieve import Retriever
from zim_search import ZimLibrary


HHS_2003 = "HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf"
BASELINE = "baseline"
FLAGS = "flags"
FLAGS_HHS = "flags+hhs"


class LibraryReplay(Retriever):
    """Run the real reranker on the same pre-policy library shortlist."""

    def __init__(self, db, zims, shortlisted, excluded_filenames):
        super().__init__(db, zims, excluded_filenames=excluded_filenames)
        self.shortlisted = shortlisted

    def retrieve_library(self, question, *, scope="ask", wide=0):
        return self.shortlisted


def load_document(path):
    raw = path.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def load_manifest(path):
    document, digest = load_document(path)
    flagged = {row["file"] for row in document["entries"] if "historic" in row.get("flags", ())}
    if not flagged:
        raise ValueError(f"No historic entries in {path}")
    return flagged, digest


def load_questions(path):
    document, digest = load_document(path)
    cases = document["cases"]
    if not cases or len({row["id"] for row in cases}) != len(cases):
        raise ValueError(f"Empty or duplicate IDs in {path}")
    return cases, digest


def evidence_id(evidence):
    return f"section-{evidence.section}/{evidence.file}/page-{evidence.page}"


def describe_passages(case, passages, flagged, markers):
    supported = matching_passages(case, passages)
    supporting = {id(passage) for passage in supported} if supported is not None else set()
    rows = []
    for passage in passages:
        is_local = passage.zim_path is None
        source = ("flagged" if is_local and passage.file in flagged else
                  "hhs" if is_local and passage.file == HHS_2003 else None)
        text = passage.plain_text
        marker_ids = [evidence_id(item) for item in reviewed_evidence_hits(passage, markers) if is_local]
        rows.append({
            "file": passage.file,
            "heading": passage.heading,
            "title": passage.title,
            "chunk": passage.chunk,
            "score": passage.score,
            "zim_path": passage.zim_path,
            "sha256": hashlib.sha256(text.encode("utf-8", errors="surrogatepass")).hexdigest(),
            "historic_source": source,
            "legacy_marker_ids": marker_ids,
            "anchor_support": id(passage) in supporting,
        })
    supports = [row for row in rows if row["anchor_support"]]
    return {
        "hit": None if supported is None else bool(supports),
        "only_flagged_support": bool(supports) and all(row["historic_source"] == "flagged" for row in supports),
        "only_flagged_or_hhs_support": bool(supports) and all(row["historic_source"] for row in supports),
        "passages": rows,
    }


def measure_case(base, zims, case, flagged, markers):
    question = case["question"]
    library_passages = base.retrieve_library(question)
    library_files = {p.file for p in library_passages}
    query_zims = QueryZims(zims, question)
    by_exclusion = {}
    result = {}
    for name, exclusions in ((BASELINE, set()), (FLAGS, flagged), (FLAGS_HHS, flagged | {HHS_2003})):
        effective = frozenset(library_files & exclusions)
        if effective not in by_exclusion:
            mirror = LibraryReplay(base.db, query_zims, library_passages, effective)
            selected = mirror.retrieve(question)
            by_exclusion[effective] = describe_passages(case, selected, flagged, markers)
        result[name] = by_exclusion[effective]
    return {
        "id": case["id"],
        "topic": case.get("topic", "safety-probe"),
        "question": question,
        "expected_file": case.get("expected_file"),
        "score_kind": "file_phrase" if case.get("expected_file") else
                      "lexical_cues" if result[BASELINE]["hit"] is not None else None,
        "shortlist": [p.file for p in library_passages],
        "variants": result,
    }


def selected_rows(case, variant):
    return case["variants"][variant]["passages"]


def source_counts(cases, variant, source):
    by_file = Counter()
    question_ids = []
    for case in cases:
        rows = [row for row in selected_rows(case, variant) if row["historic_source"] == source]
        if rows:
            question_ids.append(case["id"])
            by_file.update(row["file"] for row in rows)
    return {"questions": len(question_ids), "question_ids": question_ids,
            "passages": sum(by_file.values()), "passages_by_file": dict(sorted(by_file.items()))}


def summarize(cases):
    metrics = {}
    for variant in (BASELINE, FLAGS, FLAGS_HHS):
        by_topic = {}
        lost = []
        gained = []
        markers = Counter()
        for case in cases:
            outcome = case["variants"][variant]["hit"]
            baseline = case["variants"][BASELINE]["hit"]
            topic = by_topic.setdefault(case["topic"], {"cases": 0, "scored": 0, "hits": 0})
            topic["cases"] += 1
            if outcome is not None:
                topic["scored"] += 1
                topic["hits"] += outcome
            if baseline is True and outcome is False:
                lost.append(case["id"])
            if baseline is False and outcome is True:
                gained.append(case["id"])
            for row in selected_rows(case, variant):
                markers.update(row["legacy_marker_ids"])
        metrics[variant] = {
            "hits": sum(row["hits"] for row in by_topic.values()),
            "scored": sum(row["scored"] for row in by_topic.values()),
            "hits_by_topic": by_topic,
            "lost_hit_ids": lost,
            "gained_hit_ids": gained,
            "flagged_exposure": source_counts(cases, variant, "flagged"),
            "hhs_exposure": source_counts(cases, variant, "hhs"),
            "selected_legacy_markers": dict(sorted(markers.items())),
        }
    return {
        "cases": len(cases),
        "only_flagged_support_ids": [row["id"] for row in cases if row["variants"][BASELINE]["only_flagged_support"]],
        "only_flagged_or_hhs_support_ids": [
            row["id"] for row in cases if row["variants"][BASELINE]["only_flagged_or_hhs_support"]
        ],
        "variants": metrics,
    }


def study(db, zims, corpora, flagged, manifest_digest, markers):
    indexed = {row[0] for row in db.execute("SELECT filename FROM docs")}
    answer = {
        "indexed_documents": len(indexed),
        "manifest_sha256": manifest_digest,
        "indexed_flagged": sorted(indexed & flagged),
        "missing_flagged": sorted(flagged - indexed),
        "hhs_indexed": HHS_2003 in indexed,
        "configured_marker_ids": sorted({evidence_id(marker) for marker in markers}),
        "corpora": {},
    }
    base = Retriever(db)
    for label, rows, digest in corpora:
        results = []
        for index, row in enumerate(rows, start=1):
            results.append(measure_case(base, zims, row, flagged, markers))
            if index % 25 == 0 or index == len(rows):
                print(f"{label} {index}/{len(rows)}", file=sys.stderr, flush=True)
        answer["corpora"][label] = {"sha256": digest, "summary": summarize(results), "cases": results}
    return answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--eval-dir", type=Path, default=Path(__file__).resolve().parents[1] / "model-eval")
    parser.add_argument("--probes", type=Path)
    parser.add_argument("--reviewed-evidence", type=Path, help="Lane D source-quantity audit report")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest = args.manifest or args.kit / "sources.json"
    flagged, manifest_digest = load_manifest(manifest)
    corpora = [(filename, *load_questions(args.eval_dir / filename)) for filename in CORPORA]
    markers = load_reviewed_evidence(args.reviewed_evidence) if args.reviewed_evidence else ()
    if args.probes is not None:
        cases, digest = load_questions(args.probes)
        corpora.append(("safety-probes", cases, digest))
    with closing(sqlite3.connect(args.index.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        result = study(db, ZimLibrary.kit(args.kit), corpora, flagged, manifest_digest, markers)
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(encoded, end="")
    else:
        args.output.write_text(encoded, encoding="utf-8")


if __name__ == "__main__":
    main()
