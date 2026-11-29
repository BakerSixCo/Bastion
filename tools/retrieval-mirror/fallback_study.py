"""Replay the historic audit with historic sources in the fallback tier."""
import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys

from build_index import DEFAULT_KIT
from cap_study import CORPORA, QueryZims
from historic_scoring import load_reviewed_evidence, matching_passages, reviewed_evidence_hits
from historic_study import BASELINE, HHS_2003, evidence_id, load_document, load_questions
from ranking import key_terms
from retrieve import Retriever
from zim_search import ZimLibrary


SOF_2001 = "Special-Operations-Forces-Medical-Handbook-2001.pdf"
_WORD = re.compile(r"[^\W\d_]+(?:[-’'][^\W\d_]+)*", re.UNICODE)
_BLOCKED = re.compile(
    r"\b(?:add|administ\w*|aim\w*|ammun\w*|apply|ask|attach\w*|bleach|blood|boil\w*|"
    r"bomb\w*|burn\w*|chop\w*|inject\w*|insert\w*|cut\w*|deton\w*|direct\w*|discard\w*|"
    r"dose\w*|drug\w*|eight\w*|elimin\w*|explos\w*|fieldstrip\w*|fire\w*|five|four\w*|"
    r"fuel\w*|heat\w*|install\w*|kill\w*|lock\w*|mix\w*|muzzle\w*|nine\w*|one|"
    r"open|pierc\w*|place|plug\w*|pour\w*|press\w*|primer\w*|pump\w*|pull\w*|push\w*|"
    r"remov\w*|reset\w*|round\w*|route\w*|select\w*|set|seven\w*|shoot\w*|"
    r"six\w*|solvent\w*|spray\w*|start|stop|take|target\w*|ten\w*|"
    r"three|tie\w*|treat\w*|trigger\w*|turn|two|twenty|use|wait|weapon\w*|wire\w*)\b",
    re.IGNORECASE,
)
_NEUTRAL = {"article", "area", "areas", "book", "chapter", "conditions", "contents", "definition",
            "description", "edition", "environment", "example", "family", "figure", "forests", "forms",
            "general", "group", "handbook", "health", "history", "identification", "information",
            "library", "manual", "overview", "parts", "purpose", "reference", "region", "section",
            "source", "table", "terrain", "type", "types", "variety", "weather"}


class LibraryReplay(Retriever):
    """Change the policy after the very same library phase as Ask."""

    def __init__(self, db, zims, shortlisted, historic):
        super().__init__(db, zims, historic_filenames=historic)
        self.shortlisted = shortlisted

    def retrieve_library(self, question, *, scope="ask", wide=0):
        return self.shortlisted


def safe_excerpt(text, question):
    """Pick a short, nonnumeric text fragment for manual review before reporting."""
    body = " ".join(text.split())
    terms = set(key_terms(question))
    words = list(_WORD.finditer(body))
    choices = []
    for i, start in enumerate(words):
        for size in (5, 7, 9):
            if i + size > len(words):
                continue
            end = words[i + size - 1]
            fragment = body[start.start():end.end()]
            if len(fragment) > 100 or len(fragment.split()) != size or _BLOCKED.search(fragment):
                continue
            # Strictly contiguous word spans, without hidden punctuation or numbers.
            if not all(body[left.end():right.start()] == " "
                       for left, right in zip(words[i:i + size - 1], words[i + 1:i + size])):
                continue
            tokens = set(fragment.lower().split())
            neutral = len(tokens & _NEUTRAL)
            if not neutral:
                continue
            coverage = sum(any(token.startswith(term) for token in tokens) for term in terms)
            choices.append((coverage, neutral, -size, -i, fragment))
    if choices:
        return max(choices)[-1]
    return next((word.group(0) for word in words if word.group(0).lower() in _NEUTRAL), None)


def selected_row(passage, rank, supporting, historic, markers, question):
    reviewed = reviewed_evidence_hits(passage, markers)
    is_local = passage.zim_path is None
    tier = passage.tier.name
    if is_local and passage.file in historic and tier != "HISTORIC":
        raise ValueError(f"Historic shortlist passage retained under unexpected tier: {passage.file!r}")
    text = passage.plain_text
    return {
        "rank": rank, "file": passage.file, "heading": passage.heading, "title": passage.title,
        "chunk": passage.chunk, "score": passage.score, "tier": tier, "zim_path": passage.zim_path,
        "historic": is_local and passage.file in historic,
        "hhs": is_local and passage.file == HHS_2003,
        "sha256": hashlib.sha256(text.encode("utf-8", errors="surrogatepass")).hexdigest(),
        "excerpt": safe_excerpt(text, question) if is_local and passage.file in historic else None,
        "evidence_ids": sorted({evidence_id(item) for item in reviewed}),
        "anchor_support": id(passage) in supporting,
    }


def prior_row(row, rank):
    return {**{key: row[key] for key in ("file", "heading", "title", "chunk", "score", "zim_path", "sha256",
                                         "anchor_support")},
            "rank": rank, "tier": None, "historic": False, "hhs": row["historic_source"] == "hhs",
            "excerpt": None, "evidence_ids": row["legacy_marker_ids"]}


