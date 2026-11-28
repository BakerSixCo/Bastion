"""Gate screen cap and chunk variants on the Android isolated retrieval fixture."""
import argparse
from contextlib import closing
import json
from pathlib import Path

from build_index import add_document, connect, utf16_length
from ranking import keyword_query
from retrieval_eval import CASES, DOCUMENTS
from retrieve import DEFAULT_CANDIDATE_CAP, Retriever


def measure(assets, targets, caps):
    """Run the same fixture imports and phrase criteria for each target and cap."""
    variants = []
    for target in targets:
        with closing(connect()) as db:
            for asset, filename, provenance in DOCUMENTS:
                raw = (assets / asset).read_bytes()
                # All inputs are plain text. PDF-only switches do not run here.
                add_document(
                    db, filename, raw.decode("utf-8"), provenance=provenance,
                    size_bytes=len(raw), chunk_target=target,
                )
            chunk_count = db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
            candidates = [
                db.execute("SELECT COUNT(*) FROM chunk_fts WHERE chunk_fts MATCH ?",
                           (keyword_query(question),)).fetchone()[0]
                for question, _ in CASES
            ]
            for cap in caps:
                mirror = Retriever(db, candidate_cap=cap)
                cases = []
                for (question, must_contain), matches in zip(CASES, candidates):
                    passages = mirror.retrieve_library(question)
                    text = "\n".join(p.plain_text for p in passages)
                    folded = text.lower()
                    missing_count = sum(phrase.lower() not in folded for phrase in must_contain)
                    cases.append({
                        "question": question,
                        "hit": not missing_count,
                        "missing_anchor_count": missing_count,
                        "characters": utf16_length(text),
                        "files": [p.file for p in passages],
                        "titles": [p.title for p in passages],
                        "fts_matching_rows": matches,
                    })
                variants.append({
                    "chunk_target": target,
                    "candidate_cap": cap,
                    "hits": sum(case["hit"] for case in cases),
                    "case_count": len(CASES),
                    "indexed_chunks": chunk_count,
                    "average_characters": sum(case["characters"] for case in cases) // len(CASES),
                    "cases": cases,
                })
    return {"variants": variants}


def cap_argument(raw):
    if raw.lower() in {"0", "unlimited"}:
        return None
    try:
        size = int(raw)
    except ValueError as error:
        raise argparse.ArgumentTypeError("use a positive integer or unlimited") from error
    if size <= 0:
        raise argparse.ArgumentTypeError("use a positive integer or unlimited")
    return size


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    repo = Path(__file__).resolve().parents[2]
    parser.add_argument("--assets", type=Path, default=repo / "android/app/src/androidTest/assets")
    parser.add_argument("--target", type=int, choices=(500, 700, 900), action="append")
    parser.add_argument("--candidate-cap", type=cap_argument, action="append")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    targets = list(dict.fromkeys(args.target or [700]))
    caps = list(dict.fromkeys(args.candidate_cap or [DEFAULT_CANDIDATE_CAP]))
    results = measure(args.assets, targets, caps)
    text = json.dumps(results, indent=2) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        args.output.write_text(text, encoding="utf-8")
    return int(any(variant["hits"] != len(CASES) for variant in results["variants"]))


if __name__ == "__main__":
    raise SystemExit(main())
