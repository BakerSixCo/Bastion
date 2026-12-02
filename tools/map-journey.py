"""Scripted map journey + frame measurement on a phone (gap plan 2.7; first used 2026-12-01).

Measures what the person sees: SurfaceFlinger's per-layer TimeStats (present-to-present intervals) for BASTION's
layers. This counts frames from both renderers the same way: the custom renderer draws in the app window, MapLibre in
its own GL SurfaceView, which gfxinfo and Macrobenchmark's FrameTimingMetric cannot see.

Open the map screen on the phone first, then run:
    python -I tools/map-journey.py --serial <S24-serial> --label "custom, release build"
Prints per BASTION layer: frames, average fps, late frames (an interval of 1.5 refresh periods or more), time frozen
in long gaps (>= 100 ms), the 99th percentile interval. Read-only on the phone except the swipes and TimeStats on/off.
Label every result with the phone, the build type and the pack (CLAUDE.md working conventions).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

SWIPES = [((800, 1600), (300, 900)), ((300, 900), (800, 1600))] * 4  # 8 swipes, fixed coordinates
SWIPE_MS = 600


def adb(serial: str, *args: str) -> str:
    sdk = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk", "platform-tools", "adb.exe")
    exe = sdk if os.path.exists(sdk) else "adb"
    return subprocess.run([exe, "-s", serial, *args], capture_output=True, text=True, check=True).stdout


def layers(dump: str, package: str = "com.bastion.terminal") -> list[dict]:
    out = []
    for block in dump.split("layerName = ")[1:]:
        name = block.splitlines()[0]
        if package not in name:
            continue
        hist_line = re.search(r"present2present histogram is as below:\n(.*)", block)
        if not hist_line:
            continue
        hist = {int(k): int(v) for k, v in re.findall(r"(\d+)ms=(\d+)", hist_line.group(1))}
        refresh = float(re.search(r"displayRefreshRate = (\d+)", dump).group(1)) if "displayRefreshRate" in dump else 120.0
        period = 1000.0 / refresh
        n = sum(hist.values())
        if n == 0:
            continue
        late = sum(v for k, v in hist.items() if k >= 1.5 * period)
        frozen = sum(k * v for k, v in hist.items() if k >= 100)
        total = sum(k * v for k, v in hist.items())
        acc, p99 = 0, 0
        for k in sorted(hist):
            acc += hist[k]
            if acc >= 0.99 * n:
                p99 = k
                break
        fps = re.search(r"averageFPS = ([\d.]+)", block)
        out.append({"layer": "SurfaceView (MapLibre)" if "SurfaceView" in name else "app window",
                    "frames": n, "fps": float(fps.group(1)) if fps else 0.0, "late": late, "late_pct": 100.0 * late / n,
                    "frozen_ms": frozen, "total_ms": total, "p99_ms": p99,
                    "hist": {k: v for k, v in sorted(hist.items()) if v}})
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--serial", required=True)
    ap.add_argument("--label", required=True, help='e.g. "MapLibre, debug build, Idaho + Sawtooths"')
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args(argv)
    for run in range(1, a.runs + 1):
        adb(a.serial, "shell", "dumpsys", "SurfaceFlinger", "--timestats", "-disable")
        adb(a.serial, "shell", "dumpsys", "SurfaceFlinger", "--timestats", "-clear", "-enable")
        for (x1, y1), (x2, y2) in SWIPES:
            adb(a.serial, "shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), str(SWIPE_MS))
        dump = adb(a.serial, "shell", "dumpsys", "SurfaceFlinger", "--timestats", "-dump")
        adb(a.serial, "shell", "dumpsys", "SurfaceFlinger", "--timestats", "-disable")
        found = layers(dump)
        if not found:
            print(f"run {run}: no BASTION layer drew a frame (is the map on screen?)")
            return 1
        for l in found:
            print(f"[{a.label}] run {run} {l['layer']}: {l['frames']} frames, {l['fps']:.0f} fps, late {l['late']} "
                  f"({l['late_pct']:.1f}%), frozen {l['frozen_ms']} ms of {l['total_ms']} ms, p99 {l['p99_ms']} ms")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
