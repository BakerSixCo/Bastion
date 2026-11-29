"""Locate the exact stage at which a kit file-and-phrase anchor drops out."""
import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch

from build_index import DEFAULT_KIT, trim
from cap_study import QueryZims
from historic_scoring import matching_passages
from ranking import Bm25, keyword_query, subject_of
import retrieve as app
from zim_search import ZimLibrary


CORPORA = ("kit-questions.json", "kit-coverage-v1.json")
CAPS = (5_000, 20_000, None)
CAP_NAMES = {5_000: "5000", 20_000: "20000", None: "unlimited"}


def norm(text):
    return trim(app.EVAL_WHITESPACE.sub(" ", text)).lower()


def row_id(passage):
    return passage.doc_id, passage.chunk


def passage_row(passage):
    return {
        "file": passage.file, "doc_id": passage.doc_id, "chunk": passage.chunk,
        "heading": passage.heading, "title": passage.title, "tier": passage.tier.name,
        "score": passage.score, "zim_path": passage.zim_path,
    }


class AuditRetriever(app.Retriever):
    def retrieve_library(self, *args, **kwargs):
        selected = super().retrieve_library(*args, **kwargs)
        self.library = selected
        return selected


def find_anchors(db, case, allowed):
    expected = norm(case["expected_phrase"])
    docs = db.execute("SELECT id, provenance FROM docs WHERE filename = ? ORDER BY id",
                      (case["expected_file"],)).fetchall()
    anchors = {}
    boundary = []
    chunk_counts = {}
    for doc_id, _ in docs:
        chunks = db.execute(
            """SELECT c.id, c.ord, c.len, c.heading, f.content FROM chunks c
               JOIN chunk_fts f ON f.docid = c.id WHERE c.doc_id = ? ORDER BY c.ord""",
            (doc_id,),
        ).fetchall()
        chunk_counts[doc_id] = len(chunks)
        previous = None
        for chunk_id, ordinal, length, heading, content in chunks:
            body = norm(content)
            if expected in body:
                anchors[chunk_id] = {
                    "doc_id": doc_id, "chunk_id": chunk_id, "chunk": ordinal,
                    "length": length, "heading": heading, "ask_eligible": doc_id in allowed,
                }
            elif previous and ordinal == previous[0] + 1 and expected not in previous[1]:
                span = max(0, len(expected) - 1)
                joined = previous[1][-span:] + " " + body[:span]
                if span and expected in joined:
                    boundary.append({"doc_id": doc_id, "preceding_chunk": previous[0],
                                     "following_chunk": ordinal})
            previous = (ordinal, body)
    return docs, anchors, boundary, chunk_counts


def matching_rows(db, question):
    match = keyword_query(question)
    if match is None:
        return None, []
    return match, [(length, Bm25.scored(chunk_id, doc_id, Bm25.decode(blob)))
                   for chunk_id, doc_id, length, blob in db.execute(app.CANDIDATES, (match,))]


def rank_maps(rows, anchors, allowed):
    lexical = {}
    for index, (_, row) in enumerate(rows, start=1):
        if row.id in anchors:
            lexical[row.id] = {"fts_position": index, "bm25_score": row.score, "term_hits": list(row.term_tf)}
    ranks = {}
    for cap in CAPS:
        eligible = [row for _, row in rows[:cap] if row.doc_id in allowed]
        ranks[CAP_NAMES[cap]] = {
            row.id: index for index, row in enumerate(sorted(eligible, key=lambda r: -r.score), start=1)
            if row.id in anchors
        }
    return lexical, ranks


def constraint_diagnostic(ranked, length_of, anchor_indexes):
    """Probe which final selection constraint can admit a relevant candidate."""
    if not anchor_indexes:
        return {}
    probes = {
        "per_doc_only_raised": {"per_doc": 5},
        "char_budget_only_raised": {"char_budget": 100_000},
        "relative_cutoff_removed": {"rel_cutoff": 0.0},
        "slot_count_only_raised": {"k": 10},
    }
    return {name: sorted(row.id + 1 for row in Bm25.select(ranked, length_of, **kwargs)
                         if row.id in anchor_indexes)
            for name, kwargs in probes.items()}


