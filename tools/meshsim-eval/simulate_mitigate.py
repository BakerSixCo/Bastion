"""Compare responder-only changes on fixed LongFast query paths in simulated radio."""

import argparse
from dataclasses import dataclass, field
from itertools import product
import json
import logging
from pathlib import Path

from simulate import ASK_MS, CHAT_PERIOD_MS, FIRST_SEED, NODE_COUNTS, QUERY_BYTES
from simulate import Point, load_simulator, make_engine, union_airtime
from validate_sim import experiment

WINDOW_MS = 240_000
ECHO_TIMEOUT_MS = 30_000


@dataclass(frozen=True)
class Candidate:
    name: str
    frame_sizes: tuple[int, ...]
    gap_s: int = 0
    echo: bool = False


CANDIDATES = tuple(
    Candidate(f"{parts}x200-gap{gap}", (200,) * parts, gap)
    for parts, gap in product((4, 2), (4, 8, 16, 30, 60))
) + (
    Candidate("4x200-echo", (200,) * 4, echo=True),
    Candidate("2x200-echo", (200,) * 2, echo=True),
) + tuple(Candidate(f"1x{size}", (size,)) for size in (80, 120, 160, 200))


@dataclass
class Offers:
    by_sequence: dict[int, int] = field(default_factory=dict)
    echo_timeouts: int = 0


def send_parts(env, candidate, send, echoes, offers):
    for index, size in enumerate(candidate.frame_sizes):
        if index and not candidate.echo:
            yield env.timeout(candidate.gap_s * 1000)
        sequence = send(size)
        offers.by_sequence[sequence] = index
        if candidate.echo and index < len(candidate.frame_sizes) - 1:
            echoed = echoes[sequence] = env.event()
            yield echoed | env.timeout(ECHO_TIMEOUT_MS)
            if not echoed.triggered:
                offers.echo_timeouts += 1
                return


def run_trial(build, point, candidate, seed, window_ms=WINDOW_MS, chat_period_ms=CHAT_PERIOD_MS):
    sim = build(point, seed, window_ms=window_ms, chat_period_ms=chat_period_ms)
    env = sim.get_env()
    nodes = sim.mutated_state.nodes
    asker = nodes[0]
    station = nodes[point.hops]
    offers = Offers()
    echoes = {}

    def originate(node, size):
        packet = node.enqueue(size, True)
        env.process(node.retry_broadcast(packet))
        return packet.seq

    def observe(receiver, packet):
        if receiver != station.nodeid:
            return
        if packet.seq == sim.query_seq and sim.query_time is None:
            sim.query_time = env.now
            env.process(send_parts(env, candidate, lambda size: originate(station, size), echoes, offers))
        elif (packet.seq in echoes and packet.origTxNodeId == station.nodeid
              and packet.txNodeId != station.nodeid and not packet.isAck):
            event = echoes[packet.seq]
            if not event.triggered:
                event.succeed()

    def query():
        yield env.timeout(ASK_MS)
        sim.query_seq = originate(asker, QUERY_BYTES)

    sim.receive_listener = observe
    env.process(query())
    sim.run_simulation()
    arrivals = [None] * len(candidate.frame_sizes)
    intervals = []
    all_air = answer_air = origin_air = 0.0
    collision_count = sensed_count = 0
    for packet in sim.mutated_state.packets:
        start = max(packet.startTime, ASK_MS)
        end = min(packet.endTime, sim.conf.SIMTIME)
        if end <= start:
            continue
        intervals.append((start, end))
        airtime = end - start
        all_air += airtime
        collision_count += sum(packet.collidedAtN)
        sensed_count += sum(heard or collision for heard, collision
                            in zip(packet.sensedByN, packet.collidedAtN))
        index = offers.by_sequence.get(packet.seq)
        if index is None:
            continue
        answer_air += airtime
        if packet.txNodeId == station.nodeid:
            origin_air += airtime
        if packet.receivedAtN[asker.nodeid]:
            arrival = packet.endTime - ASK_MS
            if arrivals[index] is None or arrival < arrivals[index]:
                arrivals[index] = arrival

    return dict(vars(point), candidate=candidate.name, evidence="simulated radio", seed=seed,
                window_ms=window_ms, frame_sizes=candidate.frame_sizes, parts_offered=len(offers.by_sequence),
                echo_timeouts=offers.echo_timeouts, query_delivered=sim.query_time is not None,
                ask_to_responder_ms=None if sim.query_time is None else sim.query_time - ASK_MS,
                arrivals_ms=arrivals, airtime_ms=all_air, answer_airtime_ms=answer_air,
                answer_origin_airtime_ms=origin_air, utilization=union_airtime(intervals) / window_ms,
                collisions=collision_count, sensed=sensed_count, offered_chat=sim.offered_chat)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulator", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=64)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--shard", type=int, default=0)
    args = parser.parse_args()
    if args.repetitions < 1 or not 0 <= args.shard < args.shards:
        parser.error("Use positive repetitions and a valid zero-based shard")
    logging.disable(logging.CRITICAL)
    load_simulator(args.simulator)
    cases = list(product(NODE_COUNTS, (3, 4), CANDIDATES))[args.shard::args.shards]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with experiment("unit-fixes"):
        build = make_engine(builder=True)
        with args.output.open("w", encoding="utf-8", newline="\n") as output:
            for index, (nodes, links, candidate) in enumerate(cases, 1):
                point = Point("LongFast", nodes, links, 3, candidate.gap_s, len(candidate.frame_sizes))
                for seed in range(FIRST_SEED, FIRST_SEED + args.repetitions):
                    output.write(json.dumps(run_trial(build, point, candidate, seed), separators=(",", ":")) + "\n")
                output.flush()
                print(f"simulated radio: {index}/{len(cases)} nodes={nodes} links={links} {candidate.name}",
                      flush=True)


if __name__ == "__main__":
    main()
