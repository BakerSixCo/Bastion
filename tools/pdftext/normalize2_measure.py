"""Compare the current and proposed PDF normalization with native SQLite FTS4."""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sqlite3

from audit import inventory, read_pages
from compare_order import compare_anchors
from extract import DEFAULT_KIT


HORIZONTAL = r"[ \t\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]"
NUMBER = rf"\d+(?:[.,\u066b\u066c/:⁄]\d+)*(?:{HORIZONTAL}\d{{3}}(?!\d))*"
SIGN = rf"(?:[+−-]{HORIZONTAL}*)?"
RANGE_MARK = r"[-−\u2010-\u2015]"
NUMERIC_EXPRESSION = re.compile(
    rf"(?<!\d)(?:{SIGN}{NUMBER})"
    rf"(?:(?:{HORIZONTAL}*{RANGE_MARK}{HORIZONTAL}*|{HORIZONTAL}+to{HORIZONTAL}+)"
    rf"{SIGN}{NUMBER})?",
    re.IGNORECASE,
)
NUMBER_RANGE = re.compile(
    rf"(?<!\d){SIGN}{NUMBER}"
    rf"(?:{HORIZONTAL}*{RANGE_MARK}{HORIZONTAL}*|{HORIZONTAL}+to{HORIZONTAL}+)"
    rf"{SIGN}{NUMBER}",
    re.IGNORECASE,
)

# Spell out the same lexical Roman forms protected by the proposed pass.
ROMAN_RANGE = re.compile(rf"(?<!\w)[IVXLCDMivxlcdm]{{1,15}}{HORIZONTAL}*{RANGE_MARK}"
                         rf"{HORIZONTAL}*[IVXLCDMivxlcdm]{{1,15}}(?!\w)")

NUMBER_WORD = (
    r"(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|"
    r"thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)"
)
WORD_RANGE = re.compile(
    rf"(?<!\w){NUMBER_WORD}"
    rf"(?:{HORIZONTAL}*{RANGE_MARK}{HORIZONTAL}*|{HORIZONTAL}+to{HORIZONTAL}+)"
    rf"{NUMBER_WORD}(?!\w)",
    re.IGNORECASE,
)

SCHEMA = """
CREATE VIRTUAL TABLE baseline USING fts4(content, tokenize=simple);
CREATE VIRTUAL TABLE comparison USING fts4(content, tokenize=simple);
CREATE VIRTUAL TABLE baseline_vocab USING fts4aux(baseline);
CREATE VIRTUAL TABLE comparison_vocab USING fts4aux(comparison);
CREATE VIRTUAL TABLE words USING fts3tokenize(simple);
"""


@dataclass(frozen=True)
class PrefixChange:
    term: str
    baseline_exact: int
    comparison_exact: int
    baseline_pages: int
    comparison_pages: int
    gained_pages: int
    lost_pages: int

    @property
    def document_gained(self):
        return self.baseline_pages == 0 < self.comparison_pages

    @property
    def document_lost(self):
        return self.comparison_pages == 0 < self.baseline_pages


def digits(text):
    """Count and retain the original order of Unicode decimal digits."""
    return "".join(character for character in text if character.isdecimal())


def numeric_signatures(text):
    """Track ordered digits and exact spellings of numbers and ranges."""
    return (digits(text), NUMERIC_EXPRESSION.findall(text),
            NUMBER_RANGE.findall(text), ROMAN_RANGE.findall(text), WORD_RANGE.findall(text))


