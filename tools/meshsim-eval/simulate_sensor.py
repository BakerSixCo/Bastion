"""Measure synthetic alert and reply overlap in the pinned simulated radio engine."""

import argparse
from dataclasses import dataclass, field
from itertools import product
import json
import logging
from pathlib import Path
import random

from simulate import ASK_MS, CHAT_BYTES, FIRST_SEED, PART_BYTES, PRESETS, QUERY_BYTES
from simulate import Point, load_simulator, make_engine, union_airtime
from simulate_load import Scenario, schedule_chat
from simulate_relay import topology as cluster_topology
from validate_sim import experiment

HOPS = 3
ORDINARY_NODES = 10
SENSOR_COUNTS = (1, 4, 8, 16)
RATES = (0.5, 2.0, 6.0)
OVERLAP_MODES = ("alerts-only", "overlap", "paced")
ALERT_BYTES = 32
SCORE_MS = 120_000
DEADLINE_MS = 30_000
GUARD_MS = 8_000
PART_GAP_MS = 4_000
CLUSTER_ALERT_OFFSET_MS = 5_000
ALERT_JITTER_MS = 500


@dataclass(frozen=True)
class ScenarioPoint:
    preset: str
    sensors: int
    rate_per_min: float
    mode: str


@dataclass
class Answer:
    offered: list[int] = field(default_factory=list)
    held_ms: float = 0.0


def topology(conf, node_count, baseline_hops, endpoint_limit):
    from lib.node import MESHTASTIC_ROLE, NodeConfig
    from lib.point import Point as Position

    # Unlike elevated relays, all nodes here share one height and have zero gain.
    conf.ENABLE_CONNECTIVITY_MAP = True
    fixed = cluster_topology(conf, ORDINARY_NODES, baseline_hops, endpoint_limit)
    for i in range(ORDINARY_NODES, node_count):
        pos = Position(0, 80 + 20 * (i - ORDINARY_NODES), 1)
        fixed.append(NodeConfig(i, pos, conf.PERIOD, conf.PTX, conf.FREQ,
                                role=MESHTASTIC_ROLE.CLIENT_MUTE, hop_limit=3))
    return fixed


def cases():
    for name, sensors in product(PRESETS, SENSOR_COUNTS):
        yield ScenarioPoint(name, sensors, 0, "card-only")
        for rate, mode in product(RATES, OVERLAP_MODES):
            yield ScenarioPoint(name, sensors, rate, mode)


def schedule_alerts(sensor_count, rate, seed):
    if not rate:
        return []
    rounds = int(rate * SCORE_MS / 60_000)
    events = []
    for i in range(sensor_count):
        rng = random.Random((seed << 8) + 128 + i)
        for index in range(rounds):
            center = ASK_MS + CLUSTER_ALERT_OFFSET_MS + 60_000 * index / rate
            events.append((center + rng.uniform(0, ALERT_JITTER_MS), ORDINARY_NODES + i))
    return sorted(events)


def offer_answer(env, mode, last_alert, send, answer, score_end):
    for part in range(4):
        if part:
            yield env.timeout(PART_GAP_MS)
        if mode == "paced":
            while env.now < score_end:
                until = min(last_alert() + GUARD_MS, score_end)
                if until <= env.now:
                    break
                wait = until - env.now
                answer.held_ms += wait
                yield env.timeout(wait)
        if env.now >= score_end:
            break
        answer.offered.append(send())


