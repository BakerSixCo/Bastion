"""Analyze matched-seed sensitivity runs from the simulated radio validation."""

import argparse
import csv
import json
import random
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from statistics import fmean

from analyze import EVIDENCE, NODE_COUNTS, Point, Totals, percentile, rate, wilson_95

MODELS = (
    "native", "airtime-cr", "relay-half", "relay-double", "cca-local-union", "collision-ms",
    "capture-3db", "capture-12db", "no-source-retries", "duty10", "preserve-first-relay",
    "unit-fixes", "unit-fixes-120s",
)
PARTS = (1, 4)
HOPS = (3, 4)
FIRST_SEED = 24000
NORMAL_WINDOW_MS = 60000
LONG_WINDOW_MS = 120000
OUTCOMES = ("complete", "incomplete", "none")
BOOTSTRAP_DRAWS = 2000
BOOTSTRAP_SEED = 24419


def model_window(model):
    return LONG_WINDOW_MS if model == "unit-fixes-120s" else NORMAL_WINDOW_MS


def points():
    return [Point("LongFast", nodes, hops, 3, 4, parts)
            for parts, hops, nodes in product(PARTS, HOPS, NODE_COUNTS)]


@dataclass
class Cell:
    totals: Totals = field(default_factory=Totals)
    outcomes: dict = field(default_factory=dict)

    def add(self, point, row, window):
        self.totals.add(point, row)
        received = sum(arrival is not None for arrival in row["arrivals_ms"])
        times = [row["ask_to_responder_ms"], *row["arrivals_ms"]]
        if any(when is not None and when > window for when in times):
            raise ValueError("Delivery timestamp exceeds its observation window")
        if received == point.parts:
            outcome = "complete"
        elif received > 0:
            outcome = "incomplete"
        else:
            outcome = "none"
        self.outcomes[row["seed"]] = outcome


def read_cells(sources, repetitions):
    seed_range = set(range(FIRST_SEED, FIRST_SEED + repetitions))
    cells = {(model, point): Cell() for model, point in product(MODELS, points())}
    for source in sources:
        with source.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    row = json.loads(line)
                    model = row["model"]
                    point = Point(*(row[name] for name in Point._fields))
                    key = (model, point)
                    if any(type(value) is not int for value in point[1:]) or key not in cells:
                        raise ValueError(f"Unexpected model or scenario {key}")
                    window = model_window(model)
                    if type(row["window_ms"]) is not int or row["window_ms"] != window:
                        raise ValueError(f"Expected {window} ms observation window for {model}")
                    if row["evidence"] != EVIDENCE:
                        raise ValueError(f"Expected evidence label {EVIDENCE!r}")
                    if type(row["seed"]) is not int or row["seed"] not in seed_range:
                        raise ValueError(f"Seed outside the requested matched range: {row['seed']}")
                    cells[key].add(point, row, window)
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"{source}:{line_number}: {exc}") from exc
    missing = [(key, sorted(seed_range - cell.totals.seeds))
               for key, cell in cells.items() if cell.totals.seeds != seed_range]
    if missing:
        (model, point), seeds = missing[0]
        raise ValueError(f"{len(missing)} incomplete points. First missing seeds: "
                         f"{model}, {point}, {seeds[:4]}")
    return cells


def bootstrap_interval(seed_deltas):
    """Resample whole seed clusters shared across scenario points."""
    if min(seed_deltas) == max(seed_deltas):
        return None, None
    rng = random.Random(BOOTSTRAP_SEED)
    draws = [fmean(rng.choices(seed_deltas, k=len(seed_deltas)))
             for _ in range(BOOTSTRAP_DRAWS)]
    return percentile(draws, 0.025), percentile(draws, 0.975)


