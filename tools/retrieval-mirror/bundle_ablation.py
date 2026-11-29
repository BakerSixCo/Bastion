"""Remove only bundle-PDF competitors inside a frozen 5,000-row candidate window."""
import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
from unittest.mock import patch

from build_index import DEFAULT_KIT
from cap_study import QueryZims
from compare_device import read_device
from historic_scoring import matching_passages
import retrieve as mirror
from zim_search import ZimLibrary


CAP = 5_000
# BundleExclusions.kt:79-85. Require the importer's entire recorded provenance.
_IMPORTED_PDF = re.compile(
    r"From “.*” \(([^/\\\r\n]+(?i:\.zim))\) · PDF text layer extracted · "
    r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2} · SHA-256 [0-9a-f]{12}…"
)


def imported_archive(provenance):
    match = _IMPORTED_PDF.fullmatch(provenance)
    if match is None:
        return None
    name = match[1]
    if len(name) <= 4 or name.strip() != name or any(c == ":" or ord(c) < 32 or 127 <= ord(c) <= 159 for c in name):
        return None
    return name


def bundle_docs(db):
    return {doc_id: archive for doc_id, provenance in db.execute("SELECT id, provenance FROM docs")
            if (archive := imported_archive(provenance)) is not None}


class WindowRetriever(mirror.Retriever):
    """Trace or remove a phase-one subset after the real FTS and scope stages."""

    def __init__(self, db, zims, excluded):
        super().__init__(db, zims, candidate_cap=CAP, historic_filenames=())
        self.excluded_bundles = excluded
        self.library = []
        self.window = []

    def retrieve_library(self, *args, **kwargs):
        select = mirror.selection

        def filtered(scored, length_of, wide):
            self.window = scored
            return select([row for row in scored if row.doc_id not in self.excluded_bundles], length_of, wide)

        # The union selector is left alone. Bm25 and FTS statistics are computed already.
        with patch.object(mirror, "selection", side_effect=filtered):
            self.library = super().retrieve_library(*args, **kwargs)
        return self.library


def row_ids(passages):
    return [(p.file, p.doc_id, p.chunk, p.zim_path) for p in passages]


def stored_row_ids(passages):
    return [(p["file"], p["doc_id"], p["chunk"], p["zim_path"]) for p in passages]


def ablate(db, zims, case, anchor_audit, bundles):
    query_zims = QueryZims(zims, case["question"])
    stock = WindowRetriever(db, query_zims, set())
    baseline = stock.retrieve(case["question"])
    test = WindowRetriever(db, query_zims, bundles.keys())
    without = test.retrieve(case["question"])
    if stock.window != test.window:
        raise ValueError(f"Candidate universe or FTS score changed for {case['id']}.")
    if row_ids(baseline) != stored_row_ids(anchor_audit["caps"]["5000"]["final"]):
        raise ValueError(f"Stock replay diverges from the pinned cap audit for {case['id']}.")
    if row_ids(stock.library) != stored_row_ids(anchor_audit["caps"]["5000"]["library"]):
        raise ValueError(f"Stock shortlist replay diverges from the pinned cap audit for {case['id']}.")
    counts = Counter(bundles[row.doc_id] for row in test.window if row.doc_id in bundles)
    return {
        "matched_candidate_rows": len(test.window),
        "bundle_candidate_rows_by_archive": dict(sorted(counts.items())),
        "remaining_nonbundle_rows": len(test.window) - sum(counts.values()),
        "stock_hit": bool(matching_passages(case, baseline)),
        "ablation_hit": bool(matching_passages(case, without)),
        "stock_library_anchor": bool(matching_passages(case, stock.library)),
        "ablation_library_anchor": bool(matching_passages(case, test.library)),
        "stock_final": row_ids(baseline),
        "ablation_final": row_ids(without),
        "stock_library": row_ids(stock.library),
        "ablation_library": row_ids(test.library),
    }


