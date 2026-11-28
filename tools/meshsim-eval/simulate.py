"""Seeded BASTION responder study using Meshtasticator's discrete-event PHY/MAC."""

import argparse
from collections import deque
import copy
from dataclasses import dataclass
from functools import cache
import json
import logging
from pathlib import Path
import random
import subprocess
import sys
from unittest.mock import patch

PIN = "17ceb8231079d87b070abc6132181e4c6b20202d"
PRESETS = {"LongFast": "LONG_FAST", "MediumFast": "MEDIUM_FAST"}
NODE_COUNTS = (5, 10, 20, 30)
LINKS = range(1, 7)
PART_COUNTS = range(1, 5)
GAPS_S = (2, 4, 8)
ASK_MS = 5_000
WINDOW_MS = 60_000
COOLDOWN_MS = 20_000
CHAT_PERIOD_MS = 300_000
CHAT_BYTES = 40
QUERY_BYTES = 32
PART_BYTES = 200
LAYER_SPACING_M = 1300
DEFAULT_HOP_LIMIT = 3
FIRST_SEED = 24000


@dataclass(frozen=True)
class Point:
    preset: str
    nodes: int
    hops: int
    hop_limit: int
    gap_s: int
    parts: int


def points():
    for preset in PRESETS:
        for nodes in NODE_COUNTS:
            for hops in LINKS:
                if nodes <= hops:
                    continue
                limits = (DEFAULT_HOP_LIMIT, hops - 1) if hops > 4 else (DEFAULT_HOP_LIMIT,)
                for limit in limits:
                    for gap in GAPS_S:
                        for parts in PART_COUNTS:
                            yield Point(preset, nodes, hops, limit, gap, parts)


class Responder:
    """Represent the accepted-request cooldown and serial application sends."""

    def __init__(self, env, parts, gap_ms, send):
        from simpy import Store

        self.env = env
        self.parts = parts
        self.gap_ms = gap_ms
        self.send = send
        self.accepted_at = {}
        self.pending = Store(env)
        env.process(self.run())

    def offer(self, sender):
        now = self.env.now
        last = self.accepted_at.get(sender)
        if last is not None and now - last < COOLDOWN_MS:
            return False
        self.accepted_at[sender] = now
        self.pending.put(sender)
        return True

    def run(self):
        while True:
            sender = yield self.pending.get()
            for part in range(1, self.parts + 1):
                if part > 1:
                    yield self.env.timeout(self.gap_ms)
                self.send(sender, part)


def shortest_path(adjacency, start, end):
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        node, distance = queue.popleft()
        if node == end:
            return distance
        for neighbor in adjacency[node] - seen:
            seen.add(neighbor)
            queue.append((neighbor, distance + 1))
    return None


def union_airtime(intervals):
    duration = 0.0
    previous_end = 0.0
    for start, end in sorted(intervals):
        duration += max(0.0, end - max(start, previous_end))
        previous_end = max(previous_end, end)
    return duration


def load_simulator(path, *, builder=False):
    path = path.resolve()
    revision = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True)
    status = subprocess.check_output(
        ["git", "-C", str(path), "status", "--porcelain", "--untracked-files=no"], text=True
    )
    if revision.strip() != PIN or status.strip():
        raise ValueError(f"Expected unchanged Meshtasticator at {PIN}: {path}")
    sys.path.insert(0, str(path))
    return make_engine(builder=builder)