def paired(cells, model, reference, scenarios, bootstrap=False):
    seeds = sorted(cells[reference, scenarios[0]].totals.seeds)
    trials = [[(cells[reference, point].outcomes[seed], cells[model, point].outcomes[seed])
               for point in scenarios] for seed in seeds]
    result = {"paired_trials": len(seeds) * len(scenarios)}
    for outcome in OUTCOMES:
        gain = loss = 0
        seed_deltas = []
        for cluster in trials:
            gained = sum(before != outcome and after == outcome for before, after in cluster)
            lost = sum(before == outcome and after != outcome for before, after in cluster)
            gain += gained
            loss += lost
            seed_deltas.append((gained - lost) / len(scenarios))
        result[f"{outcome}_gain"] = gain
        result[f"{outcome}_loss"] = loss
        result[f"{outcome}_delta"] = fmean(seed_deltas)
        if bootstrap:
            lo, hi = bootstrap_interval(seed_deltas)
            result[f"{outcome}_delta_cluster_95_low"] = lo
            result[f"{outcome}_delta_cluster_95_high"] = hi
    return result


def add_comparisons(result, cells, model, scenarios, bootstrap=False):
    native = paired(cells, model, "native", scenarios, bootstrap)
    result.update({f"vs_native_{name}": value for name, value in native.items()})
    if model == "unit-fixes-120s":
        shorter = paired(cells, model, "unit-fixes", scenarios, bootstrap)
    else:
        shorter = dict.fromkeys(native)
    result.update({f"vs_unit_fixes_60s_{name}": value for name, value in shorter.items()})


def summarize_points(cells):
    rows = []
    for (model, point), cell in cells.items():
        window = model_window(model)
        row = {"model": model, "window_ms": window, **cell.totals.summarize(point)}
        for outcome in OUTCOMES:
            if outcome == "incomplete" and point.parts == 1:
                low, high = 0.0, 0.0
            else:
                low, high = wilson_95(row[outcome], row["runs"])
            row[f"p_{outcome}_wilson_95_low"] = low
            row[f"p_{outcome}_wilson_95_high"] = high
        row["mean_collision_rx_events_per_min"] = row["mean_collision_rx_events"] * 60000 / window
        add_comparisons(row, cells, model, [point])
        rows.append(row)
    return rows


def summarize_models(cells, point_rows):
    rows = []
    for model, parts in product(MODELS, PARTS):
        selected = [row for row in point_rows if row["model"] == model and row["parts"] == parts]
        scenarios = [point for point in points() if point.parts == parts]
        attempts = sum(row["runs"] for row in selected)
        result = {
            "evidence": EVIDENCE,
            "model": model,
            "parts": parts,
            "window_ms": model_window(model),
            "cells": len(selected),
            "seeds_per_cell": selected[0]["runs"],
            "runs": attempts,
            "queries_delivered": sum(row["queries_delivered"] for row in selected),
        }
        for outcome in OUTCOMES:
            result[outcome] = sum(row[outcome] for row in selected)
            result[f"p_{outcome}"] = rate(result[outcome], attempts)
        result["p_query"] = rate(result["queries_delivered"], attempts)
        result["p_complete_given_query"] = rate(result["complete"], result["queries_delivered"])
        result["p_incomplete_given_query"] = rate(result["incomplete"], result["queries_delivered"])
        result["p_incomplete_given_any"] = rate(result["incomplete"], attempts - result["none"])
        for metric in (
            "mean_channel_utilization", "mean_total_airtime_ms", "mean_answer_airtime_ms",
            "mean_answer_origin_airtime_ms", "mean_collision_rx_events",
            "mean_collision_rx_events_per_min", "mean_sensed_rx_events", "mean_offered_chat",
        ):
            result[metric] = fmean(row[metric] for row in selected)
        result["collision_fraction_of_sensed"] = rate(
            result["mean_collision_rx_events"], result["mean_sensed_rx_events"]
        )
        add_comparisons(result, cells, model, scenarios, bootstrap=True)
        rows.append(result)
    return rows


def percent(value):
    return "—" if value is None else f"{value:.1%}"


def delta_pp(value):
    return "—" if value is None else f"{100 * value:+.1f}"


