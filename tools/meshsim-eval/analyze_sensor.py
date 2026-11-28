"""Evaluate alert/answer coexistence gates in the simulated radio study."""

import argparse
import json
import math
from itertools import product
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

from analyze import EVIDENCE, PRESETS, is_nonnegative_number, percentile, rate, wilson_95
from analyze_mitigate import percent, seconds, write_csv

FIRST_SEED = 24000
SENSOR_COUNTS = (1, 4, 8, 16)
ALERT_RATES = (0.5, 2, 6)
ALERT_MODES = ("alerts-only", "overlap", "paced")
ANSWER_MODES = ("overlap", "paced")
ALERT_DEADLINE_MS = 30_000
ANSWER_DEADLINE_MS = 120_000
MIN_ALERT_DELIVERY = 0.95
MAX_ALERT_P95_MS = 10_000
MAX_COMPLETION_DROP = 0.05
AIR_FIELDS = ("airtime_ms", "answer_airtime_ms", "alert_airtime_ms", "busy_fraction", "held_ms")


class Scenario(NamedTuple):
    preset: str
    sensors: int
    rate_per_min: float
    mode: str

    def offered_alerts(self):
        return self.sensors * int(2 * self.rate_per_min)


def grid():
    return [
        Scenario(preset, sensors, alert_rate, mode)
        for preset, sensors in product(PRESETS, SENSOR_COUNTS)
        for alert_rate, mode in ((0, "card-only"), *product(ALERT_RATES, ALERT_MODES))
    ]


def check_delays(delays, count, deadline, name):
    if not isinstance(delays, list) or len(delays) != count:
        raise ValueError(f"Expected {count} positional {name} entries")
    for delay in delays:
        if delay is not None and (not is_nonnegative_number(delay) or delay > deadline):
            raise ValueError(f"Invalid {name} time, expected [0, {deadline}] ms or null")


def check_trial(scenario, row):
    if row["evidence"] != EVIDENCE:
        raise ValueError(f"Expected evidence label {EVIDENCE}")
    query = row["query_ms"]
    if query is not None and (not is_nonnegative_number(query) or query > ANSWER_DEADLINE_MS):
        raise ValueError("Invalid query receipt time")
    check_delays(row["alert_delays_ms"], scenario.offered_alerts(), ALERT_DEADLINE_MS, "alert")
    check_delays(row["answer_arrivals_ms"], 4, ANSWER_DEADLINE_MS, "answer")
    arrivals = [arrival for arrival in row["answer_arrivals_ms"] if arrival is not None]
    if arrivals and (query is None or min(arrivals) < query):
        raise ValueError("Answer arrival precedes query receipt")
    offered = row["parts_offered"]
    if type(offered) is not int or not len(arrivals) <= offered <= 4:
        raise ValueError("Answer parts offered must cover all arrivals")
    if offered and query is None:
        raise ValueError("Answer parts were offered without a query")
    for field in AIR_FIELDS:
        if not is_nonnegative_number(row[field]):
            raise ValueError(f"{field} must be finite and nonnegative")

    partial_airtime = row["answer_airtime_ms"] + row["alert_airtime_ms"]
    airtime = row["airtime_ms"]
    if partial_airtime > airtime and not math.isclose(partial_airtime, airtime, abs_tol=1e-7):
        raise ValueError("Alert and answer airtime exceed total airtime")
    if row["busy_fraction"] > 1:
        raise ValueError("Busy fraction exceeds 1")
    if scenario.mode == "alerts-only" and (offered or row["answer_airtime_ms"]):
        raise ValueError("Alerts-only control had answer traffic")
    if scenario.mode == "card-only" and row["alert_airtime_ms"]:
        raise ValueError("Card-only control had alert traffic")
    if scenario.mode != "paced" and row["held_ms"]:
        raise ValueError("Only paced trials can hold a reply part")


def read_cells(sources, repetitions):
    cells = {scenario: {} for scenario in grid()}
    seeds = set(range(FIRST_SEED, FIRST_SEED + repetitions))
    for source in sources:
        with source.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    row = json.loads(line)
                    scenario = Scenario(*(row[name] for name in Scenario._fields))
                    if (type(scenario.sensors) is not int or type(scenario.rate_per_min) not in (int, float)
                            or scenario not in cells):
                        raise ValueError(f"Unexpected sensor scenario {scenario}")
                    seed = row["seed"]
                    trials = cells[scenario]
                    if type(seed) is not int or seed not in seeds or seed in trials:
                        raise ValueError(f"Invalid or repeated seed {seed} for {scenario}")
                    check_trial(scenario, row)
                    trials[seed] = row
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"{source}:{line_number}: {exc}") from exc
    missing = [scenario for scenario, trials in cells.items() if trials.keys() != seeds]
    if missing:
        raise ValueError(f"{len(missing)} points have missing seeds. First points: {missing[:4]}")
    for preset, sensors, alert_rate in product(PRESETS, SENSOR_COUNTS, ALERT_RATES):
        control = cells[Scenario(preset, sensors, alert_rate, "alerts-only")]
        for mode in ANSWER_MODES:
            scenario = Scenario(preset, sensors, alert_rate, mode)
            active = cells[scenario]
            for seed in sorted(seeds):
                if control[seed]["query_ms"] != active[seed]["query_ms"]:
                    raise ValueError(f"Query timing or receipt changed for {scenario}, seed {seed}")
    return cells


