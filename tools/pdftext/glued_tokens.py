"""Measure where non-ASCII separators hide leading word prefixes in PDF text."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from itertools import groupby
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

from audit import ASCII_FOLD, SIMPLE_TOKEN, read_pages, token_part
from extract import DEFAULT_KIT, pdfs_under


SOFT_WRAP = re.compile(r"\u00ad[ \t]*\n[ \t]*")
# Include investigated characters even if the source has zero occurrences.
SUSPECTS = "\u00a0\u00ad\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
SUSPECTS += "\u2010\u2011\u2013\u2014\u2019\u202f\u205f\u2212\u3000\ufffd"


@dataclass
class PointCounts:
    immediate: int = 0
    in_runs: int = 0
    hidden: Counter = field(default_factory=Counter)
    hidden_without_own_document_prefix: int = 0
    terms_without_own_document_prefix: int = 0


@dataclass
class DocumentCounts:
    pages: int = 0
    runs: int = 0
    hidden: Counter = field(default_factory=Counter)
    points: dict = field(default_factory=lambda: defaultdict(PointCounts))
    soft_hyphen_wraps: int = 0
    hidden_without_document_prefix: int = 0
    terms_without_document_prefix: int = 0


def scan(pages):
    row = DocumentCounts(pages=len(pages))
    vocabulary = set()
    for page in pages:
        row.soft_hyphen_wraps += sum(
            0 < m.start() and m.end() < len(page)
            and page[m.start() - 1].isalpha() and page[m.end()].isalpha()
            for m in SOFT_WRAP.finditer(page)
        )
        for match in SIMPLE_TOKEN.finditer(page):
            token = match.group()
            if token.isascii():
                vocabulary.add(token.lower())
                continue
            folded = token.translate(ASCII_FOLD)
            vocabulary.add(folded)
            if token.isalpha():
                continue
            parts = [(kind, "".join(chars)) for kind, chars in groupby(token, key=token_part)]
            for index in range(1, len(parts) - 1):
                kind, separator = parts[index]
                if kind != "joiner" or parts[index - 1][0] != "letter" or parts[index + 1][0] != "letter":
                    continue
                row.runs += 1
                if len(separator) == 1:
                    row.points[separator].immediate += 1
                for char in separator:
                    row.points[char].in_runs += 1
                suffix = parts[index + 1][1].translate(ASCII_FOLD)
                if not folded.startswith(suffix):
                    row.hidden[suffix] += 1
                    # One suffix occurrence can have multiple contributing code points.
                    for char in set(separator):
                        row.points[char].hidden[suffix] += 1
    return row, vocabulary


def missing_prefixes(vocabulary, words):
    missing = set()
    ordered = sorted(vocabulary)
    for word in words:
        index = bisect_left(ordered, word)
        if index == len(ordered) or not ordered[index].startswith(word):
            missing.add(word)
    return missing


def count_missing(hidden, missing):
    return sum(count for word, count in hidden.items() if word in missing)


def verify_fts4(characters):
    """Use isolated rows so unrelated correct occurrences cannot satisfy a query."""
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE VIRTUAL TABLE fixture USING fts4(content)")
        for char in characters:
            db.execute("DELETE FROM fixture")
            db.executemany("INSERT INTO fixture(rowid,content) VALUES (?,?)", [
                (1, f"First{char}Second"), (2, "First Second"),
            ])
            for query, expected in [('"FIRST*"', [1, 2]), ('"SECOND*"', [2])]:
                ids = [row[0] for row in db.execute(
                    "SELECT rowid FROM fixture WHERE fixture MATCH ? ORDER BY rowid", (query,),
                )]
                if ids != expected:
                    raise ValueError(f"FTS4 simple disagrees for U+{ord(char):04X}, {query}: {ids}")
    return len(characters)


POINT_HEADER = [
    "code_point", "unicode_name", "category", "immediate_occurrences", "run_occurrences",
    "hidden_occurrences", "hidden_terms", "hidden_without_own_document_prefix",
    "terms_without_own_document_prefix", "hidden_without_kit_prefix", "terms_without_kit_prefix",
]


def point_row(char, row, missing_kit):
    return [
        f"U+{ord(char):04X}", unicodedata.name(char, "UNNAMED"),
        unicodedata.category(char), row.immediate, row.in_runs, row.hidden.total(),
        len(row.hidden), row.hidden_without_own_document_prefix, row.terms_without_own_document_prefix,
        count_missing(row.hidden, missing_kit), len(row.hidden.keys() & missing_kit),
    ]


def write_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(header)
        writer.writerows(rows)


def audit(kit, output):
    docs = pdfs_under(kit / "docs")
    if not docs:
        raise ValueError(f"No kit PDFs at {kit / 'docs'}")
    documents = {}
    kit_vocabulary = set()
    kit_hidden = Counter()
    all_points = defaultdict(PointCounts)
    for pdf in docs:
        pages = read_pages(kit / ".textcache-pdfbox" / f"{pdf.name}.txt")
        row, vocabulary = scan(pages)
        missing = missing_prefixes(vocabulary, row.hidden)
        row.hidden_without_document_prefix = count_missing(row.hidden, missing)
        row.terms_without_document_prefix = len(missing)
        kit_vocabulary.update(vocabulary)
        kit_hidden.update(row.hidden)
        for char, point in row.points.items():
            point.hidden_without_own_document_prefix = count_missing(point.hidden, missing)
            point.terms_without_own_document_prefix = len(point.hidden.keys() & missing)
            total = all_points[char]
            total.immediate += point.immediate
            total.in_runs += point.in_runs
            total.hidden.update(point.hidden)
            total.hidden_without_own_document_prefix += point.hidden_without_own_document_prefix
            total.terms_without_own_document_prefix += point.terms_without_own_document_prefix
        documents[pdf.name] = row

    missing_kit = missing_prefixes(kit_vocabulary, kit_hidden)
    observed = len(all_points)
    points = sorted(set(all_points) | set(SUSPECTS))
    tested = verify_fts4(points)
    output.mkdir(parents=True, exist_ok=True)
    write_tsv(output / "glued-points.tsv", POINT_HEADER, (
        point_row(char, all_points[char], missing_kit) for char in points
    ))
    write_tsv(output / "glued-documents.tsv", [
        "source", "pages", "runs", "hidden_occurrences", "hidden_terms",
        "hidden_without_document_prefix", "terms_without_document_prefix",
        "hidden_without_kit_prefix", "terms_without_kit_prefix", "soft_hyphen_wraps",
    ], (
        [
            source, row.pages, row.runs, row.hidden.total(), len(row.hidden),
            row.hidden_without_document_prefix, row.terms_without_document_prefix,
            count_missing(row.hidden, missing_kit), len(row.hidden.keys() & missing_kit), row.soft_hyphen_wraps,
        ]
        for source, row in documents.items()
    ))
    write_tsv(output / "glued-document-points.tsv", ["source", *POINT_HEADER], (
        [source, *point_row(char, point, missing_kit)]
        for source, row in documents.items() for char, point in sorted(row.points.items())
    ))
    summary = {
        "documents": len(documents),
        "pages": sum(row.pages for row in documents.values()),
        "immediate_occurrences": sum(point.immediate for point in all_points.values()),
        "run_occurrences": sum(point.in_runs for point in all_points.values()),
        "runs": sum(row.runs for row in documents.values()),
        "hidden_occurrences": kit_hidden.total(),
        "hidden_terms": len(kit_hidden),
        "hidden_without_own_document_prefix": sum(row.hidden_without_document_prefix for row in documents.values()),
        "hidden_without_kit_prefix": count_missing(kit_hidden, missing_kit),
        "terms_without_kit_prefix": len(missing_kit),
        "soft_hyphen_wraps": sum(row.soft_hyphen_wraps for row in documents.values()),
        "observed_code_points": observed,
        "fts4_tested_code_points": tested,
        "sqlite_version": sqlite3.sqlite_version,
    }
    (output / "glued-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--output", type=Path, required=True, help="directory for TSV and JSON measurements")
    args = parser.parse_args()
    audit(args.kit, args.output)


if __name__ == "__main__":
    main()
