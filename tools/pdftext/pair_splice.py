"""Screen PDF extraction for cross-column numeric proximity to safety subjects."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import astuple, dataclass, fields
from pathlib import Path
import re

from audit import read_pages
from column_audit import prepare, split_at
from extract import DEFAULT_KIT


MODEL_SPACES = re.compile(r"[\ufffd\u00a0\u2000-\u200b\u202f]")
SUBJECT = re.compile(
    r"(?<!\w)(?:airway(?: obstruction)?|anaphylaxis|asphyxia|blood loss|burns?|"
    r"cardiac arrest|carbon monoxide|chlorine|cold injury|concussion|dehydration|"
    r"drowning|electrical shock|electrocution|exposure|flood(?:water|ing)?|food storage|"
    r"frostbite|generator|heat (?:exhaustion|illness|injury|stress|stroke)|hemorrhage|"
    r"hiking|hypothermia|lightning|oxygen|pressure cann(?:er|ing)|radiation|resuscitation|"
    r"sepsis|smoke|snakebite|tourniquet|water (?:disinfection|purification|treatment)|wildfire)(?!\w)",
    re.IGNORECASE,
)
UNIT_TYPES = {
    "dose": r"(?:mg|mcg|[µμ]g|mL)(?:[ \t]*/[ \t]*(?:kg|l|mL|min|hr))?",
    "temperature": r"(?:°[ \t]*[FC]|degrees?[ \t]*(?:[FC]|Fahrenheit|Celsius)|[ \t]*℉|[ \t]*℃)",
    "pressure": r"(?:PSI|kPa|mm[ \t]*Hg|cm[ \t]*H2O|millibars?|bars?)",
    "duration": r"(?:seconds?|minutes?|hours?|days?|secs?|mins?|hrs?)",
}
NUMBER = r"[−+-]?\d+(?:[.,]\d+)*(?:[ 	]*[/⁄][ 	]*\d+)?"
QUANTITY = re.compile(
    rf"(?<![\w.,/⁄])(?<![/⁄][ 	]){NUMBER}(?:[ \t]*(?:[-–—]|to)[ \t]*{NUMBER})?[ \t]*"
    r"(?:" + "|".join(f"(?P<{kind}>{units})" for kind, units in UNIT_TYPES.items()) + r")(?![\w/])",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Target:
    kind: str
    text: str
    line: int
    side: int | None = None

    @property
    def key(self):
        folded = self.text.casefold()
        return self.kind, re.sub(r"\s+", "" if self.kind != "subject" else " ", folded)


@dataclass(frozen=True)
class Candidate:
    source: str
    page: int
    kind: str
    subject: str
    numeric_unit: str
    subject_side: str
    number_side: str
    layout_subject_line: int
    layout_number_line: int
    true_subject_line: int
    true_number_line: int
    true_distance: int
    stream_subject_line: int
    stream_number_line: int
    stream_distance: int
    layout_subject: str
    layout_number: str
    true_subject: str
    true_number: str
    stream_subject: str
    stream_number: str


def find_targets(line, number, side=None):
    line = re.sub(r"[ 	]+", " ", MODEL_SPACES.sub(" ", line))
    for match in SUBJECT.finditer(line):
        yield Target("subject", match.group(), number, side)
    for match in QUANTITY.finditer(line):
        yield Target(match.lastgroup, match.group(), number, side)


def unique_targets(lines):
    """Key unambiguous phrases to the one extracted line that contains them."""
    found = defaultdict(list)
    for number, line in enumerate(lines, 1):
        for target in find_targets(line, number):
            found[target.key].append(target)
    return {key: targets[0] for key, targets in found.items() if len(targets) == 1}


def screen_page(source, page, visual, current, stream):
    """Find uniquely traceable pairs whose distance crosses PAIR's window."""
    layout = prepare(visual)
    if not layout:
        return []
    lines = [line.expandtabs(8).rstrip() for line in visual.splitlines()]
    fragments = [split_at(line, layout.gutter) for line in lines]
    owned = {(row + 1, side) for row, side in layout.anchors.values()}
    visual_unique = unique_targets(lines)
    source_targets = [
        target
        for number, row in enumerate(fragments, 1)
        for side, fragment in enumerate(row)
        if (number, side) in owned
        for target in find_targets(fragment, number, side)
        if target.key in visual_unique and visual_unique[target.key].line == number
    ]
    true_lines, stream_lines = current.split("\n"), stream.split("\n")
    true_unique = unique_targets(true_lines)
    stream_unique = unique_targets(stream_lines)
    traceable = [
        target for target in source_targets if target.key in true_unique and target.key in stream_unique
    ]
    subjects = [target for target in traceable if target.kind == "subject"]
    quantities = [target for target in traceable if target.kind != "subject"]
    candidates = []
    for subject in subjects:
        for amount in quantities:
            t_subject, t_amount = true_unique[subject.key].line, true_unique[amount.key].line
            s_subject, s_amount = stream_unique[subject.key].line, stream_unique[amount.key].line
            true_distance = abs(t_subject - t_amount)
            stream_distance = abs(s_subject - s_amount)
            if subject.side == amount.side or true_distance > 2 or stream_distance <= 2:
                continue
            candidates.append(Candidate(
                source, page, amount.kind, subject.text, amount.text,
                ("left", "right")[subject.side], ("left", "right")[amount.side],
                subject.line, amount.line, t_subject, t_amount, true_distance,
                s_subject, s_amount, stream_distance,
                fragments[subject.line - 1][subject.side], fragments[amount.line - 1][amount.side],
                true_lines[t_subject - 1], true_lines[t_amount - 1],
                stream_lines[s_subject - 1], stream_lines[s_amount - 1],
            ))
    return candidates


def scan(kit, page_audit, layout_dir, stream_dir):
    flagged = defaultdict(list)
    with page_audit.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["true_flagged"] == "1":
                flagged[row["source"]].append(int(row["page"]))
    candidates = []
    for source, pages in flagged.items():
        name = source + ".txt"
        visual = read_pages(layout_dir / name, strict=False)
        current = read_pages(kit / ".textcache-pdfbox" / name)
        stream = read_pages(stream_dir / name)
        for page in pages:
            candidates.extend(screen_page(source, page, visual[page - 1], current[page - 1], stream[page - 1]))
    order = tuple(UNIT_TYPES)
    return sum(map(len, flagged.values())), sorted(
        candidates, key=lambda item: (order.index(item.kind), item.true_distance,
                                      -item.stream_distance, item.source, item.page),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--page-audit", type=Path, required=True)
    parser.add_argument("--layout-dir", type=Path, required=True)
    parser.add_argument("--stream-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    page_count, candidates = scan(args.kit, args.page_audit, args.layout_dir, args.stream_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow([field.name for field in fields(Candidate)])
        writer.writerows(astuple(candidate) for candidate in candidates)
    print(f"Screened {page_count} flagged pages. Found {len(candidates)} candidate pairs.")
    print(dict(Counter(candidate.kind for candidate in candidates)))


if __name__ == "__main__":
    main()