def add_quantiles(result, name, values):
    result[f"{name}_median_ms"] = percentile(values, 0.5)
    result[f"{name}_p95_ms"] = percentile(values, 0.95)


def answer_count(row):
    return sum(arrival is not None for arrival in row["answer_arrivals_ms"])


def summarize(scenario, rows):
    alert_delays = [delay for row in rows for delay in row["alert_delays_ms"] if delay is not None]
    answer_times = [[time for time in row["answer_arrivals_ms"] if time is not None] for row in rows]
    last_seen = [max(times) for times in answer_times if times]
    completed = [max(times) for times in answer_times if len(times) == 4]
    queries = sum(row["query_ms"] is not None for row in rows)
    result = {
        "evidence": EVIDENCE,
        **scenario._asdict(),
        "runs": len(rows),
        "nominal_alerts_per_min": scenario.sensors * scenario.rate_per_min,
        "alerts_offered_per_run": scenario.offered_alerts(),
        "alerts_offered": scenario.offered_alerts() * len(rows),
        "alerts_delivered": len(alert_delays),
        "p_alert_delivery": rate(len(alert_delays), scenario.offered_alerts() * len(rows)),
        "queries_delivered": queries,
        "p_query": rate(queries, len(rows)),
        "complete": len(completed),
        "incomplete": len(last_seen) - len(completed),
        "none": len(rows) - len(last_seen),
        "p_complete": rate(len(completed), len(rows)),
        "p_incomplete": rate(len(last_seen) - len(completed), len(rows)),
        "p_none": rate(len(rows) - len(last_seen), len(rows)),
        "p_complete_given_query": rate(len(completed), queries),
        "mean_parts_offered": fmean(row["parts_offered"] for row in rows),
    }
    low, high = wilson_95(result["complete"], result["runs"])
    result["p_complete_wilson_95_low"] = low
    result["p_complete_wilson_95_high"] = high
    for name, times in (("alert_delay", alert_delays), ("last_answer_seen", last_seen),
                        ("complete_answer", completed)):
        add_quantiles(result, name, times)
    for field in AIR_FIELDS:
        result[f"mean_{field}"] = fmean(row[field] for row in rows)
    busy = [row["busy_fraction"] for row in rows]
    result["p95_busy_fraction"] = percentile(busy, 0.95)
    result["max_busy_fraction"] = max(busy)
    return result


def pair_alerts(control, active):
    lost = gained = neither = 0
    differences = []
    for seed in sorted(control):
        for before, after in zip(control[seed]["alert_delays_ms"], active[seed]["alert_delays_ms"]):
            if before is not None and after is not None:
                differences.append(after - before)
            elif before is not None:
                lost += 1
            elif after is not None:
                gained += 1
            else:
                neither += 1
    result = {
        "alert_delivered_both": len(differences),
        "alert_delivered_control_only": lost,
        "alert_delivered_with_answer_only": gained,
        "alert_delivered_neither": neither,
        "alert_delivery_delta": rate(gained - lost, len(differences) + lost + gained + neither),
    }
    add_quantiles(result, "matched_alert_delay_delta", differences)
    return result


def pair_answers(control, active):
    gain = loss = 0
    for seed in sorted(control):
        before = answer_count(control[seed]) == 4
        after = answer_count(active[seed]) == 4
        gain += not before and after
        loss += before and not after
    return {
        "complete_gain_vs_card_only": gain,
        "complete_loss_vs_card_only": loss,
        "complete_delta_vs_card_only": rate(gain - loss, len(control)),
    }


def screen(delivery, p95_ms, answer_delta):
    passed = {
        "gate_alert_delivery": delivery is not None and delivery >= MIN_ALERT_DELIVERY,
        "gate_alert_p95": p95_ms is not None and p95_ms <= MAX_ALERT_P95_MS,
        "gate_answer_drop": answer_delta >= -MAX_COMPLETION_DROP,
    }
    return {**passed, "meets_screen": all(passed.values())}


