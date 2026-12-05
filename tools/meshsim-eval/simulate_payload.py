"""Sweep full-frame and equal-body payload layouts using simulated radio."""

import argparse
from itertools import product
import json
import logging
from pathlib import Path

from simulate import FIRST_SEED, LINKS, NODE_COUNTS, PRESETS, Point, load_simulator, make_engine
from simulate_mitigate import Candidate, run_trial
from validate_sim import experiment

PREFIX_BYTES = len("BASTION 1/4: ".encode("utf-8"))
WINDOW_MS = 90_000
CALIBRATION = "unit-fixes"
LAYOUTS = (
    Candidate("full-4x200", (200, 200, 200, 200), 4),
    Candidate("full-3x230", (230, 230, 230), 4),
    Candidate("equal-4-cap200", (200, 200, 200, 90), 4),
    Candidate("equal-4-balanced", (173, 173, 172, 172), 4),
    Candidate("equal-3-cap226", (226, 226, 226), 4),
    Candidate("equal-3-cap230", (230, 230, 218), 4),
)


def body_bytes(layout):
    return sum(layout.frame_sizes) - PREFIX_BYTES * len(layout.frame_sizes)


def reconstructed_body_bytes(layout):
    return body_bytes(layout) + len(layout.frame_sizes) - 1


def points():
    for preset, nodes, hops, layout in product(PRESETS, NODE_COUNTS, LINKS, LAYOUTS):
        if hops < nodes:
            point = Point(preset, nodes, hops, max(3, hops - 1), layout.gap_s, len(layout.frame_sizes))
            yield point, layout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulator", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=48)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--shard", type=int, default=0)
    args = parser.parse_args()
    if args.repetitions < 1 or not 0 <= args.shard < args.shards:
        parser.error("Use positive repetitions and a valid zero-based shard")
    logging.disable(logging.CRITICAL)
    load_simulator(args.simulator)
    cases = list(points())[args.shard::args.shards]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with experiment(CALIBRATION):
        build = make_engine(builder=True)
        with args.output.open("w", encoding="utf-8", newline="\n") as output:
            for index, (point, layout) in enumerate(cases, 1):
                for seed in range(FIRST_SEED, FIRST_SEED + args.repetitions):
                    row = run_trial(build, point, layout, seed, window_ms=WINDOW_MS)
                    row.update(body_bytes=body_bytes(layout),
                               reconstructed_body_bytes=reconstructed_body_bytes(layout),
                               calibration=CALIBRATION)
                    output.write(json.dumps(row, separators=(",", ":")) + "\n")
                output.flush()
                print(f"simulated radio: {index}/{len(cases)} {point} {layout.name}", flush=True)


if __name__ == "__main__":
    main()
