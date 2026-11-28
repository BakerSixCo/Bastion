"""One-at-a-time assumption checks for LongFast, using pinned Meshtasticator."""

import argparse
from contextlib import ExitStack
from itertools import product
import json
import logging
from pathlib import Path
from unittest.mock import patch

from simulate import FIRST_SEED, NODE_COUNTS, WINDOW_MS, Point, load_simulator, make_engine
from simulate import union_airtime

MODELS = (
    "native", "airtime-cr", "relay-half", "relay-double", "cca-local-union", "collision-ms",
    "capture-3db", "capture-12db", "no-source-retries", "duty10", "unit-fixes", "unit-fixes-120s",
    "preserve-first-relay",
)
LOCAL_WINDOW_MS = 60_000
DUTY_STRESS = 0.10


def points():
    for nodes, hops, parts in product(NODE_COUNTS, (3, 4), (1, 4)):
        yield Point("LongFast", nodes, hops, 3, 4, parts)


def explicit_cr_airtime(native):
    def airtime(conf, sf, cr, length, bw):
        # Config stores the denominator, while native airtime adds 4 to its CR argument.
        return native(conf, sf, cr - 4, length, bw)
    return airtime


def collision_milliseconds(conf, env, incoming, ongoing):
    preamble_ms = (2 ** incoming.sf / incoming.bw) * (conf.NPREAM - 5) * 1000
    return env.now + preamble_ms < ongoing.endTime


def capture_rule(threshold):
    def capture(incoming, existing, receiver):
        delta = incoming.rssiAtN[receiver] - existing.rssiAtN[receiver]
        if abs(delta) < threshold:
            return incoming, existing
        return (incoming,) if delta < 0 else (existing,)
    return capture


def local_channel_union(original):
    def measured_delay(node, *args):
        now = node.env.now
        if not now:
            return original(node, *args)
        left = max(0.0, now - LOCAL_WINDOW_MS)
        heard = (
            (max(left, p.startTime), min(now, p.endTime))
            for p in node.packets
            if p.endTime > left and p.startTime < now and p.endTime > p.startTime
            and (p.txNodeId == node.nodeid or p.detectedByN[node.nodeid])
        )
        estimate = union_airtime(heard) / (now - left)
        previous = node.airUtilization
        try:
            # The native signature uses the cumulative counter divided by elapsed time.
            node.airUtilization = estimate * now
            return original(node, *args)
        finally:
            node.airUtilization = previous
    return measured_delay


def default_retries(original, count):
    def initialize(conf):
        original(conf)
        conf.maxRetransmission = count
    return initialize


def preserve_first_relay(original):
    def cancel(station, packet):
        if packet.origTxNodeId != station.nodeid and not packet.isAck:
            already_forwarded = any(
                old.seq == packet.seq and old.txNodeId == station.nodeid and old.endTime > old.startTime
                for old in station.packets
            )
            if not already_forwarded:
                return False
        return original(station, packet)
    return cancel


def duty_stress(original):
    def transmit(node, packet):
        from simpy import Resource

        if not hasattr(node, "stress_gate"):
            node.stress_gate = Resource(node.env, 1)
            node.stress_next_ms = 0
        with node.stress_gate.request() as request:
            yield request
            wait = max(0, node.stress_next_ms - node.env.now)
            if wait:
                yield node.env.timeout(wait)
            yield from original(node, packet)
            if packet.endTime > packet.startTime:
                after = packet.timeOnAir * (1 / DUTY_STRESS - 1)
                node.stress_next_ms = packet.endTime + after
    return transmit


def experiment(model):
    from lib import mac, node, packet, phy
    from lib.config import Config

    options = ExitStack()
    if model in ("airtime-cr", "unit-fixes", "unit-fixes-120s"):
        fixed_airtime = explicit_cr_airtime(phy.airtime)
        for namespace in (phy, mac, node, packet):
            options.enter_context(patch.object(namespace, "airtime", fixed_airtime))
    if model.startswith("relay-"):
        old_delay = mac.get_tx_delay_msec_weighted
        scale = 0.5 if model == "relay-half" else 2.0

        def relay_delay(station, rssi):
            return scale * old_delay(station, rssi)

        options.enter_context(patch.object(mac, "get_tx_delay_msec_weighted", relay_delay))
    if model == "cca-local-union":
        for name in ("get_tx_delay_msec", "get_retransmission_msec"):
            options.enter_context(patch.object(mac, name, local_channel_union(getattr(mac, name))))
    if model in ("collision-ms", "unit-fixes", "unit-fixes-120s"):
        options.enter_context(patch.object(phy, "timing_collision", collision_milliseconds))
    if model.startswith("capture-"):
        threshold = 3 if model == "capture-3db" else 12
        options.enter_context(patch.object(phy, "power_collision", capture_rule(threshold)))
    if model == "no-source-retries":
        options.enter_context(patch.object(Config, "__init__", default_retries(Config.__init__, 0)))
    if model == "preserve-first-relay":
        native_cancel = node.MeshNode.perhaps_cancel_dupe
        options.enter_context(patch.object(node.MeshNode, "perhaps_cancel_dupe",
                                           preserve_first_relay(native_cancel)))
    if model == "duty10":
        options.enter_context(patch.object(node.MeshNode, "transmit", duty_stress(node.MeshNode.transmit)))
    return options


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulator", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=64)
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--shard", type=int, default=0)
    args = parser.parse_args()
    if args.repetitions < 1 or not 0 <= args.shard < args.shards:
        parser.error("Use positive repetitions and a valid zero-based shard")
    logging.disable(logging.CRITICAL)
    load_simulator(args.simulator)
    all_points = list(product(MODELS, points()))
    chosen = [(model, point) for model, point in all_points if args.model in (None, model)]
    chosen = chosen[args.shard::args.shards]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as stream:
        for model in MODELS:
            targets = [point for choice, point in chosen if choice == model]
            if not targets:
                continue
            window = 120_000 if model == "unit-fixes-120s" else WINDOW_MS
            with experiment(model):
                run = make_engine()
                for point in targets:
                    for seed in range(FIRST_SEED, FIRST_SEED + args.repetitions):
                        row = run(point, seed, window_ms=window)
                        row.update(model=model, window_ms=window, evidence="simulated radio")
                        stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                    stream.flush()
                    print(f"simulated radio: {model} {point}", flush=True)


if __name__ == "__main__":
    main()
