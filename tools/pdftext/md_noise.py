"""Measure lexical Markdown noise in the same body spans as the kit's FTS index."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import re

from audit import SIMPLE_TOKEN
from extract import DEFAULT_KIT
from import_audit import eligible_paths
from md_chunker import _utf16_units, chunk_bodies, trim, utf16_length


CATEGORIES = (
    "bold", "link", "autolink", "url", "table_pipe", "heading_hash", "html", "source_header",
)
BOLD = re.compile(r"(?<![\\*])\*\*(?!\*)")
LINK = re.compile(r"!?\[(?P<label>[^\]\r\n]+)\]\([^()\r\n]*(?:\([^()\r\n]*\)[^()\r\n]*)*\)")
AUTOLINK = re.compile(r"<https?://[^\s<>]+>", re.I)
URL = re.compile(r"""https?://[^\s<>|"`]+""", re.I)
HTML = re.compile(
    r"<!--[\s\S]*?-->|</?[A-Za-z][A-Za-z0-9-]*(?:[ \t]+[^<>\r\n]*)?/?>"
    r"|&(?:#[0-9]+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]{1,31});"
)
SOURCE = re.compile(
    r"^[ \t]*(?:\*\*)?(?:source(?: (?:page|url|(?:html|inventory) sha-256))?"
    r"|edition|credit(?: and licen[cs]e)?)(?:\*\*)?[ \t]*:[^\r\n]*",
    re.I | re.M,
)
HASH = re.compile(r"^[ \t]{0,3}(#{1,6})(?=[ \t]+[^ \t\r\n])", re.M)
PIPE = re.compile(r"(?<!\\)\|")
TABLE_SEPARATOR = re.compile(r":?-{3,}:?")


@dataclass(frozen=True)
class Mark:
    kind: str
    pieces: tuple[tuple[int, int], ...]

    @property
    def start(self):
        return self.pieces[0][0]

    @property
    def end(self):
        return self.pieces[-1][1]


def loose_table_rows(lines, positions):
    """Recognize runs of converted table rows that have no Markdown rule."""
    run, previous = [], -2
    for i, (line, pipes) in enumerate(zip(lines, positions)):
        if not line.strip():
            continue
        candidate = (
            len(pipes) >= 2 and not line.lstrip().startswith(("#", "- ", "* ", "> ", "~~~", "`"))
            and all((at == 0 or line[at - 1].isspace()) and
                    (at + 1 == len(line) or line[at + 1].isspace()) for at in pipes)
        )
        if not candidate or i - previous > 2 or (run and len(positions[run[-1]]) != len(pipes)):
            if len(run) >= 3:
                yield from run
            run = []
        if candidate:
            run.append(i)
        previous = i
    if len(run) >= 3:
        yield from run


def table_pipes(text):
    """Find outer-pipe, delimiter-backed, and recurring converted rows."""
    lines = text.splitlines(keepends=True)
    positions = [[match.start() for match in PIPE.finditer(line)] for line in lines]
    table = set()
    for i, (line, pipes) in enumerate(zip(lines, positions)):
        stripped = line.strip()
        if len(pipes) >= 2 and stripped.startswith("|") and positions[i][-1] == len(line.rstrip()) - 1:
            table.add(i)
        if not pipes or i == 0 or not positions[i - 1]:
            continue
        cells = [cell.strip() for cell in PIPE.split(stripped.removeprefix("|").removesuffix("|"))]
        if len(cells) < 2 or not all(TABLE_SEPARATOR.fullmatch(cell) for cell in cells):
            continue
        table.update((i - 1, i))
        for j in range(i + 1, len(lines)):
            if not positions[j]:
                break
            table.add(j)
    table.update(loose_table_rows(lines, positions))
    start = 0
    for i, (line, pipes) in enumerate(zip(lines, positions)):
        if i in table:
            for position in pipes:
                yield start + position, start + position + 1
        start += len(line)


def url_span(match):
    value = match[0].rstrip(".,;:!?")
    for left, right in (("(", ")"), ("[", "]")):
        while value.endswith(right) and value.count(right) > value.count(left):
            value = value[:-1]
    return match.start(), match.start() + len(value)


def marks(text):
    """Return lexical features; overlapping categories describe the same source."""
    result = []
    for kind, pattern in (
        ("bold", BOLD), ("autolink", AUTOLINK), ("url", URL), ("heading_hash", HASH),
        ("html", HTML), ("source_header", SOURCE),
    ):
        for match in pattern.finditer(text):
            if kind == "url":
                parts = (url_span(match),)
            elif kind == "autolink":
                parts = ((match.start(), match.start() + 1), (match.end() - 1, match.end()))
            else:
                parts = (match.span(1 if kind == "heading_hash" else 0),)
            result.append(Mark(kind, parts))
    for match in LINK.finditer(text):
        result.append(Mark("link", (
            (match.start(), match.start("label")),
            (match.end("label"), match.end()),
        )))
    result.extend(Mark("table_pipe", (location,)) for location in table_pipes(text))
    return sorted(result, key=lambda mark: (mark.start, mark.end, mark.kind))


