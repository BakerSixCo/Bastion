"""Test simulated radio sensitivity counts, paired effects, and output."""

import csv
import json
import tempfile
import unittest
from itertools import product
from pathlib import Path

from analyze_validate import (
    FIRST_SEED, MODELS, Cell, bootstrap_interval, model_window, paired, points, read_cells,
    summarize_models, summarize_points, write_outputs,
)


def trial(model, point, seed, received=0):
    return {
        **point._asdict(),
        "model": model,
        "window_ms": model_window(model),
        "evidence": "simulated radio",
        "seed": seed,
        "query_delivered": True,
        "ask_to_responder_ms": 10,
        "arrivals_ms": [10] * received + [None] * (point.parts - received),
        "utilization": 0.125,
        "airtime_ms": 1000.0,
        "answer_airtime_ms": 500.0,
        "answer_origin_airtime_ms": 300.0,
        "collisions": 4,
        "sensed": 8,
        "offered_chat": 2,
    }


class PairTest(unittest.TestCase):
    def test_exact_pairs_distinguish_gains_from_losses(self):
        point = next(p for p in points() if p.parts == 4)
        cells = {}
        for model, arrivals in (
            ("native", [4, 2, 0, 4]),
            ("unit-fixes-120s", [4, 4, 4, 2]),
        ):
            cell = cells[model, point] = Cell()
            for seed, received in enumerate(arrivals, FIRST_SEED):
                cell.add(point, trial(model, point, seed, received), model_window(model))
        result = paired(cells, "unit-fixes-120s", "native", [point])
        self.assertEqual(result["paired_trials"], 4)
        self.assertEqual(result["complete_gain"], 2)
        self.assertEqual(result["complete_loss"], 1)
        self.assertEqual(result["complete_delta"], 0.25)
        self.assertEqual(result["incomplete_delta"], 0)
        self.assertEqual(result["none_delta"], -0.25)

    def test_cluster_interval_uses_empirical_variation(self):
        self.assertEqual(bootstrap_interval([0, 0, 0]), (None, None))
        lo, hi = bootstrap_interval([-1, 0, 0, 1])
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)
        self.assertEqual((lo, hi), bootstrap_interval([-1, 0, 0, 1]))

    def test_deadline_is_enforced(self):
        point = next(p for p in points() if p.parts == 1)
        row = trial("native", point, FIRST_SEED)
        row["arrivals_ms"] = [70000]
        with self.assertRaisesRegex(ValueError, "exceeds its observation window"):
            Cell().add(point, row, 60000)


class GridTest(unittest.TestCase):
    def test_grid_summary_and_report_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            first, second = (directory / name for name in ("a.jsonl", "b.jsonl"))
            for i, source in enumerate((first, second)):
                with source.open("w", encoding="utf-8") as stream:
                    for model, point in product(MODELS[i::2], points()):
                        received = 1 if model == "unit-fixes" else point.parts
                        stream.write(json.dumps(trial(model, point, FIRST_SEED, received)) + "\n")
            with self.assertRaisesRegex(ValueError, "incomplete points"):
                read_cells([first], repetitions=1)
            with self.assertRaisesRegex(ValueError, "repeated seed"):
                read_cells([first, first], repetitions=1)
            cells = read_cells([first, second], repetitions=1)
            self.assertEqual(len(cells), 208)
            point_rows = summarize_points(cells)
            self.assertTrue(all(row["p_incomplete_wilson_95_high"] == 0
                                for row in point_rows if row["parts"] == 1))
            model_rows = summarize_models(cells, point_rows)
            self.assertEqual(len(model_rows), 26)
            longer = next(row for row in model_rows
                          if row["model"] == "unit-fixes-120s" and row["parts"] == 4)
            self.assertEqual(longer["vs_native_complete_delta"], 0)
            self.assertEqual(longer["vs_unit_fixes_60s_complete_delta"], 1)
            self.assertEqual(longer["vs_unit_fixes_60s_incomplete_delta"], -1)
            self.assertEqual(longer["mean_collision_rx_events_per_min"], 2)
            write_outputs(cells, directory)
            for filename, count in (("points.csv", 208), ("models.csv", 26)):
                with (directory / filename).open(encoding="utf-8", newline="") as stream:
                    entries = list(csv.DictReader(stream))
                self.assertEqual(len(entries), count)
                self.assertTrue(all(row["evidence"] == "simulated radio" for row in entries))
            markdown = (directory / "tables.md").read_text(encoding="utf-8")
            self.assertIn("| 4 | +100.0 | -100.0 | +0.0 |", markdown)


if __name__ == "__main__":
    unittest.main()