def audit_cap(db, zims, case, cap, historic, anchors):
    finder = AuditRetriever(db, zims, candidate_cap=cap, historic_filenames=historic)
    finder.library = []
    library_selection = []
    policy_ids = None
    union_selection = None
    union_score = {}
    union_rank = {}
    union_constraints = {}

    def selected(scored, lengths, wide):
        nonlocal union_selection, union_score, union_rank, union_constraints
        result = app_selection(scored, lengths, wide)
        if policy_ids is None:
            library_selection.extend(row.id for row in result)
        else:
            union_selection = [row.id for row in result]
            union_score = {row.id: row.score for row in scored}
            union_rank = {row.id: i for i, row in enumerate(sorted(scored, key=lambda row: -row.score), start=1)}
            eligible = [p for p in finder.library if p.tier.used_for_answers]
            indexes = {i for i, p in enumerate(eligible) if row_id(p) in anchors}
            if not indexes.intersection(union_selection):
                union_constraints = constraint_diagnostic(scored, lengths, indexes.intersection(union_score))
        return result

    def policy(items, rank_terms, scores=None):
        nonlocal policy_ids
        kept = real_policy(items, rank_terms, scores)
        policy_ids = set(kept)
        return kept

    app_selection = app.selection
    real_policy = app.prefer_truth
    with patch.object(app, "selection", side_effect=selected), patch.object(app, "prefer_truth", side_effect=policy):
        final = finder.retrieve(case["question"])
    chosen = {row_id(p): (i, p) for i, p in enumerate(final, start=1) if p.zim_path is None}
    shortlisted = {row_id(p): i for i, p in enumerate(finder.library, start=1)}
    eligible = [p for p in finder.library if p.tier.used_for_answers]
    indexes = {row_id(p): i for i, p in enumerate(eligible)}
    details = {}
    for key in anchors:
        i = indexes.get(key)
        details[key] = {
            "shortlist_position": shortlisted.get(key),
            "union_position": i + 1 if i is not None else None,
            "passed_source_policy": i in policy_ids if i is not None and policy_ids is not None else None,
            "union_score": union_score.get(i),
            "union_bm25_rank": union_rank.get(i),
            "selection_position": union_selection.index(i) + 1 if union_selection is not None and i in union_selection else None,
            "final_position": chosen[key][0] if key in chosen else None,
        }
    supports = matching_passages(case, final)
    return {
        "library_slot_ids": library_selection,
        "library": [passage_row(p) for p in finder.library],
        "final": [passage_row(p) for p in final],
        "hit": bool(supports),
        "target_details": details,
        "union_constraints": union_constraints,
    }


def classify(docs, anchors, boundary, lexical, result, cap):
    if result["hit"]:
        return "pc-hit"
    if not docs:
        return "expected-file-missing"
    if not anchors:
        return "anchor-split-across-chunks" if boundary else "anchor-not-in-indexed-body"
    eligible = {row_id for row_id, row in anchors.items() if row["ask_eligible"]}
    if not eligible:
        return "ask-scope-filter"
    matching = eligible.intersection(lexical)
    if not matching:
        return "anchor-not-an-fts-match"
    if cap is not None and not any(lexical[row_id]["fts_position"] <= cap for row_id in matching):
        return "candidate-window"
    details = list(result["target_details"].values())
    shortlist = [p for p in details if p["shortlist_position"] is not None]
    if not shortlist:
        return "library-bm25-shortlist"
    active = [p for p in shortlist if p["union_position"] is not None]
    if not active:
        return "library-source-eligibility"
    policy = [p for p in active if p["passed_source_policy"]]
    if not policy:
        return "union-source-policy"
    if any(p["selection_position"] is not None for p in policy):
        return "final-order-or-slot-cutoff"
    return "union-bm25-or-passage-budget"


