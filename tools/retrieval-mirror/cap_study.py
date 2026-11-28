"""Measure the mirror's candidate window without changing production retrieval."""
import argparse
from contextlib import closing
import hashlib
import json
from math import ceil
from pathlib import Path
import sqlite3
from statistics import mean, median
import sys
from time import perf_counter

from build_index import DEFAULT_KIT
from ranking import keyword_query, subject_of
from retrieve import CANDIDATES, Retriever
from zim_search import ZimLibrary


CORPORA = ("kit-questions.json", "kit-coverage-v1.json", "questions-v2.json")
CAPS = (5_000, 10_000, 20_000, None)


def cap_name(cap):
    return "unlimited" if cap is None else str(cap)


class QueryZims:
    """Cache cap-independent native ZIM work for one question."""

    def __init__(self, zims, question):
        self.open = zims.open
        # No follow-up context or wide mode in any of the three eval inputs.
        terms, phrases = subject_of(question)
        self.titles = zims.title_lookup(phrases) if terms else []
        self.hits = zims.search(terms) if terms else []
        self.articles = {}
        seen_titles = set()
        for hit in self.titles + self.hits:
            title = hit.title.lower()
            if title in seen_titles:
                continue
            seen_titles.add(title)
            self.articles[hit.file, hit.path] = zims.article(hit.file, hit.path)

    def title_lookup(self, phrases):
        return self.titles

    def search(self, terms, limit=5):
        return self.hits

    def article(self, file, path):
        return self.articles[file, path]


class TimedRetriever(Retriever):
    def retrieve_library(self, *args, **kwargs):
        start = perf_counter()
        try:
            return super().retrieve_library(*args, **kwargs)
        finally:
            self.library_ms = (perf_counter() - start) * 1_000


def load_cases(path):
    raw = path.read_bytes()
    cases = json.loads(raw)["cases"]
    if not cases or len({case["id"] for case in cases}) != len(cases):
        raise ValueError(f"Missing cases or duplicate case IDs in {path}")
    return cases, hashlib.sha256(raw).hexdigest()


def matching_docs(db, question):
    """Reuse the same SELECT and join as the mirror, with the cap removed."""
    match = keyword_query(question)
    if match is None:
        return []
    return [row[1] for row in db.execute(CANDIDATES, (match,))]


def measure_case(db, zims, case, newest, case_number):
    question = case["question"]
    matches = matching_docs(db, question)
    start = perf_counter()
    query_zims = QueryZims(zims, question)
    zim_ms = (perf_counter() - start) * 1_000
    stats = {}
    # Balance same-question caching effects across the four timing measurements.
    offset = case_number % len(CAPS)
    for cap in CAPS[offset:] + CAPS[:offset]:
        start = perf_counter()
        retriever = TimedRetriever(db, query_zims, candidate_cap=cap)
        retriever.library_ms = 0
        passages = retriever.retrieve(question)
        total_ms = (perf_counter() - start) * 1_000
        kept = matches[:cap]
        stats[cap_name(cap)] = {
            "rows": len(kept),
            "newest_rows": sum(doc in newest for doc in kept),
            "top3": list(dict.fromkeys(passage.file for passage in passages))[:3],
            "library_ms": retriever.library_ms,
            "retrieval_ms": total_ms,
        }
    return {"id": case["id"], "zim_ms": zim_ms, "caps": stats}


def distribution(values):
    return {
        "sum": round(sum(values), 3),
        "mean": round(mean(values), 3),
        "median": round(median(values), 3),
        "p95": round(sorted(values)[ceil(0.95 * len(values)) - 1], 3),
    }


def summarize(results):
    unlimited = [row["caps"]["unlimited"] for row in results]
    over_5k = [index for index, row in enumerate(unlimited) if row["rows"] > 5_000]
    output = {"queries": len(results), "over_5000": len(over_5k),
              "maximum_matching_rows": max(row["rows"] for row in unlimited),
              "zim_preparation_ms": distribution([row["zim_ms"] for row in results]), "caps": {}}
    for cap in CAPS:
        name = cap_name(cap)
        current = [row["caps"][name] for row in results]
        baseline = [row["caps"]["5000"] for row in results]
        changed_set = sum(set(row["top3"]) != set(old["top3"]) for row, old in zip(current, baseline))
        changed_ordered = sum(row["top3"] != old["top3"] for row, old in zip(current, baseline))
        all_rows = sum(unlimited[i]["rows"] for i in over_5k)
        all_newest = sum(unlimited[i]["newest_rows"] for i in over_5k)
        cut_rows = sum(unlimited[i]["rows"] - current[i]["rows"] for i in over_5k)
        cut_newest = sum(unlimited[i]["newest_rows"] - current[i]["newest_rows"] for i in over_5k)
        output["caps"][name] = {
            "changed_top3_set": changed_set,
            "changed_top3_ordered": changed_ordered,
            "rows": distribution([row["rows"] for row in current]),
            "library_ms": distribution([row["library_ms"] for row in current]),
            "retrieval_ms": distribution([row["retrieval_ms"] for row in current]),
            "newest_quartile_matched": all_newest,
            "newest_quartile_cut": cut_newest,
            "earlier_quartiles_matched": all_rows - all_newest,
            "earlier_quartiles_cut": cut_rows - cut_newest,
        }
    return output


def study(db, zims, eval_dir):
    doc_ids = [row[0] for row in db.execute("SELECT id FROM docs ORDER BY id")]
    if not doc_ids:
        raise ValueError("The index contains no documents.")
    newest = set(doc_ids[-ceil(len(doc_ids) / 4):])
    output = {"documents": len(doc_ids), "newest_quartile_documents": len(newest),
              "newest_quartile_starting_doc_id": min(newest), "corpora": {}}
    for filename in CORPORA:
        cases, sha = load_cases(eval_dir / filename)
        results = []
        for index, case in enumerate(cases):
            results.append(measure_case(db, zims, case, newest, index))
            if (index + 1) % 25 == 0 or index + 1 == len(cases):
                print(f"{filename} {index + 1}/{len(cases)}", file=sys.stderr, flush=True)
        output["corpora"][filename] = {"sha256": sha, "summary": summarize(results), "cases": results}
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--eval-dir", type=Path, default=Path(__file__).resolve().parents[1] / "model-eval")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.index.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        result = study(db, ZimLibrary.kit(args.kit), args.eval_dir)
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded, encoding="utf-8")
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