def make_engine(*, builder=False, topology_factory=None):
    from lib import discrete_event_sim as upstream, phy
    from lib.config import Config
    from lib.mac import get_retransmission_msec
    from lib.node import MESHTASTIC_ROLE, MeshNode, NodeConfig
    from lib.packet import MeshMessage, MeshPacket, NODENUM_BROADCAST
    from lib.point import Point as RadioPosition

    class TrialConfig(Config):
        def __deepcopy__(self, memo):
            # Native initialization changes only scalar fields, and each trial has its own copy.
            return copy.copy(self)

    @cache
    def setup(preset, nodes, hops, limit, window_ms):
        conf = TrialConfig()
        conf.MODEM_PRESET = PRESETS[preset]
        conf.FREQ = conf.REGION["freq_start"] + conf.current_preset["bw"] * conf.CHANNEL_NUM
        conf.NR_NODES = nodes
        conf.SIMTIME = ASK_MS + window_ms
        conf.MODEL_ASYMMETRIC_LINKS = False
        conf.MOVEMENT_ENABLED = False
        conf.COLLISION_DUE_TO_INTERFERENCE = False
        # Native CAD compares an integer [0, 9] with <=; zero still adds random deferrals.
        conf.INTERFERENCE_LEVEL = -0.1

        if topology_factory is not None:
            # The native cache symmetrizes loss. Unequal heights need directional PHY.
            conf.ENABLE_CONNECTIVITY_MAP = False
            return conf, topology_factory(conf, nodes, hops, limit)

        configs = []
        for node_id in range(nodes):
            layer = node_id % (hops + 1)
            offset = 30 * (node_id // (hops + 1))
            pos = RadioPosition(LAYER_SPACING_M * layer, offset, conf.HM)
            hop_limit = limit if node_id in (0, hops) else DEFAULT_HOP_LIMIT
            role = MESHTASTIC_ROLE.CLIENT if node_id <= hops else MESHTASTIC_ROLE.CLIENT_MUTE
            configs.append(NodeConfig(node_id, pos, CHAT_PERIOD_MS, conf.PTX, conf.FREQ,
                                      role=role, hop_limit=hop_limit))
        return conf, configs

    connectivity = {}

    class TrialSim(upstream.DiscreteEventSim):
        def initialize_connectivity_map(self):
            key = (self.conf.MODEM_PRESET, self.conf.NR_NODES, self.responder_id)
            if key not in connectivity:
                super().initialize_connectivity_map()
                matrix = self.mutated_state.baseline_pathloss_matrix
                sensitivity = self.conf.current_preset["sensitivity"]
                if topology_factory is None:
                    decode = {
                        tx: {rx for rx, loss in enumerate(row)
                             if loss is not None and self.conf.PTX - loss >= sensitivity}
                        for tx, row in enumerate(matrix)
                    }
                else:
                    decode = {
                        tx.node_id: {
                            rx.node_id for rx in self.node_configs
                            if tx.role != MESHTASTIC_ROLE.CLIENT_MUTE and rx.node_id != tx.node_id
                            and tx.compute_rssi_and_pathloss_to(rx, self.conf)[0] >= sensitivity
                        }
                        for tx in self.node_configs
                    }
                outbound = shortest_path(decode, 0, self.responder_id)
                inbound = shortest_path(decode, self.responder_id, 0)
                if None in (outbound, inbound) or (topology_factory is None and outbound != self.responder_id):
                    raise ValueError(f"Topology does not realize the requested path: {key}")
                connectivity[key] = (self.mutated_state.connectivity_map.copy(), matrix,
                                     self.data_tracking.totalPairs, self.data_tracking.totalLinks,
                                     self.data_tracking.noLinks, outbound, inbound)
            graph, matrix, pairs, links, missing, self.query_path_links, self.answer_path_links = connectivity[key]
            self.path_links = max(self.query_path_links, self.answer_path_links)
            self.mutated_state.connectivity_map.update(graph)
            self.mutated_state.baseline_pathloss_matrix[:] = matrix
            self.data_tracking.totalPairs = pairs
            self.data_tracking.totalLinks = links
            self.data_tracking.noLinks = missing

    class TrialNode(MeshNode):
        def enqueue(self, length, want_ack, first=None, retries=None):
            if first is None:
                seq = self.messageSeq.get()
                gen_time = self.env.now
                self.messages.append(MeshMessage(self.nodeid, NODENUM_BROADCAST, gen_time, seq))
            else:
                seq, gen_time = first.seq, first.genTime
            packet = MeshPacket(self.conf, self.nodes, self.nodeid, NODENUM_BROADCAST, self.nodeid,
                                length, seq, gen_time, want_ack, False, None, self.env.now,
                                self.connectivity_map, self.baseline_pathloss_matrix)
            if retries is not None:
                packet.retransmissions = retries
            self.packets.append(packet)
            self.env.process(self.transmit(packet))
            return packet

        def retry_broadcast(self, packet):
            # Native ReliableRouter timing, implicit rebroadcast ACK, and retry budget.
            for remaining in reversed(range(self.conf.maxRetransmission)):
                yield self.env.timeout(get_retransmission_msec(self, packet))
                if any(p.origTxNodeId == self.nodeid and p.seq == packet.seq and p.ackReceived
                       for p in self.packets):
                    break
                self.enqueue(packet.packetLen, True, packet, remaining)

        def generate_message(self):
            if self.trial.chat_period_ms is None or self.nodeid in (0, self.trial.responder_id):
                return
            if topology_factory is not None and self.is_router:
                return
            while True:
                yield self.env.timeout(self.nodeRng.expovariate(1 / self.trial.chat_period_ms))
                self.enqueue(CHAT_BYTES, False)
                if self.env.now >= ASK_MS:
                    self.trial.offered_chat += 1

        def was_seen_recently(self, packet, ownTransmit=False):
            super().was_seen_recently(packet, ownTransmit)
            if ownTransmit:
                return
            trial = self.trial
            if trial.receive_listener is not None:
                trial.receive_listener(self.nodeid, packet)
            elif self.nodeid == trial.responder_id and packet.seq == trial.query_seq and trial.query_time is None:
                trial.query_time = self.env.now
                trial.responder.offer(0)

    def create_trial(point, seed, chat_period_ms=None, window_ms=WINDOW_MS, *, native_pipe=False):
        conf, configs = setup(point.preset, point.nodes, point.hops, point.hop_limit, window_ms)
        conf.SEED = seed
        random.seed(seed)
        phy.conf = conf  # Native MAC slot time uses this module-level reference.
        sim = TrialSim.__new__(TrialSim)
        sim.responder_id = point.hops
        with patch.object(upstream, "MeshNode", TrialNode):
            sim.__init__(conf, configs)
        if not native_pipe:
            pipe = sim.mutated_state.bc_pipe

            def finish_receive(packet):
                yield pipe.env.timeout(packet.timeOnAir)
                for i, receiver in enumerate(pipe.pipes):
                    if packet.sensedByN[i]:
                        receiver.put(packet)

            def broadcast_sensed(packet):
                # Native receive does nothing at unsensed nodes. The native transmitter
                # does not await the pipe's return value.
                pipe.env.process(finish_receive(packet))
                for i, receiver in enumerate(pipe.pipes):
                    if packet.sensedByN[i]:
                        receiver.put(packet)

            pipe.put = broadcast_sensed
        sim.chat_period_ms = chat_period_ms
        sim.offered_chat = 0
        sim.query_seq = None
        sim.query_time = None
        sim.receive_listener = None
        for node in sim.mutated_state.nodes:
            node.trial = sim
            node.nodeRng.seed((seed << 8) + node.nodeid)
        return sim

    def run(point, seed, chat_period_ms=CHAT_PERIOD_MS, window_ms=WINDOW_MS, *, native_pipe=False):
        sim = create_trial(point, seed, chat_period_ms, window_ms, native_pipe=native_pipe)
        env = sim.get_env()
        asker = sim.mutated_state.nodes[0]
        responder = sim.mutated_state.nodes[point.hops]
        seq_to_part = {}

        def send(_sender, part):
            packet = responder.enqueue(PART_BYTES, True)
            seq_to_part[packet.seq] = part - 1
            env.process(responder.retry_broadcast(packet))

        def query():
            yield env.timeout(ASK_MS)
            packet = asker.enqueue(QUERY_BYTES, True)
            sim.query_seq = packet.seq
            env.process(asker.retry_broadcast(packet))

        sim.responder = Responder(env, point.parts, point.gap_s * 1000, send)
        env.process(query())
        sim.run_simulation()
        arrivals = [None] * point.parts
        intervals = []
        airtime = answer_airtime = origin_airtime = 0.0
        collisions = sensed = 0
        for packet in sim.mutated_state.packets:
            start = max(packet.startTime, ASK_MS)
            end = min(packet.endTime, sim.conf.SIMTIME)
            if end <= start:
                continue
            intervals.append((start, end))
            duration = end - start
            airtime += duration
            collisions += sum(packet.collidedAtN)
            sensed += sum(sensed or collided for sensed, collided
                          in zip(packet.sensedByN, packet.collidedAtN))
            part = seq_to_part.get(packet.seq)
            if part is not None:
                answer_airtime += duration
                if packet.txNodeId == responder.nodeid:
                    origin_airtime += duration
                if packet.receivedAtN[0]:
                    at = packet.endTime - ASK_MS
                    if arrivals[part] is None or at < arrivals[part]:
                        arrivals[part] = at
        return dict(vars(point), seed=seed, query_delivered=sim.query_time is not None,
                    ask_to_responder_ms=None if sim.query_time is None else sim.query_time - ASK_MS,
                    arrivals_ms=arrivals, airtime_ms=airtime, answer_airtime_ms=answer_airtime,
                    answer_origin_airtime_ms=origin_airtime, utilization=union_airtime(intervals) / window_ms,
                    collisions=collisions, sensed=sensed, offered_chat=sim.offered_chat)

    return create_trial if builder else run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulator", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=200)
    parser.add_argument("--preset", choices=PRESETS)
    parser.add_argument("--nodes", type=int, choices=NODE_COUNTS)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--shard", type=int, default=0)
    args = parser.parse_args()
    if args.repetitions < 1:
        parser.error("--repetitions must be positive")
    if not 0 <= args.shard < args.shards:
        parser.error("--shard must be zero-based and smaller than --shards")
    logging.disable(logging.CRITICAL)
    run = load_simulator(args.simulator)
    selected = [point for point in points()
                if args.preset in (None, point.preset) and args.nodes in (None, point.nodes)]
    selected = selected[args.shard::args.shards]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as output:
        for index, point in enumerate(selected, 1):
            for seed in range(FIRST_SEED, FIRST_SEED + args.repetitions):
                output.write(json.dumps(run(point, seed), separators=(",", ":")) + "\n")
            output.flush()
            print(f"simulated radio: {index}/{len(selected)} {point}", flush=True)


if __name__ == "__main__":
    main()