def delta_with_interval(row, comparison, outcome):
    prefix = f"{comparison}_{outcome}_delta"
    delta = delta_pp(row[prefix])
    low, high = (row[f"{prefix}_cluster_95_{bound}"] for bound in ("low", "high"))
    if low is None:
        return delta
    return f"{delta} [{delta_pp(low)}, {delta_pp(high)}]"


def model_tables(rows):
    sections = [
        "## Sensitivity across eight matched scenarios · simulated radio",
        "Each model and part count covers physical links 3 and 4 at 5, 10, 20, and 30 nodes. "
        "Each scenario contributes the same number of attempts. "
        "Partial means one or more parts arrived and at least one was missing. "
        "Deltas are percentage points versus native on matched seeds. Brackets show 95% "
        "percentile-bootstrap intervals from resampling whole seed clusters. "
        "A delta with no brackets was constant across observed seed clusters.",
    ]
    for parts in PARTS:
        lines = [
            f"### {parts}-part reply · simulated radio",
            "",
            "| Model | Query | Complete | Partial | None | Δ complete pp | Δ partial pp | "
            "Answer mesh airtime (s) | Channel busy | Collision receptions/min |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in rows:
            if row["parts"] != parts:
                continue
            rates = " | ".join(percent(row[f"p_{metric}"])
                               for metric in ("query", *OUTCOMES))
            delta = " | ".join(delta_with_interval(row, "vs_native", outcome)
                               for outcome in ("complete", "incomplete"))
            lines.append(f"| {row['model']} | {rates} | {delta} | "
                         f"{row['mean_answer_airtime_ms'] / 1000:.2f} | "
                         f"{percent(row['mean_channel_utilization'])} | "
                         f"{row['mean_collision_rx_events_per_min']:.2f} |")
        sections.append("\n".join(lines))
    sections.append(window_table(rows))
    return "\n\n".join(sections)


def window_table(rows):
    lines = [
        "### Extending the fixed model from 60 to 120 seconds · simulated radio",
        "",
        "These paired deltas use the 60-second unit-fixes runs as the reference.",
        "",
        "| Parts | Δ complete pp | Δ partial pp | Δ none pp |",
        "| ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        if row["model"] == "unit-fixes-120s":
            deltas = " | ".join(delta_with_interval(row, "vs_unit_fixes_60s", outcome)
                                for outcome in OUTCOMES)
            lines.append(f"| {row['parts']} | {deltas} |")
    return "\n".join(lines)


def detail_tables(rows):
    sections = [
        "## Four-part replies by path and load · simulated radio",
        "Brackets show per-point Wilson 95% intervals. Deltas are percentage points versus native.",
    ]
    for model in ("native", "unit-fixes-120s"):
        lines = [
            f"### {model} · simulated radio",
            "",
            "| Physical links | Nodes | Complete | Partial | None | Δ complete pp | Δ partial pp |",
            "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in rows:
            if row["model"] != model or row["parts"] != 4:
                continue
            shares = []
            for outcome in OUTCOMES:
                p = percent(row[f"p_{outcome}"])
                lo, hi = (percent(row[f"p_{outcome}_wilson_95_{bound}"]) for bound in ("low", "high"))
                shares.append(f"{p} [{lo}, {hi}]")
            delta = " | ".join(delta_pp(row[f"vs_native_{outcome}_delta"])
                               for outcome in ("complete", "incomplete"))
            lines.append(f"| {row['hops']} | {row['nodes']} | {' | '.join(shares)} | {delta} |")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: f"{value:.9g}" if isinstance(value, float) else value
                             for name, value in row.items()})


def write_outputs(cells, destination):
    point_rows = summarize_points(cells)
    model_rows = summarize_models(cells, point_rows)
    destination.mkdir(parents=True, exist_ok=True)
    write_csv(destination / "points.csv", point_rows)
    write_csv(destination / "models.csv", model_rows)
    markdown = "\n\n".join((model_tables(model_rows), detail_tables(point_rows)))
    (destination / "tables.md").write_text(markdown + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+", help="One or more JSONL trial files")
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
