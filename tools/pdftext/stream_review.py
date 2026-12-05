"""Audit page-level trade-offs before a filename gets a stream-order override."""

import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re

from audit import normalize_anchor, read_pages
from compare_order import WORD
from extract import DEFAULT_KIT, pdfs_under


GUTTER = re.compile(r" {3,}")
TOKEN = re.compile(r"[^\W_]+(?:[.,]\d+)?")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
VALUE_CELL = re.compile(
    r"[<>=~≤≥−+-]*\s*\d+(?:[.,]\d+)*(?:\s*(?:[-–—/]|to)\s*\d+(?:[.,]\d+)*)?"
    r"\s*(?:%|°\s*[CF]|[A-Za-zµμ°][A-Za-z0-9µμ°²³./-]{0,11})?",
    re.I,
)
MARGIN_LABEL = re.compile(r"\(?[0-9ivxlcdm][0-9ivxlcdmA-Z./-]{0,8}\)?", re.I)
CAPTION = re.compile(r"(?:figure|fig\.?|chart|table|diagram)\s+[A-Z]?\d", re.I)


def read_tsv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def folded(line):
    return " ".join(TOKEN.findall(line.casefold()))


def nonblank_lines(text):
    return [normalize_anchor(line) for line in text.split("\n") if normalize_anchor(line)]


def locate(needle, lines, exact=False):
    """Require a single line containing a phrase, with complete token boundaries."""
    if exact:
        indexes = [i for i, line in enumerate(lines) if line == needle]
    else:
        phrase = f" {needle} "
        indexes = [i for i, line in enumerate(lines) if phrase in f" {line} "]
    return indexes[0] if len(indexes) == 1 else None


def source_relations(visual_lines):
    """Take short labeled rows with at least three spatial cells as candidates."""
    for row in visual_lines:
        cells = GUTTER.split(row.strip())
        if len(cells) < 3:
            continue
        label = folded(cells[0])
        if not 2 <= len(label.split()) <= 8 or not any(c.isalpha() for c in label):
            continue
        for cell in cells[1:]:
            if VALUE_CELL.fullmatch(cell.strip()):
                value = folded(cell)
                if value and value != label:
                    yield label, value


def relation_flags(visual_lines, current, stream):
    """Record distance changes of traceable row fields, for source review."""
    seen = Counter(source_relations(visual_lines))
    results = []
    for (label, value), frequency in seen.items():
        if frequency != 1:
            continue
        positions = tuple(locate(field, mode) for mode in (current, stream) for field in (label, value))
        if None in positions:
            continue
        a, b, c, d = positions
        before, after = abs(a - b), abs(c - d)
        if before <= 1 and after > 2:
            results.append(("row separated", label, value, before, after))
        elif after <= 1 and before > 2:
            results.append(("row closer", label, value, before, after))
        else:
            results.append(("row traceable", label, value, before, after))
    return results


def location_flags(visual_lines, current, stream):
    """Detect displaced isolated captions and footer labels whose text is unique."""
    marks = {line.strip(): "caption displaced" for line in visual_lines
             if CAPTION.match(line.strip()) and 3 <= len(folded(line).split()) <= 16}
    for line in visual_lines[-3:]:
        if MARGIN_LABEL.fullmatch(line.strip()) and any(c.isdigit() for c in line):
            marks[line.strip()] = "footer advanced"

    for text, kind in marks.items():
        name = folded(text)
        a = locate(name, current, exact=True)
        b = locate(name, stream, exact=True)
        if a is None or b is None:
            continue
        a_fraction = a / max(1, len(current) - 1)
        b_fraction = b / max(1, len(stream) - 1)
        if kind == "footer advanced" and a_fraction >= .75 and b_fraction <= .25:
            yield kind, name, "", a + 1, b + 1
        elif kind == "caption displaced" and abs(a_fraction - b_fraction) >= .45:
            yield kind, name, "", a + 1, b + 1


def word_differences(current, stream):
    left = Counter(WORD.findall(normalize_anchor(current).casefold()))
    right = Counter(WORD.findall(normalize_anchor(stream).casefold()))
    return left.total(), (left - right).total(), (right - left).total()


