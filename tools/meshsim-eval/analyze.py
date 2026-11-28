"""Summarize the seeded Meshtasticator sweep using only Python's standard library."""

import argparse
import csv
import json
import math
import statistics
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from typing import NamedTuple

EVIDENCE = "simulated radio"
PRESETS = ("LongFast", "MediumFast")
NODE_COUNTS = (5, 10, 20, 30)
HOPS = range(1, 7)
GAPS_SECONDS = (2, 4, 8)
PART_COUNTS = range(1, 5)
DEFAULT_HOP_LIMIT = 3


class Point(NamedTuple):
    preset: str
    nodes: int
    hops: int
    hop_limit: int
    gap_s: int
    parts: int


MEAN_FIELDS = {
    "utilization": "mean_channel_utilization",
    "airtime_ms": "mean_total_airtime_ms",
    "answer_airtime_ms": "mean_answer_airtime_ms",
    "answer_origin_airtime_ms": "mean_answer_origin_airtime_ms",
    "collisions": "mean_collision_rx_events",
    "sensed": "mean_sensed_rx_events",
    "offered_chat": "mean_offered_chat",
}


def expected_points():
    points = set()
    for preset, nodes, hops, gap, parts in product(
        PRESETS, NODE_COUNTS, HOPS, GAPS_SECONDS, PART_COUNTS
    ):
        if nodes >= hops + 1:
            points.add(Point(preset, nodes, hops, DEFAULT_HOP_LIMIT, gap, parts))
            if hops > DEFAULT_HOP_LIMIT + 1:
                points.add(Point(preset, nodes, hops, hops - 1, gap, parts))
    return points


def rate(numerator, denominator):
    return numerator / denominator if denominator else None


def percentile(samples, fraction):
    if not samples:
        return None
    ordered = sorted(samples)
    index = fraction * (len(ordered) - 1)
    low = math.floor(index)
    high = math.ceil(index)
    return ordered[low] + (index - low) * (ordered[high] - ordered[low])


def wilson_95(events, runs):
    if not runs:
        return None, None
    z = 1.959963984540054
    p = events / runs
    denominator = 1 + z**2 / runs
    midpoint = (p + z**2 / (2 * runs)) / denominator
    radius = z * math.sqrt(p * (1 - p) / runs + z**2 / (4 * runs**2)) / denominator
    return max(0.0, midpoint - radius), min(1.0, midpoint + radius)


def is_nonnegative_number(value):
    return (
        type(value) in (int, float)
        and math.isfinite(value)
        and value >= 0
    )


@dataclass
class Totals:
    seeds: set = field(default_factory=set)
    query_times_ms: list = field(default_factory=list)
    last_any_ms: list = field(default_factory=list)
    completed_ms: list = field(default_factory=list)
    per_part: list = field(default_factory=lambda: [0] * max(PART_COUNTS))
    with_two_parts: int = 0
    reordered: int = 0
    sums: dict = field(default_factory=lambda: dict.fromkeys(MEAN_FIELDS, 0))

    def add(self, point, row):
        seed = row["seed"]
        if type(seed) is not int or seed in self.seeds:
            raise ValueError(f"Invalid or repeated seed {seed!r} for {point}")

        query_delivered = row["query_delivered"]
        query_time = row["ask_to_responder_ms"]
        if type(query_delivered) is not bool:
            raise ValueError("query_delivered must be boolean")
        if query_delivered:
            if not is_nonnegative_number(query_time):
                raise ValueError("Delivered query requires its arrival time in ms")
        elif query_time is not None:
            raise ValueError("Undelivered query has an arrival time")

        arrivals = row["arrivals_ms"]
        if not isinstance(arrivals, list) or len(arrivals) != point.parts:
            raise ValueError(f"Expected {point.parts} part arrival slots")
        received = []
        for arrival in arrivals:
            if arrival is not None:
                if (
                    not query_delivered
                    or not is_nonnegative_number(arrival)
                    or arrival < query_time
                ):
                    raise ValueError("Part arrival requires a delivered query and a valid time")
                received.append(arrival)

        for name in MEAN_FIELDS:
            if not is_nonnegative_number(row[name]):
                raise ValueError(f"{name} must be a finite, nonnegative number")
        if row["utilization"] > 1:
            raise ValueError("utilization must be a fraction between 0 and 1")
        if not row["answer_origin_airtime_ms"] <= row["answer_airtime_ms"] <= row["airtime_ms"]:
            raise ValueError("Answer origin, answer mesh and total airtime must be nested")
        if any(type(row[name]) is not int for name in ("collisions", "sensed", "offered_chat")):
            raise ValueError("Reception and chat counts must be integers")
        if row["collisions"] > row["sensed"]:
            raise ValueError("Collided receptions cannot exceed sensed receptions")

        self.seeds.add(seed)
        if query_delivered:
            self.query_times_ms.append(query_time)
        for part, arrival in enumerate(arrivals):
            self.per_part[part] += arrival is not None
        if received:
            self.last_any_ms.append(max(received))
        if len(received) == point.parts:
            self.completed_ms.append(max(received))
        if len(received) >= 2:
            self.with_two_parts += 1
            self.reordered += any(a > b for a, b in zip(received, received[1:]))
        for name in MEAN_FIELDS:
            self.sums[name] += row[name]

    def summarize(self, point):
        runs = len(self.seeds)
        query = len(self.query_times_ms)
        complete = len(self.completed_ms)
        any_received = len(self.last_any_ms)
        incomplete = any_received - complete
        low, high = wilson_95(incomplete, runs)
        row = {
            "evidence": EVIDENCE,
            **point._asdict(),
            "runs": runs,
            "queries_delivered": query,
            "none": runs - any_received,
            "incomplete": incomplete,
            "complete": complete,
            "at_least_two_received": self.with_two_parts,
            "out_of_order": self.reordered,
            "p_query": rate(query, runs),
            "p_none": rate(runs - any_received, runs),
            "p_incomplete": rate(incomplete, runs),
            "p_incomplete_wilson_95_low": low,
            "p_incomplete_wilson_95_high": high,
            "p_complete": rate(complete, runs),
            "p_any_missing": rate(runs - complete, runs),
            "p_incomplete_given_query": rate(incomplete, query),
            "p_incomplete_given_any": rate(incomplete, any_received),
            "p_complete_given_query": rate(complete, query),
            "p_out_of_order": rate(self.reordered, runs),
            "p_out_of_order_given_two_or_more": rate(self.reordered, self.with_two_parts),
        }
        for part in PART_COUNTS:
            row[f"received_part_{part}"] = self.per_part[part - 1] if part <= point.parts else None
            row[f"p_part_{part}"] = (
                rate(self.per_part[part - 1], runs) if part <= point.parts else None
            )
        for label, samples in (
            ("query", self.query_times_ms),
            ("last_any", self.last_any_ms),
            ("complete", self.completed_ms),
        ):
            row[f"median_{label}_ms"] = percentile(samples, 0.5)
            row[f"p95_{label}_ms"] = percentile(samples, 0.95)
        for source, target in MEAN_FIELDS.items():
            row[target] = rate(self.sums[source], runs)
        row["collision_fraction_of_sensed"] = rate(self.sums["collisions"], self.sums["sensed"])
        return row