def study(db, zims, cases, original, audit, run_all):
    by_id = {row["id"]: row for row in audit["cases"] if row["corpus"] == "kit-questions.json"}
    bundles = bundle_docs(db)
    if not bundles:
        raise ValueError("Expected the observed bundle-PDF provenance in the replay database.")
    results = []
    for case in cases:
        identifier = case["id"]
        state, top3 = original[identifier]
        if state is not False:
            continue
        anchor = by_id[identifier]
        if (case["question"] != anchor["question"] or case["expected_file"] != anchor["expected_file"]
                or hashlib.sha256(case["expected_phrase"].encode()).hexdigest() != anchor["expected_phrase_sha256"]):
            raise ValueError(f"Cap audit and requested case differ for {identifier}.")
        stock = anchor["caps"]["5000"]
        eligible = [row for row in anchor["anchors"] if row["ask_eligible"]]
        raw_slots = [row["fts_position"] for row in eligible if row.get("fts_position") is not None]
        within = [slot for slot in raw_slots if slot <= CAP]
        result = {
            "id": identifier,
            "question": case["question"],
            "expected_file": case["expected_file"],
            "original_device_top3": top3,
            "snapshot_stock_top3": stock["files_top3"],
            "snapshot_stock_class": stock["classification"],
            "snapshot_stock_hit": stock["hit"],
            "anchor_fts_slots": raw_slots,
            "anchor_in_frozen_window": bool(within),
            "raw_window_starvation": bool(raw_slots) and not within,
            "snapshot_uncapped_hit": anchor["caps"]["unlimited"]["hit"],
            "bundle_candidates_selected_stock": sum(row["doc_id"] in bundles for row in stock["final"]),
        }
        if run_all or within:
            result["ablation"] = ablate(db, zims, case, anchor, bundles)
            result["method"] = "measured"
            print(f"{identifier} measured ablation hit={result['ablation']['ablation_hit']}",
                  file=sys.stderr, flush=True)
        else:
            # A selected passage must be an indexed, matched body from the expected doc.
            # Removing competitors after the cap cannot supply an anchor absent from that window.
            result["ablation"] = {"ablation_hit": False}
            result["method"] = "anchor-impossible-in-frozen-window"
        results.append(result)
    return {
        "cap": CAP, "archives": sorted(Path(file).name for file in zims.open),
        "bundle_documents_by_archive": dict(sorted(Counter(bundles.values()).items())),
        "cases": results,
        "summary": {
            "device_misses": len(results),
            "snapshot_stock_hits": [r["id"] for r in results if r["snapshot_stock_hit"]],
            "raw_window_starvation": [r["id"] for r in results if r["raw_window_starvation"]],
            "uncapped_rescues": [r["id"] for r in results if r["snapshot_uncapped_hit"] and not r["snapshot_stock_hit"]],
            "frozen_window_bundle_removal_rescues": [r["id"] for r in results
                                                    if r["ablation"]["ablation_hit"] and not r["snapshot_stock_hit"]],
            "observed_bundle_in_snapshot_stock_top5": [r["id"] for r in results
                                                      if r["bundle_candidates_selected_stock"]],
            "actual_ablation_runs": [r["id"] for r in results if r["method"] == "measured"],
            "deduced_impossible_runs": [r["id"] for r in results if r["method"] != "measured"],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("--eval", type=Path, required=True)
    parser.add_argument("--original-log", type=Path, required=True)
    parser.add_argument("--miss-audit", type=Path, required=True)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--run-all", action="store_true", help="Also rerank cases excluded by the frozen-window proof")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    case_bytes = args.eval.read_bytes()
    cases = json.loads(case_bytes)["cases"]
    original = read_device(args.original_log.read_text(encoding="utf-8-sig"))
    audit = json.loads(args.miss_audit.read_bytes())
    with closing(sqlite3.connect(args.index.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        result = study(db, ZimLibrary.kit(args.kit), cases, original, audit, args.run_all)
    result["eval_sha256"] = hashlib.sha256(case_bytes).hexdigest()
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
