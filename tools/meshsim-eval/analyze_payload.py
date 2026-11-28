"""Compare synthetic equal-body payload layouts under matched simulated radio trials."""

import argparse
import json
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from statistics import fmean

from analyze import EVIDENCE, NODE_COUNTS, PRESETS, Point, Totals, percentile, rate, wilson_95
from analyze_mitigate import percent, seconds, write_csv
from analyze_validate import bootstrap_interval

FIRST_SEED = 24000
WINDOW_MS = 90_000
PREFIX_BYTES = 13
REFERENCE = "equal-4-cap200"
LAYOUTS = {
    "full-4x200": (200, 200, 200, 200),
    "full-3x230": (230, 230, 230),
    REFERENCE: (200, 200, 200, 90),
    "equal-4-balanced": (173, 173, 172, 172),
    "equal-3-cap226": (226, 226, 226),
    "equal-3-cap230": (230, 230, 218),
}
OUTCOMES = ("complete", "incomplete", "none")
METRICS = (
    "mean_answer_airtime_ms", "mean_answer_origin_airtime_ms", "mean_total_airtime_ms",
    "mean_channel_utilization", "mean_collision_rx_events",
)


def body_bytes(layout):
    return sum(size - PREFIX_BYTES for size in LAYOUTS[layout])


def reconstructed_body_bytes(layout):
    return body_bytes(layout) + len(LAYOUTS[layout]) - 1


def scenarios():
    return [(preset, nodes, links)
            for preset, nodes in product(PRESETS, NODE_COUNTS)
            for links in range(1, min(nodes, 7))]


def points():
    return {
        (layout, preset, nodes, links): Point(preset, nodes, links, max(3, links - 1), 4, len(sizes))
        for layout, sizes in LAYOUTS.items()
        for preset, nodes, links in scenarios()
    }


@dataclass
class Cell:
    totals: Totals = field(default_factory=Totals)
    queries: dict = field(default_factory=dict)
    outcomes: dict = field(default_factory=dict)
    answer_airtimes_ms: dict = field(default_factory=dict)

    def add(self, layout, point, row):
        if (row["evidence"] != EVIDENCE or row["window_ms"] != WINDOW_MS
                or row["calibration"] != "unit-fixes"):
            raise ValueError("Unexpected evidence label, observation window, or calibration")
        if type(row["body_bytes"]) is not int or row["body_bytes"] != body_bytes(layout):
            raise ValueError(f"Unexpected transmitted body length for {layout}")
        reconstructed = row["reconstructed_body_bytes"]
        if type(reconstructed) is not int or reconstructed != reconstructed_body_bytes(layout):
            raise ValueError(f"Unexpected reconstructed body length for {layout}")
        sizes = row["frame_sizes"]
        if not isinstance(sizes, list) or any(type(size) is not int for size in sizes):
            raise ValueError("Frame lengths must be an ordered list of integer byte counts")
        if tuple(sizes) != LAYOUTS[layout]:
            raise ValueError(f"Unexpected frame lengths for {layout}")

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

        seed = row["seed"]
        self.queries[seed] = row["query_delivered"], query_time
        if received == point.parts:
            self.outcomes[seed] = "complete"
        elif received > 0:
            self.outcomes[seed] = "incomplete"
        else:
            self.outcomes[seed] = "none"
        self.answer_airtimes_ms[seed] = row["answer_airtime_ms"]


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
                    key = (row["candidate"], point.preset, point.nodes, point.hops)
                    if any(type(value) is not int for value in point[1:]) or expected.get(key) != point:
                        raise ValueError(f"Unexpected layout or scenario {key}: {point}")
                    if type(row["seed"]) is not int or row["seed"] not in seeds:
                        raise ValueError(f"Seed outside the matched range: {row['seed']}")
                    cells[key].add(key[0], point, row)
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"{source}:{line_number}: {exc}") from exc
    missing = [key for key, cell in cells.items() if cell.totals.seeds != seeds]
    if missing:
        raise ValueError(f"{len(missing)} points have missing seeds. First points: {missing[:4]}")
    for scenario in scenarios():
        expected_queries = cells[(REFERENCE, *scenario)].queries
        for layout in LAYOUTS:
            if cells[(layout, *scenario)].queries != expected_queries:
                raise ValueError(f"Query delivery or timing changed for {layout} in {scenario}")
    return cells


