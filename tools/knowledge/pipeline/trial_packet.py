"""Build the reviewer trial packet from RELEASED round-two tuning data (never a sealed round).

A fixed, seeded, stratified sample: PER_CLASS planted mistakes from every defect class plus CONTROLS unchanged
cards, so a reviewer is measured on both what it catches and how often it flags a good card. The trial packet is a
subset of the public round-two packet with the same fixture digests, so run_hostile_checklist.py runs it unchanged.

    python -I trial_packet.py <round2 public-fixtures dir> <round2-key.json> <output dir>
"""

from __future__ import annotations

import json
from pathlib import Path
import random
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as pipeline

SEED = 20261202
PER_CLASS = 4
CONTROLS = 20


def select(key):
    rng = random.Random(SEED)
    by_class = {}
    controls = []
    for fixture, entry in sorted(key.items()):
        if entry["role"] == "mutant":
            by_class.setdefault(entry["defect"], []).append(fixture)
        elif entry["role"] == "original-control":
            controls.append(fixture)
        else:
            raise ValueError(f"unknown role {entry['role']} for {fixture}")
    chosen = []
    for defect in sorted(by_class):
        if len(by_class[defect]) < PER_CLASS:
            raise ValueError(f"class {defect} has fewer than {PER_CLASS} fixtures")
        chosen += rng.sample(by_class[defect], PER_CLASS)
    if len(controls) < CONTROLS:
        raise ValueError("not enough controls")
    chosen += rng.sample(controls, CONTROLS)
    return sorted(chosen)


def main(argv):
    source, key_path, output = Path(argv[0]), Path(argv[1]), Path(argv[2])
    key = pipeline.json_object(key_path.read_bytes())["cards"]
    index = pipeline.json_object((source / "packet-index.txt").read_bytes())
    if set(index["files"]) != {f"{fixture}.json" for fixture in key}:
        raise ValueError("key and public packet do not cover the same fixtures")
    if output.exists():
        raise ValueError(f"{output} exists; a trial packet is built once")
    output.mkdir(parents=True)
    files = {}
    for fixture in select(key):
        name = f"{fixture}.json"
        raw = (source / name).read_bytes()
        if pipeline.tracked_digest(raw) != index["files"][name]:
            raise ValueError(f"fixture changed: {name}")
        shutil.copyfile(source / name, output / name)
        files[name] = index["files"][name]
    pipeline.write_json(output / "packet-index.txt", {
        "files": files, "source_packet_sha256": pipeline.tracked_digest((source / "packet-index.txt").read_bytes()),
        "seed": SEED, "per_class": PER_CLASS, "controls": CONTROLS,
        "note": "reviewer trial on released round-two tuning data; not a sealed round"})
    print(f"{len(files)} fixtures -> {output}")


if __name__ == "__main__":
    main(sys.argv[1:])
