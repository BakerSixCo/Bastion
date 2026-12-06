"""Score a lexical currency baseline over each case's cited pages."""

import argparse
from collections import Counter
from contextlib import closing
import json
from math import log
from pathlib import Path
import re

import pypdfium2 as pdf


def tokens(value):
    return re.findall(r"[^\W_]+", value.casefold())


def scores(question, pages):
    counts = [Counter(tokens(text)) for text in pages]
    lengths = [sum(c.values()) for c in counts]
    avg = sum(lengths) / len(lengths) or 1
    result = [0.0] * len(counts)
    for term in set(tokens(question)):
        frequency = sum(term in c for c in counts)
        idf = log(1 + (len(counts) - frequency + 0.5) / (frequency + 0.5))
        for i, c in enumerate(counts):
            hits = c[term]
            if hits:
                result[i] += idf * hits * 2.2 / (hits + 1.2 * (0.25 + 0.75 * lengths[i] / avg))
    return result


def load_text(source, kit):
    path = (kit / source["document"]).resolve()
    if not path.is_relative_to(kit.resolve()):
        raise ValueError("Source is outside the kit")
    if "file_page" in source:
        with pdf.PdfDocument(path) as doc, closing(doc[source["file_page"] - 1]) as page:
            with closing(page.get_textpage()) as text:
                return text.get_text_bounded()
    return path.read_text(encoding="utf-8-sig").splitlines()[source["file_line"] - 1]


def evaluate(rows, kit):
    cached = {}

    def key(ref):
        return (ref["sha256"], ref.get("file_page"), ref.get("file_line"))

    for row in rows:
        current = row["expected"]["sources"]
        older = row["must_not_rank_above"]
        refs = {key(source): source for source in [*current, *older]}
        for location, source in refs.items():
            if location not in cached:
                cached[location] = load_text(source, kit)
        ranked = dict(zip(refs, scores(row["question"], [cached[k] for k in refs]), strict=True))
        best_current = max(ranked[key(ref)] for ref in current)
        best_older = max((ranked[key(ref)] for ref in older), default=float("-inf"))
        # A score tie cannot prove a first-place win or a preferential older match.
        yield row["id"], best_current > best_older, best_older > best_current, bool(older)


def evaluate_year(rows):
    for row in rows:
        older = row["must_not_rank_above"]
        if older:
            latest_current = max(ref["edition_year"] for ref in row["expected"]["sources"])
            latest_older = max(ref["edition_year"] for ref in older)
            yield latest_current > latest_older, latest_older > latest_current


def authority_inversions(row):
    """Return higher-authority current and strictly newer lower-authority pairs."""
    return [
        (current, lower)
        for current in row["expected"]["sources"]
        for lower in row["must_not_rank_above"]
        if lower["edition_year"] > current["edition_year"]
        and lower["authority_class"] > current["authority_class"]
    ]


def report(path, rows, kit):
    results = list(evaluate(rows, kit))
    comparable = [row for row in results if row[3]]
    lex_current = sum(row[1] for row in comparable)
    lex_older = sum(row[2] for row in comparable)
    year = list(evaluate_year(rows))
    year_current = sum(current for current, _ in year)
    year_older = sum(older for _, older in year)
    print(f"{path.name}: {len(rows)} cases, {len(comparable)} pairwise comparable")
    print(f"  BM25: current {lex_current}, older {lex_older}, equal {len(comparable) - lex_current - lex_older}")
    print(f"  authority inversion cases: {sum(bool(authority_inversions(row)) for row in rows)}")
    print(f"  edition year: current {year_current}, older {year_older}, equal {len(year) - year_current - year_older}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("dataset", type=Path, nargs="+")
    args = parser.parse_args()
    for path in args.dataset:
        rows = json.loads(path.read_bytes())["questions"]
        report(path, rows, args.kit)


if __name__ == "__main__":
    main()
