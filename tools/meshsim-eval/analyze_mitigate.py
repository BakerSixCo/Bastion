"""Rank LongFast reply candidates and verify the matched query ceiling."""

import argparse
import csv
import json
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from statistics import fmean

from analyze import EVIDENCE, NODE_COUNTS, Point, Totals, percentile, rate, wilson_95

FIRST_SEED = 24000
WINDOW_MS = 240000
HOPS = (3, 4)
TARGET = 0.95
CANDIDATES = {
    f"{parts}x200-gap{gap}": ((200,) * parts, gap)
    for parts, gap in product((4, 2), (4, 8, 16, 30, 60))
}
CANDIDATES.update({f"{parts}x200-echo": ((200,) * parts, 0) for parts in (4, 2)})
CANDIDATES.update({f"1x{size}": ((size,), 0) for size in (80, 120, 160, 200)})


def points():
    return {
        (candidate, hops, nodes): Point("LongFast", nodes, hops, 3, gap, len(sizes))
        for candidate, (sizes, gap) in CANDIDATES.items()
        for hops, nodes in product(HOPS, NODE_COUNTS)
    }


@dataclass
class Cell:
    totals: Totals = field(default_factory=Totals)
    queries: dict = field(default_factory=dict)
    parts_offered: int = 0
    echo_timeouts: int = 0

    def add(self, candidate, point, row):
        if row["evidence"] != EVIDENCE or row["window_ms"] != WINDOW_MS:
            raise ValueError("Unexpected evidence label or observation window")
        expected_sizes, _ = CANDIDATES[candidate]
        sizes = row["frame_sizes"]
        if not isinstance(sizes, list) or any(type(size) is not int for size in sizes):
            raise ValueError("Frame sizes must be an ordered list of integer byte counts")
        if tuple(sizes) != expected_sizes:
            raise ValueError(f"Expected frame sizes {expected_sizes} for {candidate}")

        self.totals.add(point, row)
        arrivals = row["arrivals_ms"]
        received = sum(when is not None for when in arrivals)
        query = row["query_delivered"]
        query_time = row["ask_to_responder_ms"]
        if any(when is not None and when > WINDOW_MS for when in (query_time, *arrivals)):
            raise ValueError("Arrival exceeds the observation window")
        offered = row["parts_offered"]
        timeout = row["echo_timeouts"]
        if type(offered) is not int or not received <= offered <= point.parts:
            raise ValueError("Number of parts offered is inconsistent with the receipt count")
        if offered and not query:
            raise ValueError("Parts were offered without a delivered query")
        if type(timeout) is not int or timeout not in (0, 1):
            raise ValueError("Echo timeout count must be zero or one")
        if timeout and (not candidate.endswith("-echo") or offered == 0):
            raise ValueError("Echo timeout requires an echo candidate that offered a part")

        self.parts_offered += offered
        self.echo_timeouts += timeout
        self.queries[row["seed"]] = query, query_time


def validate_query_matching(cells):
    reference = next(iter(CANDIDATES))
    for hops, nodes in product(HOPS, NODE_COUNTS):
        expected = cells[reference, hops, nodes].queries
        for candidate in CANDIDATES:
            actual = cells[candidate, hops, nodes].queries
            if actual != expected:
                seed = next(seed for seed in expected if actual.get(seed) != expected[seed])
                raise ValueError(
                    f"Query timing or delivery changed for {candidate}, {hops} links, "
                    f"{nodes} nodes, seed {seed}: {expected[seed]} versus {actual.get(seed)}"
                )


def read_cells(sources, repetitions):
    expected = points()
    cells = {key: Cell() for key in expected}
    seeds = set(range(FIRST_SEED, FIRST_SEED + repetitions))
    for source in sources:
        with source.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    row = json.loads(line)
                    point = Point(*(row[name] for name in Point._fields))
                    key = (row["candidate"], point.hops, point.nodes)
                    if any(type(value) is not int for value in point[1:]) or expected.get(key) != point:
                        raise ValueError(f"Unexpected candidate or scenario {key}: {point}")
                    if type(row["seed"]) is not int or row["seed"] not in seeds:
                        raise ValueError(f"Seed outside the matched range: {row['seed']}")
                    cells[key].add(key[0], point, row)
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"{source}:{line_number}: {exc}") from exc
    missing = [key for key, cell in cells.items() if cell.totals.seeds != seeds]
    if missing:
        raise ValueError(f"{len(missing)} points have missing seeds. First points: {missing[:4]}")
    validate_query_matching(cells)
    return cells