def merge_ranges(ranges):
    combined = []
    for start, end in sorted(ranges):
        if combined and start <= combined[-1][1]:
            combined[-1] = (combined[-1][0], max(end, combined[-1][1]))
        else:
            combined.append((start, end))
    return combined


def token_counts(text, start, end, noise):
    total = affected = region = 0
    for token in SIMPLE_TOKEN.finditer(text, start, end):
        total += 1
        while region < len(noise) and noise[region][1] <= token.start():
            region += 1
        if region < len(noise) and noise[region][0] < token.end():
            affected += 1
    return total, affected


def audit_document(text, name):
    # One Python element per UTF-16 unit makes both source and chunk offsets exact.
    units = _utf16_units(text)
    features = marks(units)
    raw_counts = Counter(mark.kind for mark in features)
    staying, affected = set(), Counter()
    active, cursor = [], 0
    totals = Counter()
    heading_markup_count = Counter()
    chunks = []
    for ordinal, (span, body) in enumerate(chunk_bodies(text)):
        # Kotlin Char.isWhitespace includes several controls that str.lstrip does not mirror.
        start = span.start
        while start < span.end and not trim(units[start]):
            start += 1
        end = start + utf16_length(body)
        # Conventional chunk spans are monotonically ordered and non-overlapping.
        active = [index for index in active if features[index].end > start]
        while cursor < len(features) and features[cursor].start < end:
            if features[cursor].end > start:
                active.append(cursor)
            cursor += 1
        locations, indexed = [], Counter()
        for index in active:
            mark = features[index]
            overlap = [(max(start, a), min(end, b)) for a, b in mark.pieces if a < end and b > start]
            if overlap:
                locations.extend(overlap)
                indexed[mark.kind] += 1
                staying.add(index)
        noise = merge_ranges(locations)
        tokens, noise_tokens = token_counts(units, start, end, noise)
        counts = {
            "chunks": 1,
            "body_utf16": end - start,
            "body_tokens": tokens,
            "noise_utf16": sum(b - a for a, b in noise),
            "noise_overlap_tokens": noise_tokens,
            "noise_chunks": int(bool(indexed)),
            "heading_chunks": int(span.heading is not None),
        }
        heading_marks = Counter(mark.kind for mark in marks(span.heading or ""))
        counts["heading_markup_chunks"] = int(bool(heading_marks))
        affected.update(indexed.keys())
        heading_markup_count.update(heading_marks)
        totals.update(counts)
        if indexed or heading_marks:
            chunks.append({
                "source": name, "ordinal": ordinal, "start_utf16": start, "end_utf16": end,
                **{k: counts[k] for k in ("body_utf16", "body_tokens", "noise_utf16", "noise_overlap_tokens")},
                **{f"body_{k}": indexed[k] for k in CATEGORIES},
                **{f"heading_{k}": heading_marks[k] for k in CATEGORIES},
            })
    totals.update({
        key: 0 for key in (
            "chunks", "body_utf16", "body_tokens", "noise_utf16", "noise_overlap_tokens",
            "noise_chunks", "heading_chunks", "heading_markup_chunks",
        )
    })
    indexed_counts = Counter(features[index].kind for index in staying)
    doc = {
        "source": name, "source_utf16": len(units), **totals,
            **{f"raw_{k}": raw_counts[k] for k in CATEGORIES},
        **{f"body_{k}": indexed_counts[k] for k in CATEGORIES},
        **{f"chunks_{k}": affected[k] for k in CATEGORIES},
        **{f"heading_{k}": heading_markup_count[k] for k in CATEGORIES},
    }
    return doc, chunks


def write_tsv(path, rows):
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    docs_dir = args.kit / "docs"
    paths = [path for path in eligible_paths(docs_dir) if path.suffix.lower() in {".md", ".markdown", ".txt"}]
    if not paths:
        parser.error(f"no Markdown or text inputs in {docs_dir}")
    docs, chunks = [], []
    for path in sorted(paths, key=lambda p: p.relative_to(docs_dir).as_posix().casefold()):
        row, chunk_rows = audit_document(path.read_bytes().decode("utf-8", errors="replace"),
                                         path.relative_to(docs_dir).as_posix())
        docs.append(row)
        chunks.extend(chunk_rows)
    write_tsv(args.output / "md-documents.tsv", docs)
    write_tsv(args.output / "md-chunks.tsv", chunks)
    totals = Counter()
    for row in docs:
        totals.update({k: v for k, v in row.items() if k != "source"})
    summary = {"files": len(docs), **totals}
    (args.output / "md-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Audited {len(docs)} files and {totals['chunks']} chunks.")


if __name__ == "__main__":
    main()
