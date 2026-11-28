"""Analyze paired chat cost, asker wait, and cooldown burst simulations."""

import argparse
import csv
import json
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import fmean

from analyze import EVIDENCE, NODE_COUNTS, PRESETS, is_nonnegative_number, percentile, rate

LOADS = ("light", "busy")
FORMS = ("card", "menu", "nav")
HOPS = range(1, 7)
DIMENSIONS = {
    "cost": ("preset", "nodes", "hops", "load"),
    "wait": ("preset", "nodes", "hops", "hop_limit", "load", "form"),
    "burst": ("preset", "nodes", "hops", "askers", "cooldown_s"),
}
AIR_FIELDS = ("busy_fraction", "responder_duty", "answer_origin_s", "answer_mesh_s")
FLOW_FIELDS = ("asks", "queries_received", "answers_started", "completed")
BURST_FIELDS = ("accepted", "cooldown_rejected", "queue_rejected")


def expected_points():
    return {
        "cost": set(product(PRESETS, NODE_COUNTS, (3,), LOADS)),
        "wait": {
            (preset, nodes, hops, max(3, hops - 1), load, form)
            for preset, nodes, hops, load, form in product(PRESETS, NODE_COUNTS, HOPS, LOADS, FORMS)
            if nodes >= hops + 1
        },
        "burst": set(product(PRESETS, (20,), (2,), (1, 4), (0, 20))),
    }


def check_air(row):
    for field in AIR_FIELDS:
        value = row[field]
        if not is_nonnegative_number(value):
            raise ValueError(f"{field} must be finite and nonnegative")
    if not 0 <= row["responder_duty"] <= row["busy_fraction"] <= 1:
        raise ValueError("Expected responder duty ≤ channel busy fraction ≤ 1")
    if row["answer_origin_s"] > row["answer_mesh_s"]:
        raise ValueError("Answer origin airtime cannot exceed answer mesh airtime")


def check_counts(row, fields):
    for field in fields:
        if type(row[field]) is not int or row[field] < 0:
            raise ValueError(f"{field} must be a nonnegative integer")


def check_flow(row):
    check_counts(row, FLOW_FIELDS)
    if not row["completed"] <= row["answers_started"] <= row["queries_received"] <= row["asks"]:
        raise ValueError("Ask, query delivery, answer start and completion counts must be nested")


def check_time(value, limit):
    if value is not None and (not is_nonnegative_number(value) or value > limit):
        raise ValueError(f"Expected seconds in [0, {limit}] or null")


def check_cost(row):
    for state in ("off", "on"):
        arm = row[state]
        check_flow(arm)
        check_air(arm)
        if arm["asks"] != 3:
            raise ValueError("Each cost arm must offer three asks")
        if not isinstance(arm["chat_delays_s"], list):
            raise ValueError("Expected an ordered list of chat delays")
        for value in arm["chat_delays_s"]:
            check_time(value, 30)
    off = row["off"]
    if any(off[field] for field in ("answers_started", "answer_origin_s", "answer_mesh_s", "responder_duty")):
        raise ValueError("Responder-off cost arm has answer activity")
    if len(off["chat_delays_s"]) != len(row["on"]["chat_delays_s"]):
        raise ValueError("Cost arms must have the same paired offered chat messages")


def check_wait(row):
    check_counts(row, ("parts", "received_parts"))
    parts, received = row["parts"], row["received_parts"]
    query_delivered = row["query_delivered"]
    if not 1 <= parts <= 4 or not 0 <= received <= parts or type(query_delivered) is not bool:
        raise ValueError("Invalid wait outcome")
    last, complete = row["last_seen_s"], row["complete_s"]
    check_time(last, 60)
    check_time(complete, 60)
    if ((last is not None) != (received > 0)
            or (received > 0 and not query_delivered)
            or (complete is not None) != (received == parts)
            or (complete is not None and last != complete)):
        raise ValueError("Wait timestamps and received part counts are inconsistent")


def check_burst(row):
    check_flow(row)
    check_counts(row, BURST_FIELDS)
    check_air(row)
    if sum(row[field] for field in BURST_FIELDS) != row["queries_received"]:
        raise ValueError("Every delivered burst query must be accepted or rejected once")
    if row["answers_started"] > row["accepted"]:
        raise ValueError("More burst answers started than the queue accepted")
    if row["cooldown_s"] == 0 and row["cooldown_rejected"] != 0:
        raise ValueError("A cooldown-disabled burst has cooldown rejects")


CHECK_ROW = {"cost": check_cost, "wait": check_wait, "burst": check_burst}


