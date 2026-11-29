"""Diagnose term-reserved FTS4 candidate windows without changing BM25."""
from argparse import ArgumentParser
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from time import perf_counter

from build_index import DEFAULT_KIT
from cap_study import QueryZims
from ranking import key_terms
from retrieve import CANDIDATES, EVAL_WHITESPACE, Retriever
from zim_search import ZimLibrary


ID_QUERY = """SELECT c.id FROM chunk_fts
    JOIN chunks c ON c.id = chunk_fts.docid WHERE chunk_fts MATCH ?"""
WINDOW_SQL = CANDIDATES + " LIMIT ?"
EXPERIMENT_TABLE = "temp.cap_experiment_ids"
DEFAULT_CASES = {"ln04", "fo04", "kc242"}


def prefix(term):
    return f'"{term}*"'


def normalize(text):
    return EVAL_WHITESPACE.sub(" ", text).strip().casefold()


class AlternativeCandidates:
    """Use a different membership window, then score the original full query."""

    def __init__(self, db, mode, terms):
        if mode not in {"rare", "balanced"}:
            raise ValueError(f"Unknown candidate mode {mode!r}")
        self.db = db
        self.mode = mode
        self.terms = terms
        self.last_plan = None

    def execute(self, sql, args=()):
        if sql != WINDOW_SQL:
            return self.db.execute(sql, args)
        return self.candidate_rows(*args)

    def candidate_rows(self, original_match, cap):
        start = perf_counter()
        counts = [
            (term, self.db.execute("SELECT COUNT(*) FROM chunk_fts WHERE chunk_fts MATCH ?", (prefix(term),))
                          .fetchone()[0])
            for term in self.terms
        ]
        active = [term for term, count in counts if count]
        if self.mode == "rare":
            active = [term for term, count in sorted(counts, key=lambda pair: pair[1]) if count][:2]
        reserve_budget = cap // 10 if self.mode == "rare" else cap
        quota, extra = divmod(reserve_budget, max(len(active), 1))
        reserved = set()
        fetched_postings = 0
        for i, term in enumerate(active):
            ids = [
                row_id for row_id, in self.db.execute(ID_QUERY + " LIMIT ?", (prefix(term), quota + (i < extra)))
            ]
            reserved.update(ids)
            fetched_postings += len(ids)

        # Walk the unmodified MATCH's row order. Keep the first non-reserved
        # rows that fit and all reserved rows, preserving original tie order.
        expected_reserves = set(reserved)
        fill = cap - len(reserved)
        order = {}
        original_rows = 0
        for original_rows, (row_id,) in enumerate(self.db.execute(ID_QUERY, (original_match,)), 1):
            if row_id in expected_reserves:
                order[row_id] = original_rows
                expected_reserves.remove(row_id)
            elif fill > 0:
                order[row_id] = original_rows
                fill -= 1
            if not expected_reserves and fill == 0:
                break
        if expected_reserves:
            raise ValueError("Reserved prefix did not match the original FTS query")

        # The main database opens read-only. This temporary table avoids a
        # giant IN bind list and is confined to the benchmark connection.
        self.db.execute(f"CREATE TABLE IF NOT EXISTS {EXPERIMENT_TABLE}(id INTEGER PRIMARY KEY)")
        self.db.execute(f"DELETE FROM {EXPERIMENT_TABLE}")
        self.db.executemany(f"INSERT INTO {EXPERIMENT_TABLE}(id) VALUES (?)", ((i,) for i in order))
        rows = list(self.db.execute(
            CANDIDATES + f" AND EXISTS (SELECT 1 FROM {EXPERIMENT_TABLE} q WHERE q.id = chunk_fts.docid) LIMIT ?",
            (original_match, len(order)),
        ))
        if len(rows) != len(order):
            raise ValueError("Candidate projection differs from the reserved window")
        rows.sort(key=lambda row: order[row[0]])
        self.last_plan = {
            "mode": self.mode, "kept": len(rows), "reserved": len(reserved),
            "late_kept": sum(pos > cap for pos in order.values()), "terms": active,
            "term_frequencies": dict(counts), "posting_rows": fetched_postings,
            "original_rows": original_rows, "fts_ms": round((perf_counter() - start) * 1000, 2),
        }
        return rows


def summarized_passages(case, passages):
    anchor = normalize(case["expected_phrase"])
    return [
        {"file": p.file, "chunk": p.chunk, "heading": p.heading, "article": p.title if p.zim_path else None,
         "score": round(p.score, 5),
         "anchor": p.file == case["expected_file"] and not p.zim_path and anchor in normalize(p.plain_text)}
        for p in passages
    ]


class DiagnosticRetriever(Retriever):
    def retrieve_library(self, *args, **kwargs):
        self.library = super().retrieve_library(*args, **kwargs)
        return self.library


def measure(db, zims, case, mode, cap):
    query = case["question"]
    proxy = AlternativeCandidates(db, mode, key_terms(query)) if mode != "plain" else None
    retriever = DiagnosticRetriever(proxy or db, zims, candidate_cap=cap)
    retriever.library = []
    start = perf_counter()
    selected = retriever.retrieve(query)
    elapsed = (perf_counter() - start) * 1000
    final = summarized_passages(case, selected)
    library = summarized_passages(case, retriever.library)
    return {"id": case["id"], "mode": mode, "hit": any(p["anchor"] for p in final),
            "library_hit": any(p["anchor"] for p in library), "retrieve_ms": round(elapsed, 2),
            "plan": proxy.last_plan if proxy else None, "library": library, "final": final}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--eval-dir", required=True, type=Path)
    parser.add_argument("--kit", default=DEFAULT_KIT, type=Path)
    parser.add_argument("--case", action="append", dest="case_ids")
    parser.add_argument("--mode", action="append", choices=("plain", "rare", "balanced"))
    parser.add_argument("--cap", default=20000, type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    case_ids = set(args.case_ids or DEFAULT_CASES)
    modes = args.mode or ("plain", "rare", "balanced")
    all_rows = []
    cases = [
        case for name in ("kit-questions.json", "kit-coverage-v1.json")
        for case in json.loads((args.eval_dir / name).read_text(encoding="utf-8-sig"))["cases"]
        if case["id"] in case_ids and case.get("expected_file")
    ]
    if {c["id"] for c in cases} != case_ids:
        parser.error("Every requested case must exist in the two scored tuning inputs")
    zims = ZimLibrary.kit(args.kit)
    with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        for case in cases:
            query_zims = QueryZims(zims, case["question"])
            for mode in modes:
                row = measure(db, query_zims, case, mode, args.cap)
                print(case["id"], mode, "HIT" if row["hit"] else "MISS",
                      "library anchor", row["library_hit"], "ms", row["retrieve_ms"],
                      "late", row["plan"]["late_kept"] if row["plan"] else 0)
                all_rows.append(row)
    args.output.write_text(json.dumps(all_rows, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