def measure(db, zims, case, observation, historic, allowed):
    docs, anchor_chunks, boundary, count = find_anchors(db, case, allowed)
    match, rows = matching_rows(db, case["question"])
    lexical, ranks = rank_maps(rows, anchor_chunks, allowed)
    keyed = {(p["doc_id"], p["chunk"]) for p in anchor_chunks.values()}
    warm = QueryZims(zims, case["question"])
    caps = {}
    for cap in CAPS:
        name = CAP_NAMES[cap]
        result = audit_cap(db, warm, case, cap, historic, keyed)
        result["classification"] = classify(docs, anchor_chunks, boundary, lexical, result, cap)
        result["target_details"] = {
            str(chunk_id): {
                **result["target_details"][row["doc_id"], row["chunk"]],
                "bm25_eligible_rank": ranks[name].get(chunk_id),
            }
            for chunk_id, row in anchor_chunks.items()
        }
        result["scanned_match_rows"] = len(rows[:cap])
        result["files_top3"] = list(dict.fromkeys(row["file"] for row in result["final"]))[:3]
        caps[name] = result
    return {
        "corpus": observation["corpus"], "id": case["id"], "question": case["question"],
        "topic": case["topic"], "expected_file": case["expected_file"],
        "expected_phrase_sha256": hashlib.sha256(case["expected_phrase"].encode("utf-8")).hexdigest(),
        "expected_docs": [{"id": doc_id, "provenance": provenance, "chunks": count[doc_id]}
                          for doc_id, provenance in docs],
        "anchors": [{**row, **lexical.get(chunk_id, {})} for chunk_id, row in anchor_chunks.items()],
        "cross_chunk_anchors": boundary, "fts_match": match, "matched_rows": len(rows),
        "observed": observation,
        "rank_terms": subject_of(case["question"])[0],
        "native_title_candidates": [{"title": h.title, "file": Path(h.file).name, "path": h.path} for h in warm.titles],
        "native_text_candidates": [{"title": h.title, "file": Path(h.file).name, "path": h.path} for h in warm.hits],
        "caps": caps,
    }


def study(db, zims, eval_dir, observations, historic):
    cases = {}
    for filename in CORPORA:
        payload = json.loads((eval_dir / filename).read_bytes())
        cases[filename] = {row["id"]: row for row in payload["cases"]}
    allowed = app.Retriever(db).allowed_docs("ask")
    results = []
    skipped_unscored = []
    for index, observation in enumerate(observations, start=1):
        filename, case_id = observation["corpus"], observation["id"]
        if filename not in CORPORA:
            raise ValueError(f"Unapproved corpus {filename!r}")
        case = cases[filename][case_id]
        if case.get("expected_file") is None:
            if observation.get("device_hit") is not None:
                raise ValueError(f"Expected unscored device row for {filename}:{case_id}")
            skipped_unscored.append([filename, case_id])
            continue
        if not case.get("expected_phrase"):
            raise ValueError(f"No positive file/phrase anchor for {filename}:{case_id}")
        row = measure(db, zims, case, observation, historic, allowed)
        results.append(row)
        print(f"{index}/{len(observations)} {filename}:{case_id} {row['caps']['20000']['classification']}",
              file=sys.stderr, flush=True)
    return {"zims": [Path(name).name for name in zims.open], "historic_filenames": sorted(historic),
            "20k_classifications": dict(Counter(row["caps"]["20000"]["classification"] for row in results)),
            "observed_device_20k_misses": dict(Counter(row["caps"]["20000"]["classification"] for row in results
                                                      if row["observed"]["device_hit"] is False)),
            "observed_device_20k_hits": dict(Counter(row["caps"]["20000"]["classification"] for row in results
                                                     if row["observed"]["device_hit"] is True)),
            "skipped_unscored": skipped_unscored, "cases": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("--eval-dir", type=Path, required=True)
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--historic-list", type=Path, required=True)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    observations = json.loads(args.observations.read_bytes())
    historic = set(json.loads(args.historic_list.read_bytes()))
    with closing(sqlite3.connect(args.index.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        result = study(db, ZimLibrary.kit(args.kit), args.eval_dir, observations, historic)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
