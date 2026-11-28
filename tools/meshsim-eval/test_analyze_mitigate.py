"""Check query invariance, ranking, and simulated radio result exports."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from analyze_mitigate import (
    CANDIDATES, FIRST_SEED, Cell, best_by_cell, points, read_cells,
    summarize_candidates, summarize_points, write_outputs,
)


def trial(key, seed, *, query_time=10, complete=True):
    candidate = key[0]
    point = points()[key]
    sizes, _ = CANDIDATES[candidate]
    offered = point.parts if query_time is not None else 0
    airtime = sum(sizes) if offered else 0
    return {
        **point._asdict(),
        "candidate": candidate,
        "evidence": "simulated radio",
        "seed": seed,
        "window_ms": 240000,
        "frame_sizes": list(sizes),
        "parts_offered": offered,
        "echo_timeouts": 0,
        "query_delivered": query_time is not None,
        "ask_to_responder_ms": query_time,
        "arrivals_ms": [query_time + airtime if complete and offered else None] * point.parts,
        "airtime_ms": airtime,
        "answer_airtime_ms": airtime,
        "answer_origin_airtime_ms": airtime,
        "utilization": airtime / 240000,
        "collisions": 0,
        "sensed": 3,
        "offered_chat": 3,
    }


class StudyTest(unittest.TestCase):
    def write_grid(self, path, vary=None):
        with path.open("w", encoding="utf-8") as stream:
            for key in points():
                for seed in (FIRST_SEED, FIRST_SEED + 1):
                    row = trial(key, seed, query_time=10 if seed == FIRST_SEED else None)
                    if vary is not None:
                        vary(key, seed, row)
                    stream.write(json.dumps(row) + "\n")

    def test_full_grid_and_best_tiebreak(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "runs.jsonl"
            self.write_grid(path)
            cells = read_cells([path], repetitions=2)
            point_rows = summarize_points(cells)
            self.assertEqual(len(point_rows), 128)
            for row in point_rows.values():
                self.assertEqual(row["p_complete_ceiling"], 0.5)
                self.assertEqual(row["p_complete_shortfall_from_ceiling"], 0)
                self.assertEqual(row["p_complete_given_query"], 1)
            candidate_rows = summarize_candidates(cells, point_rows)
            self.assertEqual(len(candidate_rows), 16)
            self.assertTrue(all(row["cells_ceiling_meets_target"] == 0 for row in candidate_rows))
            best = best_by_cell(point_rows)
            self.assertEqual(len(best), 8)
            self.assertTrue(all(row["candidate"] == "1x80" for row in best))
            self.assertTrue(all(row["tied_at_best_completion"] == 16 for row in best))
            write_outputs(cells, root)
            for stem, size in (("points", 128), ("candidates", 16), ("best", 8)):
                with (root / f"{stem}.csv").open(encoding="utf-8", newline="") as stream:
                    entries = list(csv.DictReader(stream))
                self.assertEqual(len(entries), size)
                self.assertTrue(all(row["evidence"] == "simulated radio" for row in entries))

    def test_exact_first_query_time_matching(self):
        def vary(key, seed, row):
            if key == ("1x80", 3, 5) and seed == FIRST_SEED:
                row["ask_to_responder_ms"] += 1

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "runs.jsonl"
            self.write_grid(path, vary)
            with self.assertRaisesRegex(ValueError, "Query timing or delivery changed"):
                read_cells([path], repetitions=2)

    def test_parts_and_echo_checks(self):
        key = ("4x200-echo", 3, 5)
        row = trial(key, FIRST_SEED)
        row["parts_offered"] = 3
        with self.assertRaisesRegex(ValueError, "parts offered"):
            Cell().add(key[0], points()[key], row)
        key = ("4x200-gap4", 3, 5)
        row = trial(key, FIRST_SEED)
        row["echo_timeouts"] = 1
        with self.assertRaisesRegex(ValueError, "Echo timeout requires an echo candidate"):
            Cell().add(key[0], points()[key], row)


if __name__ == "__main__":
    unittest.main()