def summarize_points(cells):
    summaries = {}
    for key, point in points().items():
        candidate = key[0]
        cell = cells[key]
        row = {
            "candidate": candidate,
            "window_ms": WINDOW_MS,
            "frame_sizes": " ".join(map(str, CANDIDATES[candidate][0])),
            **cell.totals.summarize(point),
        }
        for event, count in (("query", "queries_delivered"), ("complete", "complete")):
            lo, hi = wilson_95(row[count], row["runs"])
            row[f"p_{event}_wilson_95_low"] = lo
            row[f"p_{event}_wilson_95_high"] = hi
        row["p_complete_ceiling"] = row["p_query"]
        row["p_complete_shortfall_from_ceiling"] = rate(
            row["queries_delivered"] - row["complete"], row["runs"]
        )
        row["ceiling_meets_target"] = row["p_complete_ceiling"] >= TARGET
        row["complete_meets_target"] = row["p_complete"] >= TARGET
        row["parts_offered"] = cell.parts_offered
        row["mean_parts_offered"] = rate(cell.parts_offered, row["runs"])
        row["echo_timeouts"] = cell.echo_timeouts
        row["p_echo_timeout_given_query"] = rate(cell.echo_timeouts, row["queries_delivered"])
        summaries[key] = row
    return summaries


def summarize_candidates(cells, points_by_key):
    summaries = []
    for candidate in CANDIDATES:
        keys = [(candidate, hops, nodes) for hops, nodes in product(HOPS, NODE_COUNTS)]
        rows = [points_by_key[key] for key in keys]
        counts = {key: sum(row[key] for row in rows)
                  for key in ("runs", "queries_delivered", "complete", "incomplete", "none", "echo_timeouts")}
        finishes_ms = [t for key in keys for t in cells[key].totals.completed_ms]
        worst = min(rows, key=lambda row: row["p_complete"])
        result = {
            "evidence": EVIDENCE,
            "candidate": candidate,
            "window_ms": WINDOW_MS,
            "cells": len(rows),
            **counts,
            "p_query": rate(counts["queries_delivered"], counts["runs"]),
            "p_complete": rate(counts["complete"], counts["runs"]),
            "p_incomplete": rate(counts["incomplete"], counts["runs"]),
            "p_none": rate(counts["none"], counts["runs"]),
            "p_complete_given_query": rate(counts["complete"], counts["queries_delivered"]),
            "worst_cell_p_complete": worst["p_complete"],
            "worst_cell_hops": worst["hops"],
            "worst_cell_nodes": worst["nodes"],
            "cells_complete_meets_target": sum(row["complete_meets_target"] for row in rows),
            "cells_ceiling_meets_target": sum(row["ceiling_meets_target"] for row in rows),
            "pooled_complete_median_ms": percentile(finishes_ms, 0.5),
            "pooled_complete_p95_ms": percentile(finishes_ms, 0.95),
            "p_echo_timeout_given_query": rate(counts["echo_timeouts"], counts["queries_delivered"]),
        }
        for metric in (
            "mean_answer_airtime_ms", "mean_answer_origin_airtime_ms", "mean_total_airtime_ms",
            "mean_channel_utilization", "mean_collision_rx_events", "mean_parts_offered",
        ):
            result[metric] = fmean(row[metric] for row in rows)
        summaries.append(result)
    return summaries