def fts_prefix_changes(before, after):
    """Query changed alphabetic terms as quoted prefixes in native FTS4."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(SCHEMA)
        db.executemany("INSERT INTO baseline(rowid, content) VALUES (?, ?)", enumerate(before, 1))
        db.executemany("INSERT INTO comparison(rowid, content) VALUES (?, ?)", enumerate(after, 1))
        db.commit()
        left = dict(db.execute("SELECT term, occurrences FROM baseline_vocab WHERE col = '*'"))
        right = dict(db.execute("SELECT term, occurrences FROM comparison_vocab WHERE col = '*'"))
        candidates = set()
        for old_page, new_page in zip(before, after, strict=True):
            if old_page == new_page:
                continue
            a, b = (Counter(token for token, in db.execute(
                "SELECT token FROM words WHERE input = ?", (page,),
            ) if token.isalpha()) for page in (old_page, new_page))
            candidates.update((a - b) | (b - a))
        for term in sorted(candidates):
            query = (f'"{term}*"',)
            before_hits = {rowid for rowid, in db.execute(
                "SELECT rowid FROM baseline WHERE baseline MATCH ?", query,
            )}
            after_hits = {rowid for rowid, in db.execute(
                "SELECT rowid FROM comparison WHERE comparison MATCH ?", query,
            )}
            yield PrefixChange(
                term, left.get(term, 0), right.get(term, 0), len(before_hits), len(after_hits),
                len(after_hits - before_hits), len(before_hits - after_hits),
            )


DOCUMENT_FIELDS = (
    "source", "pages", "changed_pages", "tested_terms", "document_prefix_gains",
    "document_prefix_losses", "page_prefix_gains", "page_prefix_losses",
    "exact_alpha_occurrences_added", "exact_alpha_occurrences_removed",
    "digit_changed_pages", "number_changed_pages", "range_changed_pages",
    "roman_range_changed_pages", "word_range_changed_pages",
)
TERM_FIELDS = (
    "source", "term", "baseline_exact", "comparison_exact", "baseline_pages",
    "comparison_pages", "gained_pages", "lost_pages", "document_gained", "document_lost",
)
NUMERIC_FIELDS = ("source", "page", "digits_changed", "number_spellings_changed",
                  "range_spellings_changed", "roman_ranges_changed", "word_ranges_changed")
ANCHOR_FIELDS = ("corpus", "id", "source", "source_page", "baseline_pages", "comparison_pages")


def document_changes(name, before, after, terms, numeric):
    if len(before) != len(after):
        raise ValueError(f"{name}: cache page count differs")
    totals = dict.fromkeys(DOCUMENT_FIELDS[2:], 0)
    for page, (left, right) in enumerate(zip(before, after, strict=True), 1):
        if left == right:
            continue
        totals["changed_pages"] += 1
        a, b = numeric_signatures(left), numeric_signatures(right)
        changes = tuple(int(x != y) for x, y in zip(a, b, strict=True))
        for field, count in zip(DOCUMENT_FIELDS[-5:], changes, strict=True):
            totals[field] += count
        if any(changes):
            numeric.writerow((name, page, *changes))

    if totals["changed_pages"]:
        for change in fts_prefix_changes(before, after):
            terms.writerow({
                "source": name, **asdict(change),
                "document_gained": int(change.document_gained), "document_lost": int(change.document_lost),
            })
            totals["tested_terms"] += 1
            totals["document_prefix_gains"] += change.document_gained
            totals["document_prefix_losses"] += change.document_lost
            totals["page_prefix_gains"] += change.gained_pages
            totals["page_prefix_losses"] += change.lost_pages
            occurrence_delta = change.comparison_exact - change.baseline_exact
            totals["exact_alpha_occurrences_added"] += max(0, occurrence_delta)
            totals["exact_alpha_occurrences_removed"] += max(0, -occurrence_delta)

    return {"source": name, "pages": len(before), **totals}


def measure(kit, baseline, comparison, output):
    docs = inventory(kit / "docs")
    output.mkdir(parents=True, exist_ok=True)
    total = Counter()
    distinct_gains, distinct_losses = set(), set()
    with (
        (output / "normalize2-documents.tsv").open("w", encoding="utf-8", newline="") as doc_file,
        (output / "normalize2-terms.tsv").open("w", encoding="utf-8", newline="") as term_file,
        (output / "normalize2-numeric.tsv").open("w", encoding="utf-8", newline="") as number_file,
        (output / "normalize2-anchors.tsv").open("w", encoding="utf-8", newline="") as anchor_file,
    ):
        doc_writer = csv.DictWriter(doc_file, DOCUMENT_FIELDS, delimiter="\t")
        term_writer = csv.DictWriter(term_file, TERM_FIELDS, delimiter="\t")
        number_writer = csv.writer(number_file, delimiter="\t")
        anchor_writer = csv.writer(anchor_file, delimiter="\t")
        doc_writer.writeheader()
        term_writer.writeheader()
        number_writer.writerow(NUMERIC_FIELDS)
        anchor_writer.writerow(ANCHOR_FIELDS)
        for name in sorted(docs, key=str.casefold):
            if docs[name].suffix.lower() != ".pdf":
                continue
            before, after = (read_pages(folder / f"{name}.txt") for folder in (baseline, comparison))
            row = document_changes(name, before, after, term_writer, number_writer)
            doc_writer.writerow(row)
            total.update({field: row[field] for field in DOCUMENT_FIELDS[1:]})
            total["documents"] += 1
            total["changed_documents"] += bool(row["changed_pages"])
            total["documents_with_prefix_gains"] += bool(row["document_prefix_gains"])
            total["documents_with_prefix_losses"] += bool(row["document_prefix_losses"])
        compare_anchors(docs, baseline, comparison, anchor_writer)

    with (output / "normalize2-terms.tsv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            if row["document_gained"] == "1":
                distinct_gains.add(row["term"])
            if row["document_lost"] == "1":
                distinct_losses.add(row["term"])

    anchors = defaultdict(Counter)
    with (output / "normalize2-anchors.tsv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            before, after = bool(row["baseline_pages"]), bool(row["comparison_pages"])
            anchors[row["corpus"]].update({
                "cases": 1, "baseline_matches": before, "comparison_matches": after,
                "gained": after and not before, "lost": before and not after,
            })

    summary = {
        **total, "unique_spellings_with_document_gains": len(distinct_gains),
        "unique_spellings_with_document_losses": len(distinct_losses),
        "sqlite_version": sqlite3.sqlite_version, "anchors": anchors,
    }
    (output / "normalize2-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n",
    )
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--comparison", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    measure(args.kit, args.baseline, args.comparison, args.output)


if __name__ == "__main__":
    main()