def summarize(first_source, min_runs, *other_sources):
    expected = expected_points()
    groups = {}
    for source in (first_source, *other_sources):
        with source.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    row = json.loads(line)
                    point = Point(*(row[name] for name in Point._fields))
                    if any(type(value) is not int for value in point[1:]) or point not in expected:
                        raise ValueError(f"Unexpected scenario point {point}")
                    if point not in groups:
                        groups[point] = Totals()
                    groups[point].add(point, row)
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"{source}:{line_number}: {exc}") from exc

    insufficient = {
        point: len(groups[point].seeds) if point in groups else 0
        for point in sorted(expected)
        if point not in groups or len(groups[point].seeds) < min_runs
    }
    if insufficient:
        examples = list(insufficient.items())[:3]
        raise ValueError(
            f"{len(insufficient)} points had fewer than {min_runs} distinct runs. "
            f"First points and counts: {examples}"
        )
    return {point: groups[point].summarize(point) for point in sorted(groups)}


def as_percent(probability):
    return "N/A" if probability is None else f"{probability:.1%}"


def baseline_table(summaries, preset, extended=False):
    policy = "Extended hop limit" if extended else "Default hop limit 3"
    lines = [
        f"### {preset} · {policy} · simulated radio",
        "",
        "| Physical links | Hop limit | 5 nodes | 10 nodes | 20 nodes | 30 nodes |",
        "| ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for hops in HOPS:
        if extended and hops <= DEFAULT_HOP_LIMIT + 1:
            continue
        limit = hops - 1 if extended else DEFAULT_HOP_LIMIT
        cells = []
        for nodes in NODE_COUNTS:
            row = summaries.get(Point(preset, nodes, hops, limit, 4, 4))
            if row is None:
                cells.append("N/A")
            else:
                cells.append(" / ".join(
                    as_percent(row[key]) for key in ("p_incomplete", "p_complete", "p_none")
                ))
        lines.append(f"| {hops} | {limit} | {' | '.join(cells)} |")
    return "\n".join(lines)


def parts_gap_table(summaries):
    lines = [
        "### Parts and gap comparison · simulated radio",
        "",
        "Means across the 16 scenario points per row (four node counts × physical links 1–4).",
        "Each scenario point has equal weight. These rows use hop limit 3.",
        "",
        "| Preset | Parts | Gap (s) | Incomplete | Complete | None |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for preset, parts, gap in product(PRESETS, PART_COUNTS, GAPS_SECONDS):
        rows = [
            summaries[Point(preset, nodes, hops, DEFAULT_HOP_LIMIT, gap, parts)]
            for nodes, hops in product(NODE_COUNTS, range(1, DEFAULT_HOP_LIMIT + 2))
        ]
        shares = [
            as_percent(statistics.fmean(row[key] for row in rows))
            for key in ("p_incomplete", "p_complete", "p_none")
        ]
        lines.append(f"| {preset} | {parts} | {gap} | {' | '.join(shares)} |")
    return "\n".join(lines)


def write_outputs(summaries, csv_path, markdown_path):
    rows = list(summaries.values())
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: f"{value:.9g}" if isinstance(value, float) else value
                for key, value in row.items()
            })
    sections = [
        "## Four 200-byte parts, 4 s gap · simulated radio",
        "Each cell lists **incomplete / complete / none** as shares of all simulated ask attempts. "
        "N/A indicates that five total nodes cannot form a simple path of five or six links.",
    ]
    sections.extend(
        baseline_table(summaries, preset, extended)
        for extended, preset in product((False, True), PRESETS)
    )
    sections.append(parts_gap_table(summaries))
    markdown_path.write_text("\n\n".join(sections) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+", help="JSONL files with one row per seeded run")
    parser.add_argument("--csv", type=Path, required=True, help="Complete point summary CSV")
    parser.add_argument("--markdown", type=Path, required=True, help="Headline and comparison tables")
    parser.add_argument("--min-runs", type=int, default=200, help="Minimum distinct seeds per point")
    args = parser.parse_args()
    if args.min_runs < 1:
        parser.error("--min-runs must be positive")
    try:
        write_outputs(summarize(args.sources[0], args.min_runs, *args.sources[1:]), args.csv, args.markdown)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