def best_by_cell(points_by_key):
    summaries = []
    for hops, nodes in product(HOPS, NODE_COUNTS):
        rows = [points_by_key[candidate, hops, nodes] for candidate in CANDIDATES]
        best = min(rows, key=lambda row: (
            -row["p_complete"], row["mean_answer_airtime_ms"], row["candidate"]
        ))
        summaries.append({
            "evidence": EVIDENCE,
            "hops": hops,
            "nodes": nodes,
            "runs": best["runs"],
            "candidate": best["candidate"],
            "tied_at_best_completion": sum(row["complete"] == best["complete"] for row in rows),
            **{metric: best[metric] for metric in (
                "p_complete_ceiling", "p_query_wilson_95_low", "p_query_wilson_95_high",
                "p_complete", "p_complete_wilson_95_low", "p_complete_wilson_95_high",
                "p_complete_given_query", "mean_answer_airtime_ms", "median_complete_ms",
                "p95_complete_ms", "ceiling_meets_target", "complete_meets_target",
            )},
        })
    return summaries


def percent(value):
    return "—" if value is None else f"{value:.1%}"


def seconds(milliseconds):
    return "—" if milliseconds is None else f"{milliseconds / 1000:.2f}"


def summary_tables(candidates, best):
    lines = [
        "## Candidate comparison · simulated radio",
        "",
        "Rates use all ask attempts. Mean completion weights the eight equally sized cells equally. "
        "Airtime is per attempt, including zero-answer attempts. Completion time shows the pooled "
        "median/p95 in seconds among complete replies. See the point CSV for cell-specific quantiles.",
        "",
        "| Candidate | Worst complete | Mean complete | Cells ≥95% | Origin/mesh answer airtime (s) | "
        "Complete median/p95 (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in candidates:
        wait = f"{seconds(row['pooled_complete_median_ms'])}/{seconds(row['pooled_complete_p95_ms'])}"
        air = f"{seconds(row['mean_answer_origin_airtime_ms'])}/{seconds(row['mean_answer_airtime_ms'])}"
        lines.append(f"| {row['candidate']} | {percent(row['worst_cell_p_complete'])} | "
                     f"{percent(row['p_complete'])} | {row['cells_complete_meets_target']}/{row['cells']} | "
                     f"{air} | {wait} |")
    lines.extend([
        "",
        "## Query ceilings and best observed completion by cell · simulated radio",
        "",
        "Every candidate used identical query receipt and first arrival time for each matched seed. "
        "The observed query rate therefore bounds observed completion for every tested reply. "
        "Best candidates maximize completion and break ties by lower mean mesh answer airtime, "
        "then candidate ID. Brackets are Wilson 95% intervals.",
        "",
        "| Physical links | Nodes | Query ceiling | Best candidate | Tied | Complete | "
        "Complete median/p95 (s) |",
        "| ---: | ---: | ---: | --- | ---: | ---: | ---: |",
    ])
    for row in best:
        query = (f"{percent(row['p_complete_ceiling'])} [{percent(row['p_query_wilson_95_low'])}, "
                 f"{percent(row['p_query_wilson_95_high'])}]")
        complete = (f"{percent(row['p_complete'])} [{percent(row['p_complete_wilson_95_low'])}, "
                    f"{percent(row['p_complete_wilson_95_high'])}]")
        wait = f"{seconds(row['median_complete_ms'])}/{seconds(row['p95_complete_ms'])}"
        lines.append(f"| {row['hops']} | {row['nodes']} | {query} | {row['candidate']} | "
                     f"{row['tied_at_best_completion']} | {complete} | {wait} |")
    return "\n".join(lines) + "\n"


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: f"{value:.9g}" if isinstance(value, float) else value
                             for name, value in row.items()})


def write_outputs(cells, output):
    point_rows = summarize_points(cells)
    candidate_rows = summarize_candidates(cells, point_rows)
    best_rows = best_by_cell(point_rows)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "points.csv", list(point_rows.values()))
    write_csv(output / "candidates.csv", candidate_rows)
    write_csv(output / "best.csv", best_rows)
    (output / "tables.md").write_text(summary_tables(candidate_rows, best_rows),
                                      encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+", help="One or more trial JSONL files")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=64, help="Matched seed count per point")
    args = parser.parse_args()
    if args.repetitions < 1:
        parser.error("--repetitions must be positive")
    try:
        write_outputs(read_cells(args.sources, args.repetitions), args.output_dir)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
