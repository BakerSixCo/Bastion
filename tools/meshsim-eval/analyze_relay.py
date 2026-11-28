"""Summarize matched simulated radio trials for a future cluster relay."""

import argparse
import json
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

from analyze import EVIDENCE, PRESETS, Point, Totals, percentile, rate, wilson_95
from analyze_mitigate import percent, seconds, write_csv

FIRST_SEED = 24000
WINDOW_MS = 120_000
HOPS = range(3, 9)
ROUTER_COUNTS = (0, 1, 2)
LIMITS = (3, 7)
EXTRA_CLIENTS = 6
LAYOUTS = {"single120": ((120,), 0), "card4": ((200,) * 4, 4)}
METRICS = (
    "mean_answer_airtime_ms", "mean_answer_origin_airtime_ms", "mean_total_airtime_ms",
    "mean_channel_utilization", "mean_collision_rx_events",
)


class Scenario(NamedTuple):
    preset: str
    layout: str
    baseline_hops: int
    router_count: int
    hop_limit: int

    def point(self):
        sizes, gap_s = LAYOUTS[self.layout]
        nodes = self.baseline_hops + 1 + EXTRA_CLIENTS + self.router_count
        return Point(self.preset, nodes, self.baseline_hops, self.hop_limit, gap_s, len(sizes))

    def topology(self):
        return self.preset, self.baseline_hops, self.router_count


def grid():
    return list(Scenario(*values) for values in product(PRESETS, LAYOUTS, HOPS, ROUTER_COUNTS, LIMITS))


@dataclass
class Cell:
    direction_hops: tuple[int, int] | None = None
    totals: Totals = field(default_factory=Totals)

    def add(self, scenario, row):
        point = scenario.point()
        actual = Point(*(row[name] for name in Point._fields))
        if any(type(value) is not int for value in actual[1:]) or actual != point:
            raise ValueError(f"Unexpected point {actual} for {scenario}")
        if row["evidence"] != EVIDENCE or row["calibration"] != "unit-fixes" or row["window_ms"] != WINDOW_MS:
            raise ValueError("Unexpected evidence, calibration, or observation window")
        if row["candidate"] != scenario.layout:
            raise ValueError("Candidate and layout must match")
        sizes = row["frame_sizes"]
        if not isinstance(sizes, list) or any(type(size) is not int for size in sizes):
            raise ValueError("Frame sizes must be an ordered list of integer byte counts")
        if tuple(sizes) != LAYOUTS[scenario.layout][0]:
            raise ValueError("Frame sizes do not match the layout")
        directions = row["query_hops"], row["answer_hops"]
        if any(type(hops) is not int or not 1 <= hops <= scenario.baseline_hops for hops in directions):
            raise ValueError("Directional physical-link count is outside the topology")
        if type(row["effective_hops"]) is not int or row["effective_hops"] != max(directions):
            raise ValueError("Effective physical links must match the larger directional count")
        if self.direction_hops is not None and directions != self.direction_hops:
            raise ValueError("Physical-link counts changed within a topology")

        self.totals.add(point, row)
        arrivals = row["arrivals_ms"]
        query_time = row["ask_to_responder_ms"]
        if any(value is not None and value > WINDOW_MS for value in (query_time, *arrivals)):
            raise ValueError("Arrival exceeds the observation window")
        received = sum(value is not None for value in arrivals)
        offered = row["parts_offered"]
        if type(offered) is not int or not received <= offered <= point.parts:
            raise ValueError("Offered parts must contain all received parts")
        if (offered and not row["query_delivered"]) or row["echo_timeouts"] != 0:
            raise ValueError("Unexpected response without a query or an echo timeout")
        self.direction_hops = directions


def read_cells(sources, repetitions):
    cells = {scenario: Cell() for scenario in grid()}
    seeds = set(range(FIRST_SEED, FIRST_SEED + repetitions))
    for source in sources:
        with source.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    row = json.loads(line)
                    scenario = Scenario(*(row[name] for name in Scenario._fields))
                    if any(type(value) is not int for value in scenario[2:]) or scenario not in cells:
                        raise ValueError(f"Unexpected relay scenario {scenario}")
                    if type(row["seed"]) is not int or row["seed"] not in seeds:
                        raise ValueError(f"Seed outside the matched range: {row['seed']}")
                    cells[scenario].add(scenario, row)
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"{source}:{line_number}: {exc}") from exc
    missing = [scenario for scenario, cell in cells.items() if cell.totals.seeds != seeds]
    if missing:
        raise ValueError(f"{len(missing)} points have missing seeds. First points: {missing[:4]}")

    distances = {}
    for scenario, cell in cells.items():
        topology = scenario.topology()
        if distances.setdefault(topology, cell.direction_hops) != cell.direction_hops:
            raise ValueError(f"Effective physical-link count changed with layout or hop limit for {topology}")
    return cells


