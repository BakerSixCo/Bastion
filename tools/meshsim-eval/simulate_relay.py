"""Evaluate elevated base-router alternatives in fixed clusters, simulated radio."""

import argparse
from itertools import product
import json
import logging
from pathlib import Path

from simulate import FIRST_SEED, LAYER_SPACING_M, PRESETS, Point, load_simulator, make_engine
from simulate_mitigate import Candidate, run_trial
from validate_sim import experiment

WINDOW_MS = 120_000
CLUSTER_PEERS = 6
ROUTER_HEIGHT_M = 10
ROUTER_GAIN_DBI = 3
ROUTER_OFFSET_M = 150
LAYOUTS = (Candidate("card4", (200,) * 4, 4), Candidate("single120", (120,)))
BASELINE_HOPS = range(3, 9)
HOP_LIMITS = (3, 7)


def topology(conf, node_count, baseline_hops, endpoint_limit):
    from lib.node import MESHTASTIC_ROLE as Role
    from lib.node import NodeConfig
    from lib.point import Point as Position

    sites = []
    for layer in range(baseline_hops + 1):
        sites.append((layer * LAYER_SPACING_M, 0, 1, Role.CLIENT, 0))
    for layer, y in product((0, baseline_hops // 2, baseline_hops), (-30, 30)):
        sites.append((layer * LAYER_SPACING_M, y, 1, Role.CLIENT_MUTE, 0))

    routers = node_count - len(sites)
    if routers not in (0, 1, 2):
        raise ValueError("Expected zero, one or two extra router sites")
    extent = baseline_hops * LAYER_SPACING_M
    for i in range(1, routers + 1):
        x = extent * i / (routers + 1)
        y = ROUTER_OFFSET_M if i == 1 else -ROUTER_OFFSET_M
        sites.append((x, y, ROUTER_HEIGHT_M, Role.ROUTER, ROUTER_GAIN_DBI))

    return [
        NodeConfig(i, Position(x, y, elevation), conf.PERIOD, conf.PTX, conf.FREQ, role=role,
                   antenna_gain=gain, hop_limit=endpoint_limit if i in (0, baseline_hops) else 3)
        for i, (x, y, elevation, role, gain) in enumerate(sites)
    ]


def cases():
    for preset, links, routers, limit, layout in product(PRESETS, BASELINE_HOPS, (0, 1, 2), HOP_LIMITS, LAYOUTS):
        nodes = links + 1 + CLUSTER_PEERS + routers
        yield Point(preset, nodes, links, limit, layout.gap_s, len(layout.frame_sizes)), routers, layout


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
        create = make_engine(builder=True, topology_factory=topology)
        path_links = {}

        def build(point, seed, **settings):
            sim = create(point, seed, **settings)
            path_links[point] = (sim.query_path_links, sim.answer_path_links)
            return sim

        with args.output.open("w", encoding="utf-8", newline="\n") as output:
            for index, (point, routers, layout) in enumerate(selected, 1):
                for seed in range(FIRST_SEED, FIRST_SEED + args.repetitions):
                    row = run_trial(build, point, layout, seed, window_ms=WINDOW_MS)
                    query_hops, answer_hops = path_links[point]
                    row.update(baseline_hops=point.hops, effective_hops=max(query_hops, answer_hops),
                               query_hops=query_hops, answer_hops=answer_hops,
                               router_count=routers, layout=layout.name, calibration="unit-fixes")
                    output.write(json.dumps(row, separators=(",", ":")) + "\n")
                output.flush()
                print(f"simulated radio: {index}/{len(selected)} {point} routers={routers} {layout.name}", flush=True)


if __name__ == "__main__":
    main()
