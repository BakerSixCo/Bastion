"""Explain different-heading misses on the frozen tuning split."""
from collections import defaultdict
import argparse
import json
from pathlib import Path
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I does not add the script's folder

import heading_audit as audit  # noqa: E402
import headings  # noqa: E402


def diagnose(pages, rows, kit, cache, body_only=True):
    plan = {item["phone"]: item["pc"] for item in headings.read_json(kit / "phone-plan.json")["items"]}
    loader = Path(__file__).resolve().parents[1] / "kit" / "kit.py"
    reader = runpy.run_path(str(loader))["pypdf_module"]().PdfReader
    source_by_doc = {}
    for page in pages:
        name = page["doc"]
        if name in source_by_doc:
            continue
        source = audit.source_pdf(kit, plan, name, page["sha256"])
        last = max(entry["page"] for entry in pages if entry["doc"] == name)
        model = headings.docling_marks(cache / Path(name).stem, last, page["sha256"],
                                      body_only=body_only)
        outline = headings.bookmark_paths(reader(str(source)))
        source_by_doc[name] = model, outline
    _, misses = audit.audit(pages, rows, audit.scoring.anchor_found)
    result = defaultdict(list)
    for category, entries in misses.items():
        if not category.startswith("2d"):
            continue
        for entry in entries:
            gold = entry["gold"]
            leaf = gold[-1] if gold else ""
            page = entry["page"]
            model, outline = source_by_doc[entry["doc"]]
            model_hits = [(n, mark.text) for n, marks in model.items() if n <= page
                          for mark in marks if leaf and audit.same_leaf(mark.text, leaf)]
            outline_hits = [(n, path[-1]) for n, marks in outline.items() if 0 < n <= page
                            for path, _ in marks if leaf and audit.same_leaf(path[-1], leaf)]
            kind = "selection" if model_hits or outline_hits else "detection"
            result[kind].append({**entry, "docling": model_hits, "outline": outline_hits})
    return dict(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--docling", type=Path, required=True)
    parser.add_argument("--sections", type=Path, required=True)
    parser.add_argument("--flat-cache", action="store_true", help="include cached non-body headings for comparison")
    args = parser.parse_args()
    rows = {(name, page): entries for name, page, entries in headings.read_json(args.sections)}
    result = diagnose(audit.frozen_pages("tuning"), rows, args.kit, args.docling, body_only=not args.flat_cache)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
