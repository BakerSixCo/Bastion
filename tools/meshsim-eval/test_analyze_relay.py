"""Test relay topology validation, route summaries, and CSV/table output."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from analyze_relay import (
    FIRST_SEED, LAYOUTS, WINDOW_MS, Cell, Scenario, grid, read_cells, summarize_points,
    summarize_strategies, write_outputs,
)


def trial(scenario, seed):
    point = scenario.point()
    sizes, _ = LAYOUTS[scenario.layout]
    physical_links = max(1, scenario.baseline_hops - 2 * scenario.router_count)
    delivered = physical_links <= scenario.hop_limit + 1
    airtime = sum(sizes) if delivered else 0
    return {
        **point._asdict(),
        **scenario._asdict(),
        "candidate": scenario.layout,
        "effective_hops": physical_links,
        "query_hops": physical_links,
        "answer_hops": physical_links,
        "evidence": "simulated radio",
        "calibration": "unit-fixes",
        "window_ms": WINDOW_MS,
        "frame_sizes": list(sizes),
        "parts_offered": point.parts if delivered else 0,
        "echo_timeouts": 0,
        "seed": seed,
        "query_delivered": delivered,
        "ask_to_responder_ms": 1000 * physical_links if delivered else None,
        "arrivals_ms": [2000 * physical_links if delivered else None] * point.parts,
        "airtime_ms": airtime,
        "answer_airtime_ms": airtime,
        "answer_origin_airtime_ms": airtime,
        "utilization": airtime / WINDOW_MS,
        "collisions": 0,
        "sensed": 5,
        "offered_chat": 1,
    }


class RelayTest(unittest.TestCase):
    def test_expected_point_grid_and_radios(self):
        self.assertEqual(len(grid()), 144)
        point = Scenario("LongFast", "card4", 8, 2, 7).point()
        self.assertEqual(point.nodes, 17)
        self.assertEqual(point.hops, 8)
        self.assertEqual(point.gap_s, 4)
        self.assertEqual(point.parts, 4)

    def test_effective_links_cannot_change_during_one_scenario(self):
        scenario = Scenario("MediumFast", "single120", 5, 1, 3)
        row = trial(scenario, FIRST_SEED)
        cell = Cell()
        cell.add(scenario, row)
        changed = {**row, "seed": FIRST_SEED + 1, "effective_hops": 2,
                   "query_hops": 2, "answer_hops": 2}
        with self.assertRaisesRegex(ValueError, "changed within a topology"):
            cell.add(scenario, changed)

    def test_grid_summary_tolerates_changed_query_and_emits_results(self):
        def write_rows(path, inconsistent=False):
            with path.open("w", encoding="utf-8") as output:
                for scenario in grid():
                    row = trial(scenario, FIRST_SEED)
                    if inconsistent and scenario == Scenario("LongFast", "single120", 6, 2, 7):
                        for field in ("effective_hops", "query_hops", "answer_hops"):
                            row[field] -= 1
                    output.write(json.dumps(row) + "\n")

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            path = directory / "trials.jsonl"
            write_rows(path)
            with self.assertRaisesRegex(ValueError, "144 points"):
                read_cells([path], repetitions=2)
            cells = read_cells([path], repetitions=1)
            summaries = summarize_points(cells)
            base = Scenario("MediumFast", "single120", 6, 0, 3)
            self.assertEqual(summaries[base]["p_complete"], 0)
            raised = base._replace(hop_limit=7)
            self.assertEqual(summaries[raised]["p_complete"], 1)
            self.assertEqual(summaries[raised]["p_complete_delta_vs_no_router_default"], 1)
            one = base._replace(router_count=1)
            self.assertEqual(summaries[one]["effective_hops"], 4)
            self.assertEqual(summaries[one]["median_complete_ms"], 8000)

            strategies = summarize_strategies(cells, summaries)
            self.assertEqual(len(strategies), 24)
            no_relay = next(row for row in strategies if (
                row["preset"], row["layout"], row["router_count"], row["hop_limit"]
            ) == ("MediumFast", "single120", 0, 3))
            self.assertEqual(no_relay["cells_within_hop_budget"], 2)
            self.assertAlmostEqual(no_relay["p_complete"], 1 / 3)

            write_outputs(cells, directory)
            for filename, expected_count in (("points.csv", 144), ("strategies.csv", 24)):
                with (directory / filename).open(encoding="utf-8", newline="") as stream:
                    records = list(csv.DictReader(stream))
                self.assertEqual(len(records), expected_count)
                self.assertTrue(all(row["evidence"] == "simulated radio" for row in records))
            markdown = (directory / "tables.md").read_text(encoding="utf-8")
            self.assertIn("| 6 | 6 · 0.0% ·", markdown)

            write_rows(path, inconsistent=True)
            with self.assertRaisesRegex(ValueError, "changed with layout or hop limit"):
                read_cells([path], repetitions=1)


if __name__ == "__main__":
    unittest.main()