def paired(cells, layout, paths, *, interval=False):
    reference_cells = [cells[(REFERENCE, *scenario)] for scenario in paths]
    current_cells = [cells[(layout, *scenario)] for scenario in paths]
    pairs = list(zip(reference_cells, current_cells))
    seeds = sorted(reference_cells[0].outcomes)
    transitions = [
        [(reference.outcomes[seed], current.outcomes[seed]) for reference, current in pairs]
        for seed in seeds
    ]
    metrics = {}
    for outcome in OUTCOMES:
        gained = [sum(before != outcome and after == outcome for before, after in cluster)
                  for cluster in transitions]
        lost = [sum(before == outcome and after != outcome for before, after in cluster)
                for cluster in transitions]
        deltas = [(gain - loss) / len(paths) for gain, loss in zip(gained, lost)]
        metrics[f"{outcome}_gain"] = sum(gained)
        metrics[f"{outcome}_loss"] = sum(lost)
        metrics[f"{outcome}_delta"] = fmean(deltas)
        if interval:
            low, high = bootstrap_interval(deltas)
            metrics[f"{outcome}_delta_cluster_95_low"] = low
            metrics[f"{outcome}_delta_cluster_95_high"] = high
    metrics["mean_answer_airtime_ms_delta"] = fmean(
        current.answer_airtimes_ms[seed] - reference.answer_airtimes_ms[seed]
        for reference, current in pairs for seed in seeds
    )
    metrics["paired_attempts"] = len(paths) * len(seeds)
    if reconstructed_body_bytes(layout) != reconstructed_body_bytes(REFERENCE):
        return dict.fromkeys(metrics)
    return metrics


def summarize_points(cells):
    rows = []
    for (layout, *scenario), point in points().items():
        cell = cells[(layout, *scenario)]
        row = {
            "layout": layout,
            "calibration": "unit-fixes",
            "window_ms": WINDOW_MS,
            "frame_sizes": " ".join(map(str, LAYOUTS[layout])),
            "body_bytes": body_bytes(layout),
            "reconstructed_body_bytes": reconstructed_body_bytes(layout),
            **cell.totals.summarize(point),
        }
        lo, hi = wilson_95(row["complete"], row["runs"])
        row["p_complete_wilson_95_low"] = lo
        row["p_complete_wilson_95_high"] = hi
        row.update({f"vs_cap200_{name}": value
                    for name, value in paired(cells, layout, [scenario]).items()})
        rows.append(row)
    return rows


def summarize_layouts(cells, point_rows):
    summaries = []
    for preset, layout in product(PRESETS, LAYOUTS):
        paths = [path for path in scenarios() if path[0] == preset]
        selected = [row for row in point_rows if row["preset"] == preset and row["layout"] == layout]
        n = sum(row["runs"] for row in selected)
        query = sum(row["queries_delivered"] for row in selected)
        completed_ms = [when for path in paths for when in cells[(layout, *path)].totals.completed_ms]
        last_seen_ms = [when for path in paths for when in cells[(layout, *path)].totals.last_any_ms]
        row = {
            "evidence": EVIDENCE,
            "layout": layout,
            "preset": preset,
            "calibration": "unit-fixes",
            "window_ms": WINDOW_MS,
            "frame_sizes": " ".join(map(str, LAYOUTS[layout])),
            "body_bytes": body_bytes(layout),
            "reconstructed_body_bytes": reconstructed_body_bytes(layout),
            "cells": len(paths),
            "runs": n,
            "queries_delivered": query,
            "p_query": rate(query, n),
        }
        for metric in OUTCOMES:
            row[metric] = sum(point[metric] for point in selected)
            row[f"p_{metric}"] = rate(row[metric], n)
        row["p_complete_given_query"] = rate(row["complete"], query)
        row["p_incomplete_given_query"] = rate(row["incomplete"], query)
        row["p_incomplete_given_any"] = rate(row["incomplete"], n - row["none"])
        for label, arrivals in (("complete", completed_ms), ("last_any", last_seen_ms)):
            row[f"pooled_{label}_median_ms"] = percentile(arrivals, 0.5)
            row[f"pooled_{label}_p95_ms"] = percentile(arrivals, 0.95)
        for metric in METRICS:
            row[metric] = fmean(point[metric] for point in selected)
        row.update({f"vs_cap200_{name}": value
                    for name, value in paired(cells, layout, paths, interval=True).items()})
        summaries.append(row)
    return summaries