def number_differences(current, stream):
    def histogram(text):
        return Counter(NUMBER.findall(re.sub(r"(\d),(\d{3})", r"\1\2", text)))

    left, right = histogram(current), histogram(stream)
    return (left - right).total(), (right - left).total()


def measurements(kit, stream_dir, layout_dir, column_dir, comparison_dir, output):
    output.mkdir(parents=True, exist_ok=True)
    splices = {(row["source"], int(row["page"])): row
               for row in read_tsv(column_dir / "column-order-pages.tsv")}
    anchors = defaultdict(list)
    for row in read_tsv(comparison_dir / "anchors.tsv"):
        anchors[row["source"]].append(row)

    with ((output / "stream-pages.tsv").open("w", encoding="utf-8", newline="") as page_file,
          (output / "stream-documents.tsv").open("w", encoding="utf-8", newline="") as doc_file,
          (output / "stream-structure.tsv").open("w", encoding="utf-8", newline="") as structure_file):
        pages_out = csv.writer(page_file, delimiter="\t")
        docs_out = csv.writer(doc_file, delimiter="\t")
        structure_out = csv.writer(structure_file, delimiter="\t")
        pages_out.writerow([
            "source", "page", "true_splice", "stream_splice", "words_true", "words_missing",
            "words_extra", "numbers_missing", "numbers_extra", "row_pairs", "row_separated",
            "row_closer", "footers_advanced", "captions_displaced",
        ])
        docs_out.writerow([
            "source", "pages", "true_splice", "stream_splice", "words_true", "words_missing",
            "words_extra", "numbers_missing", "numbers_extra", "row_pairs", "row_separated",
            "row_closer", "footers_advanced", "captions_displaced", "anchors_current",
            "anchors_stream", "anchors_recovered", "anchors_lost",
        ])
        structure_out.writerow([
            "source", "page", "kind", "label", "value", "true_line_or_distance", "stream_line_or_distance",
        ])
        for pdf in pdfs_under(kit / "docs"):
            source = pdf.name
            name = source + ".txt"
            current = read_pages(kit / ".textcache-pdfbox" / name)
            stream = read_pages(stream_dir / name)
            visual = read_pages(layout_dir / name, strict=False)
            if len(current) != len(stream) or len(visual) < len(current):
                raise ValueError(f"Page count mismatch in {source}")
            rollup = Counter()
            for page, (before, after) in enumerate(zip(current, stream), 1):
                score = splices[(source, page)]
                words = word_differences(before, after)
                numbers = number_differences(before, after)
                flags = []
                if before != after:
                    layout = [line.expandtabs(8).rstrip() for line in visual[page - 1].split("\n") if line.strip()]
                    true_lines, stream_lines = (
                        list(map(folded, nonblank_lines(text))) for text in (before, after)
                    )
                    flags = relation_flags(layout, true_lines, stream_lines)
                    flags.extend(location_flags(layout, true_lines, stream_lines))
                kinds = Counter(flag[0] for flag in flags)
                row_pairs = sum(kinds[kind] for kind in ("row traceable", "row separated", "row closer"))
                values = (
                    int(score["true_flagged"]), int(score["false_flagged"]), *words, *numbers,
                    row_pairs, kinds["row separated"], kinds["row closer"],
                    kinds["footer advanced"], kinds["caption displaced"],
                )
                rollup.update(dict(enumerate(values)))
                pages_out.writerow([source, page, *values])
                for kind, *detail in flags:
                    if kind != "row traceable":
                        structure_out.writerow([source, page, kind, *detail])
            file_anchors = anchors[source]
            docs_out.writerow([
                source, len(current), *(rollup[index] for index in range(12)),
                sum(bool(row["current_pages"]) for row in file_anchors),
                sum(bool(row["stream_pages"]) for row in file_anchors),
                ",".join(row["id"] for row in file_anchors if not row["current_pages"] and row["stream_pages"]),
                ",".join(row["id"] for row in file_anchors if row["current_pages"] and not row["stream_pages"]),
            ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--stream", required=True, type=Path)
    parser.add_argument("--layout", required=True, type=Path)
    parser.add_argument("--column-audit", required=True, type=Path)
    parser.add_argument("--comparison", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    measurements(args.kit, args.stream, args.layout, args.column_audit, args.comparison, args.output)


if __name__ == "__main__":
    main()