def summarize_cells(cells):
    summaries = {scenario: summarize(scenario, [trials[seed] for seed in sorted(trials)])
                 for scenario, trials in cells.items()}
    for scenario, row in summaries.items():
        control = scenario._replace(mode="alerts-only")
        paired = pair_alerts(cells[control], cells[scenario]) if scenario.rate_per_min else {}
        paired_fields = (
            "alert_delivered_both", "alert_delivered_control_only", "alert_delivered_with_answer_only",
            "alert_delivered_neither", "alert_delivery_delta", "matched_alert_delay_delta_median_ms",
            "matched_alert_delay_delta_p95_ms",
        )
        row.update({name: paired.get(name) for name in paired_fields})
        on_p95 = row["alert_delay_p95_ms"]
        off_p95 = summaries[control]["alert_delay_p95_ms"] if scenario.rate_per_min else None
        row["alert_marginal_p95_delta_ms"] = on_p95 - off_p95 if None not in (on_p95, off_p95) else None
        card_control = scenario._replace(rate_per_min=0, mode="card-only")
        row["card_only_p_complete"] = summaries[card_control]["p_complete"]
        answer_pairs = pair_answers(cells[card_control], cells[scenario]) if scenario.mode != "alerts-only" else {}
        for field in ("complete_gain_vs_card_only", "complete_loss_vs_card_only", "complete_delta_vs_card_only"):
            row[field] = answer_pairs.get(field)
    return summaries


def planning_rows(summaries):
    rows = []
    for scenario, row in summaries.items():
        if scenario.mode in ANSWER_MODES:
            gates = screen(row["p_alert_delivery"], row["alert_delay_p95_ms"],
                           row["complete_delta_vs_card_only"])
            rows.append({**row, **gates})
    return rows


def screen_cell(row):
    gates = (("gate_alert_delivery", "D"), ("gate_alert_p95", "T"), ("gate_answer_drop", "C"))
    result = "pass" if row["meets_screen"] else "".join(label for key, label in gates if not row[key])
    delta = f"{row['complete_delta_vs_card_only'] * 100:+.1f}"
    return f"{percent(row['p_alert_delivery'])} / {seconds(row['alert_delay_p95_ms'])} / {delta} / {result}"


def summary_tables(summaries, screen_rows):
    count_by_mode = {mode: sum(row["mode"] == mode and row["meets_screen"] for row in screen_rows)
                     for mode in ANSWER_MODES}
    sections = [
        "## Alert and answer planning screen · simulated radio",
        "Thresholds are at least 95% of alerts delivered by 30 s, a delivered-alert p95 of at most 10 s, "
        "and a completion drop of at most 5 percentage points versus the matched card-only control. "
        "This screen uses unrounded values and measures the drop from the baseline completion shown beside each row.",
        f"Passing cells out of 24 per mode were {count_by_mode['overlap']} for ordinary overlap "
        f"and {count_by_mode['paced']} for paced replies.",
        "Each rate cell shows **alert delivery / delivered-alert p95 (s) / paired completion change (pp) / "
        "screen result**. D means delivery failed, T means latency failed, and C means completion failed.",
    ]
    screen_lookup = {Scenario(*(row[field] for field in Scenario._fields)): row for row in screen_rows}
    for preset in PRESETS:
        lines = [
            f"### {preset} · simulated radio",
            "",
            "| Sensors | Card-only complete | Reply mode | 0.5 alerts/min/sensor | 2 alerts/min/sensor | "
            "6 alerts/min/sensor |",
            "| ---: | ---: | --- | ---: | ---: | ---: |",
        ]
        for sensors, mode in product(SENSOR_COUNTS, ANSWER_MODES):
            card = summaries[Scenario(preset, sensors, 0, "card-only")]
            cells = [screen_cell(screen_lookup[Scenario(preset, sensors, r, mode)]) for r in ALERT_RATES]
            lines.append(f"| {sensors} | {percent(card['p_complete'])} | {mode} | {' | '.join(cells)} |")
        sections.append("\n".join(lines))
    sections.append(peak_table(summaries))
    return "\n\n".join(sections) + "\n"


def peak_table(summaries):
    lines = [
        "## Peak offered sensor load · simulated radio",
        "",
        "Sixteen sensors at six alerts per minute each offered 192 alerts per two-minute trial. "
        "Busy values show mean and highest observed window utilization. Airtime is average per trial "
        "summed across transmitters.",
        "",
        "| Preset | Mode | Alert delivery | Alert median/p95 (s) | Complete | Busy mean/max | "
        "Alert/answer mesh airtime (s) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for preset, mode in product(PRESETS, ALERT_MODES):
        row = summaries[Scenario(preset, 16, 6, mode)]
        wait = f"{seconds(row['alert_delay_median_ms'])}/{seconds(row['alert_delay_p95_ms'])}"
        busy = f"{percent(row['mean_busy_fraction'])}/{percent(row['max_busy_fraction'])}"
        air = f"{seconds(row['mean_alert_airtime_ms'])}/{seconds(row['mean_answer_airtime_ms'])}"
        complete = percent(row["p_complete"]) if mode != "alerts-only" else "—"
        lines.append(f"| {preset} | {mode} | {percent(row['p_alert_delivery'])} | {wait} | "
                     f"{complete} | {busy} | {air} |")
    return "\n".join(lines)


def write_outputs(cells, destination):
    summaries = summarize_cells(cells)
    screening = planning_rows(summaries)
    destination.mkdir(parents=True, exist_ok=True)
    write_csv(destination / "points.csv", list(summaries.values()))
    write_csv(destination / "planning.csv", screening)
    (destination / "tables.md").write_text(summary_tables(summaries, screening),
                                           encoding="utf-8", newline="\n")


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