def read_rows(paths, min_runs):
    expected = expected_points()
    groups = {study: defaultdict(dict) for study in DIMENSIONS}
    for path in paths:
        with path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    row = json.loads(line)
                    study = row["study"]
                    point = tuple(row[field] for field in DIMENSIONS[study])
                    if point not in expected[study]:
                        raise ValueError(f"Unexpected {study} point {point}")
                    seed = row["seed"]
                    seeds = groups[study][point]
                    if type(seed) is not int or seed in seeds:
                        raise ValueError(f"Invalid or repeated seed {seed!r} for {study} point {point}")
                    CHECK_ROW[study](row)
                    seeds[seed] = row
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"{path}:{line_number}: {exc}") from exc

    missing = [
        (study, point, len(groups[study].get(point, ())))
        for study in groups
        for point in sorted(expected[study])
        if len(groups[study].get(point, ())) < min_runs
    ]
    if missing:
        raise ValueError(f"{len(missing)} points had fewer than {min_runs} runs. First matches: {missing[:3]}")
    return groups


def add_quantiles(result, name, values):
    result[f"{name}_median_s"] = percentile(values, 0.5)
    result[f"{name}_p95_s"] = percentile(values, 0.95)


def difference(a, b):
    return a - b if a is not None and b is not None else None


def summarize_cost(rows):
    result = {}
    for state in ("off", "on"):
        arms = [row[state] for row in rows]
        offered = [delay for arm in arms for delay in arm["chat_delays_s"]]
        delivered = [delay for delay in offered if delay is not None]
        starts = sum(arm["answers_started"] for arm in arms)
        for field in FLOW_FIELDS:
            result[f"{state}_{field}"] = sum(arm[field] for arm in arms)
        result[f"{state}_chat_offered"] = len(offered)
        result[f"{state}_chat_delivered"] = len(delivered)
        result[f"{state}_chat_p_delivery"] = rate(len(delivered), len(offered))
        add_quantiles(result, f"{state}_chat_delay", delivered)
        for field in AIR_FIELDS:
            result[f"{state}_mean_{field}"] = fmean(arm[field] for arm in arms)
        for field in ("answer_origin_s", "answer_mesh_s"):
            result[f"{state}_{field}_per_start"] = rate(sum(arm[field] for arm in arms), starts)

    both = []
    off_only = on_only = 0
    for row in rows:
        for off, on in zip(row["off"]["chat_delays_s"], row["on"]["chat_delays_s"]):
            if off is not None and on is not None:
                both.append(on - off)
            elif off is not None:
                off_only += 1
            elif on is not None:
                on_only += 1
    result["paired_chat_delivered_both"] = len(both)
    result["paired_chat_delivered_off_only"] = off_only
    result["paired_chat_delivered_on_only"] = on_only
    result["paired_chat_delivered_neither"] = result["off_chat_offered"] - len(both) - off_only - on_only
    add_quantiles(result, "paired_chat_delay_delta", both)
    for metric in ("chat_p_delivery", "chat_delay_median_s", "chat_delay_p95_s", "mean_busy_fraction"):
        result[f"{metric}_delta"] = difference(result[f"on_{metric}"], result[f"off_{metric}"])
    return result


def summarize_wait(rows):
    parts = rows[0]["parts"]
    if any(row["parts"] != parts for row in rows):
        raise ValueError("Part count changed within a wait point")
    last_seen = [row["last_seen_s"] for row in rows if row["last_seen_s"] is not None]
    completed = [row["complete_s"] for row in rows if row["complete_s"] is not None]
    query_count = sum(row["query_delivered"] for row in rows)
    result = {
        "parts": parts,
        "queries_received": query_count,
        "any_reply": len(last_seen),
        "completed": len(completed),
        "incomplete": len(last_seen) - len(completed),
        "zero_reply": len(rows) - len(last_seen),
        "p_query_delivery": rate(query_count, len(rows)),
        "p_any_reply": rate(len(last_seen), len(rows)),
        "p_complete": rate(len(completed), len(rows)),
        "p_complete_given_query": rate(len(completed), query_count),
    }
    add_quantiles(result, "last_seen", last_seen)
    add_quantiles(result, "complete", completed)
    return result


def summarize_burst(rows):
    result = {}
    for field in (*FLOW_FIELDS, *BURST_FIELDS, *AIR_FIELDS):
        result[f"mean_{field}"] = fmean(row[field] for row in rows)
        result[f"max_{field}"] = max(row[field] for row in rows)
    for field in ("answer_origin_s", "answer_mesh_s"):
        result[f"{field}_per_start"] = rate(
            sum(row[field] for row in rows), sum(row["answers_started"] for row in rows)
        )
    return result


SUMMARIZE = {"cost": summarize_cost, "wait": summarize_wait, "burst": summarize_burst}


def summarize(groups):
    return {
        study: {
            point: {
                "evidence": EVIDENCE,
                **dict(zip(DIMENSIONS[study], point)),
                "runs": len(seeds),
                **SUMMARIZE[study]([seeds[seed] for seed in sorted(seeds)]),
            }
            for point, seeds in sorted(points.items())
        }
        for study, points in groups.items()
    }