def run_trial(build, scenario, seed):
    p = Point(scenario.preset, ORDINARY_NODES + scenario.sensors, HOPS, 3, 4, 4)
    sim = build(p, seed, window_ms=SCORE_MS + DEADLINE_MS)
    env = sim.get_env()
    nodes = sim.mutated_state.nodes
    station = nodes[HOPS]
    score_end = ASK_MS + SCORE_MS
    query_seq = None
    query_ms = None
    last_alert_rx = float("-inf")
    alert_offers = {}
    answer = Answer()

    def originate(node, size, reliable):
        packet = node.enqueue(size, reliable)
        if reliable:
            env.process(node.retry_broadcast(packet))
        return packet.seq

    def observe(receiver, packet):
        nonlocal last_alert_rx, query_ms
        if receiver != HOPS or env.now >= score_end:
            return
        if packet.seq == query_seq and query_ms is None:
            query_ms = env.now - ASK_MS
            if scenario.mode != "alerts-only":
                env.process(offer_answer(env, scenario.mode, lambda: last_alert_rx,
                                         lambda: originate(station, PART_BYTES, True), answer, score_end))
        elif packet.seq in alert_offers:
            offer, already_seen = alert_offers[packet.seq]
            if not already_seen:
                alert_offers[packet.seq] = offer, True
                last_alert_rx = env.now

    def query():
        nonlocal query_seq
        yield env.timeout(ASK_MS)
        query_seq = originate(nodes[0], QUERY_BYTES, True)

    def sensor_offers():
        for when, sender in schedule_alerts(scenario.sensors, scenario.rate_per_min, seed):
            yield env.timeout(when - env.now)
            seq = originate(nodes[sender], ALERT_BYTES, False)
            alert_offers[seq] = when, False

    def background():
        chat = Scenario("cost", scenario.preset, ORDINARY_NODES, HOPS, "busy")
        for when, sender, _receiver in schedule_chat(chat, seed, sim.conf.SIMTIME):
            yield env.timeout(when - env.now)
            originate(nodes[sender], CHAT_BYTES, False)

    sim.receive_listener = observe
    env.process(query())
    env.process(sensor_offers())
    env.process(background())
    sim.run_simulation()

    answer_sequences = set(answer.offered)
    first_receipt = {}
    answer_air = alert_air = total_air = 0.0
    intervals = []
    for packet in sim.mutated_state.packets:
        seq = packet.seq
        if seq in answer_sequences and packet.receivedAtN[0]:
            first_receipt[seq] = min(first_receipt.get(seq, packet.endTime), packet.endTime)
        if seq in alert_offers and packet.receivedAtN[HOPS]:
            first_receipt[seq] = min(first_receipt.get(seq, packet.endTime), packet.endTime)
        left = max(packet.startTime, ASK_MS)
        right = min(packet.endTime, score_end)
        if left >= right:
            continue
        intervals.append((left, right))
        airtime = right - left
        total_air += airtime
        if seq in answer_sequences:
            answer_air += airtime
        if seq in alert_offers:
            alert_air += airtime

    alerts = []
    for seq, (offered, _seen) in alert_offers.items():
        received = first_receipt.get(seq)
        alerts.append(received - offered if received is not None and received - offered <= DEADLINE_MS else None)
    answers = [None] * 4
    for i, seq in enumerate(answer.offered):
        received = first_receipt.get(seq)
        if received is not None and received < score_end:
            answers[i] = received - ASK_MS

    return dict(vars(scenario), evidence="simulated radio", seed=seed, query_ms=query_ms,
                alert_delays_ms=alerts, answer_arrivals_ms=answers, airtime_ms=total_air,
                answer_airtime_ms=answer_air, alert_airtime_ms=alert_air,
                busy_fraction=union_airtime(intervals) / SCORE_MS, parts_offered=len(answer.offered),
                held_ms=answer.held_ms)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulator", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=32)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--shard", type=int, default=0)
    args = parser.parse_args()
    if args.repetitions < 1 or not 0 <= args.shard < args.shards:
        parser.error("Use positive repetitions and a valid zero-based shard")
    logging.disable(logging.CRITICAL)
    load_simulator(args.simulator)
    selected = list(cases())[args.shard::args.shards]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with experiment("unit-fixes"):
        build = make_engine(builder=True, topology_factory=topology)
        with args.output.open("w", encoding="utf-8", newline="\n") as output:
            for index, scenario in enumerate(selected, 1):
                for seed in range(FIRST_SEED, FIRST_SEED + args.repetitions):
                    output.write(json.dumps(run_trial(build, scenario, seed), separators=(",", ":")) + "\n")
                output.flush()
                print(f"simulated radio: {index}/{len(selected)} {scenario}", flush=True)


if __name__ == "__main__":
    main()