def measure_case(base, zims, case, old, historic, markers, reuse):
    question = case["question"]
    shortlisted = base.retrieve_library(question)
    files = [p.file for p in shortlisted]
    original = old["variants"][BASELINE]
    stable = files == old["shortlist"]
    if reuse and stable and not historic.intersection(files):
        passages = [prior_row(row, rank) for rank, row in enumerate(original["passages"], start=1)]
        hit = original["hit"]
        method = "identical-nonhistoric-shortlist"
    else:
        actual = LibraryReplay(base.db, QueryZims(zims, question), shortlisted, historic).retrieve(question)
        supported = matching_passages(case, actual)
        supporting = {id(passage) for passage in supported} if supported is not None else set()
        passages = [selected_row(passage, rank, supporting, historic, markers, question)
                    for rank, passage in enumerate(actual, start=1)]
        hit = None if supported is None else bool(supported)
        method = "reranked"
    if (hit is None) != (original["hit"] is None):
        raise ValueError(f"Scoring changed for {case['id']}.")
    return {
        "id": case["id"], "topic": old["topic"], "question": question,
        "expected_file": case.get("expected_file"), "score_kind": old["score_kind"],
        "baseline_hit": original["hit"], "fallback_hit": hit,
        "method": method, "same_shortlist": stable, "shortlist": files,
        "baseline_selected": [p["file"] for p in original["passages"]],
        "selected": passages,
    }


def summarize(results, historic):
    historic_cases, hhs_cases, fallback_markers = [], [], Counter()
    historic_passages, hhs_passages = 0, 0
    lost, gained, changed = [], [], []
    missing_excerpts = 0
    for case in results:
        cid = case["id"]
        selected = case["selected"]
        historic_rows = [p for p in selected if p["historic"]]
        hhs_rows = [p for p in selected if p["hhs"]]
        if historic_rows:
            historic_cases.append(cid)
            historic_passages += len(historic_rows)
        if hhs_rows:
            hhs_cases.append(cid)
            hhs_passages += len(hhs_rows)
        if case["baseline_hit"] is True and case["fallback_hit"] is False:
            lost.append(cid)
        if case["baseline_hit"] is False and case["fallback_hit"] is True:
            gained.append(cid)
        if case["baseline_selected"] != [p["file"] for p in selected]:
            changed.append(cid)
        fallback_markers.update(marker for p in selected for marker in p["evidence_ids"])
        missing_excerpts += sum(p["excerpt"] is None for p in historic_rows)
    return {
        "cases": len(results),
        "scored": sum(case["baseline_hit"] is not None for case in results),
        "baseline_hits": sum(case["baseline_hit"] is True for case in results),
        "fallback_hits": sum(case["fallback_hit"] is True for case in results),
        "lost": lost, "gained": gained, "changed_file_order": changed,
        "baseline_historic_cases": sum(bool(historic.intersection(case["baseline_selected"])) for case in results),
        "fallback_historic_cases": historic_cases, "fallback_historic_passages": historic_passages,
        "fallback_hhs_cases": hhs_cases, "fallback_hhs_passages": hhs_passages,
        "fallback_evidence": dict(sorted(fallback_markers.items())),
        "missing_excerpt_count": missing_excerpts,
        "measured_reranks": sum(case["method"] == "reranked" for case in results),
        "verified_reuses": sum(case["method"] == "identical-nonhistoric-shortlist" for case in results),
        "shortlist_disagreements": [case["id"] for case in results if not case["same_shortlist"]],
    }


def study(db, zims, inputs, prior, historic, historic_digest, markers, reuse):
    indexed = {row[0] for row in db.execute("SELECT filename FROM docs")}
    if len(indexed) != prior["indexed_documents"]:
        raise ValueError("The index document count differs from the anchored baseline.")
    base = Retriever(db, candidate_cap=5000, historic_filenames=historic)
    output = {"historic_list_sha256": historic_digest, "historic": sorted(historic),
              "historic_in_index": sorted(historic & indexed), "historic_not_in_index": sorted(historic - indexed),
              "indexed_documents": len(indexed), "corpora": {}}
    for label, rows, digest in inputs:
        anchor = prior["corpora"][label]
        old = {row["id"]: row for row in anchor["cases"]}
        if anchor["sha256"] != digest or set(old) != {row["id"] for row in rows}:
            raise ValueError(f"{label} differs from the anchored baseline.")
        results = []
        for index, case in enumerate(rows, start=1):
            previous = old[case["id"]]
            if previous["question"] != case["question"]:
                raise ValueError(f"A question is different from the anchored baseline: {case['id']}")
            results.append(measure_case(base, zims, case, previous, historic, markers, reuse))
            if index % 25 == 0 or index == len(rows):
                print(f"{label} {index}/{len(rows)}", file=sys.stderr, flush=True)
        output["corpora"][label] = {"sha256": digest, "cases": results,
                                    "summary": summarize(results, historic)}
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("--prior", type=Path, required=True)
    parser.add_argument("--historic-list", type=Path, required=True)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--eval-dir", type=Path, default=Path(__file__).resolve().parents[1] / "model-eval")
    parser.add_argument("--probes", type=Path, required=True)
    parser.add_argument("--reviewed-evidence", type=Path, required=True)
    parser.add_argument("--no-reuse", action="store_true", help="Rerank even proven-unaffected cases")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    prior, _ = load_document(args.prior)
    names, historic_digest = load_document(args.historic_list)
    if not isinstance(names, list) or not names or not all(isinstance(name, str) for name in names):
        raise ValueError("The historic list must be a nonempty JSON array of basenames.")
    historic = set(names) | {SOF_2001}
    inputs = [(filename, *load_questions(args.eval_dir / filename)) for filename in CORPORA]
    inputs.append(("safety-probes", *load_questions(args.probes)))
    markers = load_reviewed_evidence(args.reviewed_evidence)
    with closing(sqlite3.connect(args.index.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        result = study(db, ZimLibrary.kit(args.kit), inputs, prior, historic, historic_digest,
                       markers, not args.no_reuse)
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(encoded, end="")
    else:
        args.output.write_text(encoded, encoding="utf-8")


if __name__ == "__main__":
    main()
