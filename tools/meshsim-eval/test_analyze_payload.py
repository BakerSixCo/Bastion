"""Test exact body matching, paired outcomes, coverage, and report exports."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from analyze_payload import (
    FIRST_SEED, LAYOUTS, REFERENCE, WINDOW_MS, Cell, body_bytes, paired, points, read_cells,
    reconstructed_body_bytes,
    summarize_layouts, summarize_points, write_outputs,
)


def trial(layout, point, seed, received, query_time=10):
    sizes = LAYOUTS[layout]
    air = sum(sizes)
    return {
        **point._asdict(),
        "candidate": layout,
        "evidence": "simulated radio",
        "window_ms": WINDOW_MS,
        "calibration": "unit-fixes",
        "body_bytes": body_bytes(layout),
        "reconstructed_body_bytes": reconstructed_body_bytes(layout),
        "seed": seed,
        "frame_sizes": list(sizes),
        "parts_offered": len(sizes),
        "echo_timeouts": 0,
        "query_delivered": True,
        "ask_to_responder_ms": query_time,
        "arrivals_ms": [200] * received + [None] * (len(sizes) - received),
        "airtime_ms": air,
        "answer_airtime_ms": air,
        "answer_origin_airtime_ms": air,
        "utilization": 0.1,
        "collisions": 0,
        "sensed": 1,
        "offered_chat": 1,
    }


class PayloadTest(unittest.TestCase):
    def test_represented_body_lengths_and_scenario_grid(self):
        self.assertEqual(body_bytes("full-4x200"), 748)
        self.assertEqual(body_bytes("full-3x230"), 651)
        self.assertEqual(body_bytes(REFERENCE), 638)
        self.assertEqual(body_bytes("equal-3-cap226"), 639)
        self.assertTrue(all(reconstructed_body_bytes(layout) == 641
                            for layout in LAYOUTS if layout.startswith("equal-")))
        grid = points()
        self.assertEqual(len(grid), 264)
        self.assertNotIn((REFERENCE, "MediumFast", 5, 5), grid)
        self.assertEqual(grid[REFERENCE, "MediumFast", 10, 6].hop_limit, 5)

    def test_matched_outcomes_and_no_unequal_body_deltas(self):
        scenario = ("LongFast", 5, 3)
        cells = {}
        for layout, counts in (
            (REFERENCE, [4, 3, 0]),
            ("equal-3-cap226", [0, 3, 3]),
            ("full-4x200", [4, 4, 4]),
        ):
            cell = cells[(layout, *scenario)] = Cell()
            point = points()[(layout, *scenario)]
            for seed, count in enumerate(counts, FIRST_SEED):
                cell.add(layout, point, trial(layout, point, seed, count))
        result = paired(cells, "equal-3-cap226", [scenario])
        self.assertEqual(result["complete_gain"], 2)
        self.assertEqual(result["complete_loss"], 1)
        self.assertAlmostEqual(result["complete_delta"], 1 / 3)
        self.assertAlmostEqual(result["incomplete_delta"], -1 / 3)
        self.assertEqual(result["mean_answer_airtime_ms_delta"], -12)
        self.assertTrue(all(value is None for value in paired(cells, "full-4x200", [scenario]).values()))

    def test_grid_outputs_and_query_invariance(self):
        def write_input(path, change=False):
            with path.open("w", encoding="utf-8") as stream:
                for key, point in points().items():
                    layout = key[0]
                    time = 11 if change and key == ("equal-3-cap226", "LongFast", 5, 3) else 10
                    stream.write(json.dumps(trial(layout, point, FIRST_SEED, point.parts, time)) + "\n")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "sample.jsonl"
            write_input(path)
            with self.assertRaisesRegex(ValueError, "264 points"):
                read_cells([path], repetitions=2)
            cells = read_cells([path], repetitions=1)
            summaries = summarize_layouts(cells, summarize_points(cells))
            self.assertTrue(all(row["runs"] == 22 for row in summaries))
            write_outputs(cells, root)
            for name, size in (("points", 264), ("layouts", 12)):
                with (root / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows), size)
                self.assertTrue(all(row["evidence"] == "simulated radio" for row in rows))
            write_input(path, change=True)
            with self.assertRaisesRegex(ValueError, "Query delivery or timing changed"):
                read_cells([path], repetitions=1)


if __name__ == "__main__":
    unittest.main()