def summarize_points(cells):
    summaries = {}
    for scenario, cell in cells.items():
        query_hops, answer_hops = cell.direction_hops
        effective_hops = max(query_hops, answer_hops)
        row = {
            "layout": scenario.layout,
            "calibration": "unit-fixes",
            "window_ms": WINDOW_MS,
            "baseline_hops": scenario.baseline_hops,
            "router_count": scenario.router_count,
            "query_hops": query_hops,
            "answer_hops": answer_hops,
            "effective_hops": effective_hops,
            "within_hop_budget": effective_hops <= scenario.hop_limit + 1,
            **cell.totals.summarize(scenario.point()),
        }
        for event, count in (("query", "queries_delivered"), ("complete", "complete")):
            lo, hi = wilson_95(row[count], row["runs"])
            row[f"p_{event}_wilson_95_low"] = lo
            row[f"p_{event}_wilson_95_high"] = hi
        if scenario.layout == "single120":
            row["p_incomplete_wilson_95_low"] = 0.0
            row["p_incomplete_wilson_95_high"] = 0.0
        summaries[scenario] = row

    for scenario, row in summaries.items():
        for label, limit in (("default", 3), ("same_limit", scenario.hop_limit)):
            baseline = summaries[scenario._replace(router_count=0, hop_limit=limit)]
            for metric in ("p_query", "p_complete", "p_incomplete"):
                row[f"{metric}_delta_vs_no_router_{label}"] = row[metric] - baseline[metric]
    return summaries


def summarize_strategies(cells, points_by_scenario):
    rows = []
    for preset, layout, routers, limit in product(PRESETS, LAYOUTS, ROUTER_COUNTS, LIMITS):
        scenarios = [Scenario(preset, layout, hops, routers, limit) for hops in HOPS]
        selected = [points_by_scenario[scenario] for scenario in scenarios]
        n = sum(row["runs"] for row in selected)
        query = sum(row["queries_delivered"] for row in selected)
        distances = [row["effective_hops"] for row in selected]
        row = {
            "evidence": EVIDENCE,
            "preset": preset,
            "layout": layout,
            "router_count": routers,
            "hop_limit": limit,
            "calibration": "unit-fixes",
            "window_ms": WINDOW_MS,
            "cells": len(scenarios),
            "cells_within_hop_budget": sum(point["within_hop_budget"] for point in selected),
            "runs": n,
            "queries_delivered": query,
            "p_query": rate(query, n),
            "min_effective_hops": min(distances),
            "max_effective_hops": max(distances),
        }
        for event in ("complete", "incomplete", "none"):
            row[event] = sum(point[event] for point in selected)
            row[f"p_{event}"] = rate(row[event], n)
        row["p_complete_given_query"] = rate(row["complete"], query)
        row["p_incomplete_given_query"] = rate(row["incomplete"], query)
        row["p_incomplete_given_any"] = rate(row["incomplete"], n - row["none"])
        arrivals = [when for scenario in scenarios for when in cells[scenario].totals.completed_ms]
        row["pooled_complete_median_ms"] = percentile(arrivals, 0.5)
        row["pooled_complete_p95_ms"] = percentile(arrivals, 0.95)
        for metric in METRICS:
            row[metric] = fmean(point[metric] for point in selected)
        rows.append(row)
    return rows


def strategy_cell(row):
    complete = percent(row["p_complete"])
    if row["layout"] == "card4":
        complete += f"/{percent(row['p_incomplete'])}"
    wait = f"{seconds(row['median_complete_ms'])}/{seconds(row['p95_complete_ms'])}"
    return f"{row['effective_hops']} · {complete} · {wait}"


def selected_tables(points_by_scenario):
    sections = [
        "## Cluster relay and hop-limit comparison · simulated radio",
        "Each cell starts with the larger of the two directional shortest paths, in physical links. "
        "Single-frame cells show complete rate. Four-frame cells show complete/partial rates. "
        "The final pair is median/p95 seconds to a complete reply among completed attempts. "
        "Complete and partial rates use all asks. Full results include query delivery, "
        "zero-part rates, airtime, and the raised-limit router cases.",
    ]
    shown = ((0, 3), (0, 7), (1, 3), (2, 3))
    for layout, preset in product(LAYOUTS, PRESETS):
        title = "One 120-byte frame" if layout == "single120" else "Four 200-byte frames"
        lines = [
            f"### {preset} · {title} · simulated radio",
            "",
            "| Original links | No router, limit 3 | No router, limit 7 | One router, limit 3 | "
            "Two routers, limit 3 |",
            "| ---: | ---: | ---: | ---: | ---: |",
        ]
        for baseline in HOPS:
            cells = [strategy_cell(points_by_scenario[Scenario(preset, layout, baseline, routers, limit)])
                     for routers, limit in shown]
            lines.append(f"| {baseline} | {' | '.join(cells)} |")
        sections.append("\n".join(lines))
    return "\n\n".join(sections) + "\n"


def write_outputs(cells, destination):
    point_rows = summarize_points(cells)
    destination.mkdir(parents=True, exist_ok=True)
    write_csv(destination / "points.csv", list(point_rows.values()))
    write_csv(destination / "strategies.csv", summarize_strategies(cells, point_rows))
    (destination / "tables.md").write_text(selected_tables(point_rows), encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+", help="One or more trial JSONL files")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=32, help="Matched seed count per point")
    args = parser.parse_args()
    if args.repetitions < 1:
        parser.error("--repetitions must be positive")
    try:
        write_outputs(read_cells(args.sources, args.repetitions), args.output_dir)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