def seconds(value):
    return "—" if value is None else f"{value:.2f}"


def share(value):
    return "—" if value is None else f"{value:.1%}"


def percentage_points(value):
    return "—" if value is None else f"{100 * value:+.2f}"


def time_pair(row, label):
    return "/".join(seconds(row[f"{label}_{metric}_s"]) for metric in ("median", "p95"))


def cost_tables(rows):
    sections = [
        "## Paired chat cost · simulated radio",
        "Chat delay cells show median/p95 seconds among delivered chats. "
        "Airtime per started answer is shown at the BASTION transmitter and summed across all transmitters. "
        "Percentage-point changes use the unrounded rates.",
    ]
    for preset in PRESETS:
        lines = [
            f"### {preset} · simulated radio",
            "",
            "| Nodes | Load | Chat delivery off → on | Δ pp | Chat delay off → on | "
            "Channel busy off → on | Δ pp | Origin/mesh airtime per start (s) |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for nodes, load in product(NODE_COUNTS, LOADS):
            row = rows[preset, nodes, 3, load]
            delivery = " → ".join(share(row[f"{state}_chat_p_delivery"]) for state in ("off", "on"))
            delays = " → ".join(time_pair(row, f"{state}_chat_delay") for state in ("off", "on"))
            busy = " → ".join(share(row[f"{state}_mean_busy_fraction"]) for state in ("off", "on"))
            airtime = "/".join(seconds(row[f"on_answer_{scope}_s_per_start"]) for scope in ("origin", "mesh"))
            changes = [percentage_points(row[f"{metric}_delta"])
                       for metric in ("chat_p_delivery", "mean_busy_fraction")]
            lines.append(f"| {nodes} | {load} | {delivery} | {changes[0]} | {delays} | "
                         f"{busy} | {changes[1]} | {airtime} |")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def wait_tables(rows):
    sections = [
        "## Asker wait at 20 nodes · simulated radio",
        "Each cell shows **complete rate · last seen median/p95 · complete median/p95**. "
        "Time is in seconds from the ask and uses only attempts meeting the respective delivery condition. "
        "The wait CSV includes all four node counts.",
    ]
    for preset, load in product(PRESETS, LOADS):
        lines = [
            f"### {preset}, {load} · simulated radio",
            "",
            "| Physical links | Hop limit | Card | Menu | NAV |",
            "| ---: | ---: | ---: | ---: | ---: |",
        ]
        for hops in HOPS:
            limit = max(3, hops - 1)
            cells = []
            for form in FORMS:
                row = rows[preset, 20, hops, limit, load, form]
                cells.append(f"{share(row['p_complete'])} · {time_pair(row, 'last_seen')} · "
                             f"{time_pair(row, 'complete')}")
            lines.append(f"| {hops} | {limit} | {' | '.join(cells)} |")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def burst_table(rows):
    lines = [
        "## Cooldown burst · simulated radio",
        "",
        "Counts and origin/mesh airtime are means across seeded bursts. Busy and duty cells show mean/max. "
        "Airtime values cover the whole burst observation window.",
        "",
        "| Preset | Askers | Cooldown (s) | Offered | Received | Accepted | Cooldown rejects | "
        "Queue rejects | Started | Completed | Channel busy | Responder duty | Origin/mesh airtime (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for preset, askers, cooldown in product(PRESETS, (1, 4), (0, 20)):
        row = rows[preset, 20, 2, askers, cooldown]
        counts = " | ".join(
            f"{row[f'mean_{field}']:.1f}" for field in
            ("asks", "queries_received", *BURST_FIELDS, "answers_started", "completed")
        )
        busy = "/".join(share(row[f"{stat}_busy_fraction"]) for stat in ("mean", "max"))
        duty = "/".join(share(row[f"{stat}_responder_duty"]) for stat in ("mean", "max"))
        airtime = "/".join(seconds(row[f"mean_answer_{scope}_s"]) for scope in ("origin", "mesh"))
        lines.append(f"| {preset} | {askers} | {cooldown} | {counts} | {busy} | {duty} | {airtime} |")
    return "\n".join(lines)


def write_outputs(summaries, destination):
    destination.mkdir(parents=True, exist_ok=True)
    for study, points in summaries.items():
        rows = list(points.values())
        with (destination / f"{study}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({key: f"{value:.9g}" if isinstance(value, float) else value
                                 for key, value in row.items()})
    markdown = "\n\n".join((cost_tables(summaries["cost"]), wait_tables(summaries["wait"]),
                             burst_table(summaries["burst"])))
    (destination / "tables.md").write_text(markdown + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="+", type=Path, help="One or more trial JSONL files")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--min-runs", default=32, type=int)
    args = parser.parse_args()
    if args.min_runs < 1:
        parser.error("--min-runs must be positive")
    try:
        write_outputs(summarize(read_rows(args.source, args.min_runs)), args.output_dir)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
