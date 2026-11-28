"""Estimate simulated radio airtime, bystander delay, and responder cooldown effects."""

import argparse
from dataclasses import asdict, dataclass, field
from itertools import product
import json
import logging
from pathlib import Path
import random

from simulate import ASK_MS, CHAT_BYTES, COOLDOWN_MS, NODE_COUNTS, PART_BYTES, PRESETS
from simulate import QUERY_BYTES, Point, load_simulator, union_airtime

SECOND = 1000
LOADS = {"light": 300_000, "busy": 120_000}
FORMS = {"card": (PART_BYTES,) * 4, "menu": (100,), "nav": (80,)}
GAP_MS = 4 * SECOND
WAIT_MS = 60 * SECOND
COST_MS = 180 * SECOND
CHAT_DEADLINE_MS = 30 * SECOND
BURST_MS = 120 * SECOND
BURST_OFFER_MS = 90 * SECOND
BURST_PERIOD_MS = 4 * SECOND
QUEUE_CAPACITY = 3
FIRST_SEED = 27000


@dataclass(frozen=True)
class Scenario:
    study: str
    preset: str
    nodes: int
    hops: int
    load: str
    hop_limit: int = 3
    form: str = "card"
    askers: int = 1
    cooldown_s: int = COOLDOWN_MS // SECOND

    def radio_point(self):
        return Point(self.preset, self.nodes, self.hops, self.hop_limit, GAP_MS // SECOND,
                     len(FORMS[self.form]))


@dataclass
class Answer:
    sender: int
    time: float
    query_time: float | None = None
    packets: list = field(default_factory=list)
    started: float | None = None


def scenarios():
    for preset, nodes, load in product(PRESETS, NODE_COUNTS, LOADS):
        yield Scenario("cost", preset, nodes, 3, load)
        for links, form in product(range(1, min(7, nodes)), FORMS):
            yield Scenario("wait", preset, nodes, links, load, max(3, links - 1), form)
    for preset, askers, cooldown in product(PRESETS, (1, 4), (0, 20)):
        yield Scenario("burst", preset, 20, 2, "busy", askers=askers, cooldown_s=cooldown)


def schedule_chat(scenario, seed, end_ms):
    peers = [i for i in range(scenario.nodes) if i not in (0, scenario.hops)]
    events = []
    for sender in peers:
        time_rng = random.Random((seed << 9) + sender)
        target_rng = random.Random((seed << 9) + 128 + sender)
        recipients = [peer for peer in peers if peer != sender]
        t = time_rng.expovariate(1 / LOADS[scenario.load])
        while t < end_ms:
            events.append((t, sender, target_rng.choice(recipients)))
            t += time_rng.expovariate(1 / LOADS[scenario.load])
    return sorted(events)


def schedule_asks(scenario):
    if scenario.study == "wait":
        return [(ASK_MS, 0)], WAIT_MS, 0
    if scenario.study == "cost":
        return [(ASK_MS + i * SECOND, 0) for i in (15, 75, 135)], COST_MS, CHAT_DEADLINE_MS
    askers = [i * (scenario.hops + 1) for i in range(scenario.askers)]
    asks = [(ASK_MS + t + i * 350, sender)
            for t in range(0, BURST_OFFER_MS, BURST_PERIOD_MS) for i, sender in enumerate(askers)
            if t + i * 350 < BURST_OFFER_MS]
    return asks, BURST_MS, 0


class ResponderQueue:
    """One serial worker with three waiting slots and a cooldown per decoded sender."""

    def __init__(self, env, cooldown_ms, frame_sizes, send):
        from simpy import Store

        self.env = env
        self.queue = Store(env, capacity=QUEUE_CAPACITY)
        self.cooldown_ms = cooldown_ms
        self.frame_sizes = frame_sizes
        self.send = send
        self.last = {}
        self.accepted = self.cooldown_rejected = self.queue_rejected = 0
        env.process(self.work())

    def offer(self, answer):
        now = self.env.now
        last = self.last.get(answer.sender)
        if last is not None and now - last < self.cooldown_ms:
            self.cooldown_rejected += 1
            return
        self.last[answer.sender] = now
        if len(self.queue.items) >= self.queue.capacity:
            self.queue_rejected += 1
            return
        self.queue.put(answer)
        self.accepted += 1

    def work(self):
        while True:
            answer = yield self.queue.get()
            answer.started = self.env.now
            for i, size in enumerate(self.frame_sizes):
                if i:
                    yield self.env.timeout(GAP_MS)
                answer.packets.append(self.send(answer.sender, size))