def delta_pp(value):
    return "—" if value is None else f"{100 * value:+.1f}"


def delta_with_interval(row, outcome):
    prefix = f"vs_cap200_{outcome}_delta"
    delta = delta_pp(row[prefix])
    low, high = (row[f"{prefix}_cluster_95_{bound}"] for bound in ("low", "high"))
    return delta if low is None else f"{delta} [{delta_pp(low)}, {delta_pp(high)}]"


def layout_table(rows, equal):
    title = "Same 641-byte reconstructed body" if equal else "Full layouts with different body capacities"
    lines = [
        f"## {title} · simulated radio",
        "",
        "| Preset | Layout | Body bytes sent/reconstructed | Complete | Partial | None | Δ complete pp | Δ partial pp | "
        "Origin/mesh answer airtime (s) | Complete median/p95 (s) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        if (row["reconstructed_body_bytes"] == reconstructed_body_bytes(REFERENCE)) != equal:
            continue
        outcome = " | ".join(percent(row[f"p_{metric}"]) for metric in OUTCOMES)
        partial = delta_with_interval(row, "incomplete")
        complete = delta_with_interval(row, "complete")
        air = f"{seconds(row['mean_answer_origin_airtime_ms'])}/{seconds(row['mean_answer_airtime_ms'])}"
        wait = f"{seconds(row['pooled_complete_median_ms'])}/{seconds(row['pooled_complete_p95_ms'])}"
        lines.append(f"| {row['preset']} | {row['layout']} | {row['body_bytes']}/{row['reconstructed_body_bytes']} | "
                     f"{outcome} | {complete} | {partial} | {air} | {wait} |")
    return "\n".join(lines)


def detail_table(point_rows):
    lookup = {(row["layout"], row["preset"], row["nodes"], row["hops"]): row for row in point_rows}
    lines = [
        "## Selected same-body path and load cases · simulated radio",
        "",
        "Each cell compares the four-frame 200-byte cap to three 226-byte frames, "
        "using the same 641-byte reconstructed body. Layouts use the same initial query delivery and arrival time.",
        "",
        "| Preset | Links | Nodes | Complete 4 → 3 frames | Partial 4 → 3 frames | Δ mesh answer airtime (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    anchors = ((1, 5), (3, 5), (3, 30), (4, 5), (4, 30), (6, 30))
    for preset, (links, nodes) in product(PRESETS, anchors):
        before = lookup[REFERENCE, preset, nodes, links]
        after = lookup["equal-3-cap226", preset, nodes, links]
        complete = f"{percent(before['p_complete'])} → {percent(after['p_complete'])}"
        partial = f"{percent(before['p_incomplete'])} → {percent(after['p_incomplete'])}"
        delta = after["vs_cap200_mean_answer_airtime_ms_delta"] / 1000
        lines.append(f"| {preset} | {links} | {nodes} | {complete} | {partial} | {delta:+.2f} |")
    return "\n".join(lines)


def write_outputs(cells, destination):
    point_rows = summarize_points(cells)
    layout_rows = summarize_layouts(cells, point_rows)
    destination.mkdir(parents=True, exist_ok=True)
    write_csv(destination / "points.csv", point_rows)
    write_csv(destination / "layouts.csv", layout_rows)
    sections = [
        "## Reading the tables · simulated radio",
        "Each aggregate weights the 22 feasible physical-link and node-count points equally. "
        "Complete, partial and none use all asks. Partial requires one or more parts and at least "
        "one missing part. Airtime is per ask. Wait percentiles pool complete replies only. "
        "Same-body deltas compare matched seeds with the four-frame 200-byte cap. Brackets show "
        "95% bootstrap intervals from resampling whole seed clusters, when the observed deltas vary.",
        layout_table(layout_rows, equal=True),
        layout_table(layout_rows, equal=False),
        detail_table(point_rows),
    ]
    (destination / "tables.md").write_text("\n\n".join(sections) + "\n",
                                           encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+", help="One or more trial JSONL files")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=48, help="Matched seed count per point")
    args = parser.parse_args()
    if args.repetitions < 1:
        parser.error("--repetitions must be positive")
    try:
        write_outputs(read_cells(args.sources, args.repetitions), args.output_dir)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
