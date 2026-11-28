import logging
import os
from pathlib import Path
import unittest

import simulate
import simulate_payload as study
from simulate_mitigate import run_trial
from validate_sim import experiment


class LayoutTests(unittest.TestCase):
    def test_prefix_and_equal_body_sizes(self):
        self.assertEqual(study.PREFIX_BYTES, 13)
        layouts = {layout.name: study.body_bytes(layout) for layout in study.LAYOUTS}
        self.assertEqual(layouts["full-4x200"], 748)
        self.assertEqual(layouts["full-3x230"], 651)
        equal = [layout for layout in study.LAYOUTS if layout.name.startswith("equal-")]
        self.assertEqual({study.reconstructed_body_bytes(layout) for layout in equal}, {641})

        def cuts(layout):
            last = 0
            for size in layout.frame_sizes[:-1]:
                last += size - study.PREFIX_BYTES
                yield last
                last += 1

        # One byte string can realize every layout with different interpart separators.
        common = bytearray(b"x" * 641)
        for layout in equal:
            for index in cuts(layout):
                common[index] = ord(" ")
        for layout in equal:
            chunks = [common[start + 1:end]
                      for start, end in zip((-1, *cuts(layout)), (*cuts(layout), len(common)))]
            self.assertEqual(b" ".join(chunks), common)
            self.assertEqual([len(c) + study.PREFIX_BYTES for c in chunks], list(layout.frame_sizes))

    def test_full_feasible_path_grid(self):
        points = list(study.points())
        self.assertEqual(len(set(points)), 264)
        self.assertTrue(all(point.nodes > point.hops for point, _ in points))
        self.assertTrue(all(point.hop_limit == max(3, point.hops - 1) for point, _ in points))


@unittest.skipUnless(os.environ.get("BASTION_MESHTASTICATOR"), "set BASTION_MESHTASTICATOR")
class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        simulate.load_simulator(Path(os.environ["BASTION_MESHTASTICATOR"]))

    def test_equal_body_one_hop_under_paired_queries(self):
        profiles = {layout.name: layout for layout in study.LAYOUTS}
        names = ("equal-4-cap200", "equal-3-cap226")
        with experiment(study.CALIBRATION):
            build = simulate.make_engine(builder=True)
            rows = [run_trial(build, simulate.Point("MediumFast", 5, 1, 3, 4, len(profiles[n].frame_sizes)),
                              profiles[n], 24000, chat_period_ms=None)
                    for n in names]
        self.assertEqual(rows[0]["ask_to_responder_ms"], rows[1]["ask_to_responder_ms"])
        for row in rows:
            self.assertTrue(row["query_delivered"])
            self.assertTrue(all(a is not None for a in row["arrivals_ms"]))
        self.assertEqual([r["parts_offered"] for r in rows], [4, 3])


if __name__ == "__main__":
    unittest.main()