def run_trial(build, scenario, seed, enabled=True):
    schedule, score_ms, drain_ms = schedule_asks(scenario)
    score_end = ASK_MS + score_ms
    end = score_end + drain_ms
    sim = build(scenario.radio_point(), seed, window_ms=score_ms + drain_ms)
    env = sim.get_env()
    nodes = sim.mutated_state.nodes
    station = nodes[scenario.hops]
    query_by_seq = {}
    chat = []
    targets = {}
    answer_ids = set()

    def enqueue(node, size, retry):
        packet = node.enqueue(size, retry)
        if retry:
            env.process(node.retry_broadcast(packet))
        return packet.seq

    def send_answer(sender, size):
        seq = enqueue(station, size, True)
        answer_ids.add(seq)
        targets[seq] = sender
        return seq

    responder = ResponderQueue(env, scenario.cooldown_s * SECOND, FORMS[scenario.form], send_answer)

    def observe(receiver, packet):
        if receiver != station.nodeid:
            return
        ask = query_by_seq.get(packet.seq)
        if ask is None or ask.query_time is not None:
            return
        ask.query_time = env.now
        if enabled:
            responder.offer(ask)

    sim.receive_listener = observe

    def send_chat():
        for when, sender, receiver in schedule_chat(scenario, seed, end):
            yield env.timeout(max(0, when - env.now))
            seq = enqueue(nodes[sender], CHAT_BYTES, False)
            if ASK_MS <= when < score_end:
                targets[seq] = receiver
                chat.append((seq, when))

    def send_asks():
        for when, sender in schedule:
            yield env.timeout(max(0, when - env.now))
            seq = enqueue(nodes[sender], QUERY_BYTES, True)
            query_by_seq[seq] = Answer(sender, env.now)

    env.process(send_chat())
    env.process(send_asks())
    sim.run_simulation()

    receipts = {}
    intervals = []
    answer_origin = answer_mesh = 0.0
    for packet in sim.mutated_state.packets:
        seq = packet.seq
        receiver = targets.get(seq)
        if receiver is not None and packet.receivedAtN[receiver]:
            receipts[seq] = min(receipts.get(seq, packet.endTime), packet.endTime)
        left = max(packet.startTime, ASK_MS)
        right = min(packet.endTime, score_end)
        if left < right:
            intervals.append((left, right))
            if seq in answer_ids:
                answer_mesh += right - left
                if packet.txNodeId == station.nodeid:
                    answer_origin += right - left

    answers = list(query_by_seq.values())
    expected = len(FORMS[scenario.form])
    completed = 0
    answered_by_deadline = []
    for ask in answers:
        arrivals = [receipts[seq] - ask.time for seq in ask.packets
                    if seq in receipts and receipts[seq] < score_end]
        answered_by_deadline.append(arrivals)
        completed += len(arrivals) == expected

    if scenario.study == "wait":
        answer = answers[0]
        arrivals = answered_by_deadline[0]
        return {"parts": expected, "received_parts": len(arrivals),
                "query_delivered": answer.query_time is not None,
                "last_seen_s": max(arrivals) / SECOND if arrivals else None,
                "complete_s": max(arrivals) / SECOND if completed else None}

    common = {
        "asks": len(answers),
        "queries_received": sum(ask.query_time is not None and ask.query_time < score_end for ask in answers),
        "answers_started": sum(ask.started is not None and ask.started < score_end for ask in answers),
        "completed": completed,
        "busy_fraction": union_airtime(intervals) / score_ms,
        "responder_duty": answer_origin / score_ms,
        "answer_origin_s": answer_origin / SECOND,
        "answer_mesh_s": answer_mesh / SECOND,
    }
    if scenario.study == "cost":
        common["chat_delays_s"] = [
            (receipts[seq] - offered) / SECOND
            if seq in receipts and receipts[seq] - offered <= CHAT_DEADLINE_MS else None
            for seq, offered in chat
        ]
    else:
        common.update(accepted=responder.accepted, cooldown_rejected=responder.cooldown_rejected,
                      queue_rejected=responder.queue_rejected)
    return common


def evaluate(build, scenario, seed):
    row = dict(asdict(scenario), evidence="simulated radio", seed=seed)
    if scenario.study == "cost":
        row["off"] = run_trial(build, scenario, seed, enabled=False)
        row["on"] = run_trial(build, scenario, seed)
        if len(row["off"]["chat_delays_s"]) != len(row["on"]["chat_delays_s"]):
            raise ValueError("Paired cost trials saw different offered chat")
    else:
        row.update(run_trial(build, scenario, seed))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulator", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=32)
    parser.add_argument("--study", choices=("cost", "wait", "burst"))
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--shard", type=int, default=0)
    args = parser.parse_args()
    if args.repetitions < 1 or not 0 <= args.shard < args.shards:
        parser.error("Use positive repetitions and a valid zero-based shard")
    logging.disable(logging.CRITICAL)
    build = load_simulator(args.simulator, builder=True)
    points = [point for point in scenarios() if args.study in (None, point.study)]
    points = points[args.shard::args.shards]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as stream:
        for index, point in enumerate(points, 1):
            for seed in range(FIRST_SEED, FIRST_SEED + args.repetitions):
                stream.write(json.dumps(evaluate(build, point, seed), separators=(",", ":")) + "\n")
            stream.flush()
            print(f"simulated radio · {index}/{len(points)} · {point}", flush=True)


if __name__ == "__main__":
    main()
