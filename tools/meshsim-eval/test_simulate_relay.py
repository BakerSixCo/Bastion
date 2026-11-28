import logging
import os
from pathlib import Path
import unittest

import simulate
import simulate_relay as study
from simulate_mitigate import run_trial
from validate_sim import experiment


class WorkloadTests(unittest.TestCase):
    def test_grid(self):
        cases = list(study.cases())
        self.assertEqual(len(set(cases)), 144)
        self.assertTrue(all(p.nodes == p.hops + 7 + routers for p, routers, _ in cases))


@unittest.skipUnless(os.environ.get("BASTION_MESHTASTICATOR"), "set BASTION_MESHTASTICATOR")
class TopologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        simulate.load_simulator(Path(os.environ["BASTION_MESHTASTICATOR"]))

    def test_realized_directional_paths_by_preset(self):
        expected = {
            "LongFast": ((3, 4, 5, 6, 7, 8), (2, 2, 3, 3, 4, 4), (2, 2, 2, 2, 3, 3)),
            "MediumFast": ((3, 4, 5, 6, 7, 8), (2, 3, 3, 4, 4, 5), (2, 2, 3, 3, 3, 4)),
        }
        create = simulate.make_engine(builder=True, topology_factory=study.topology)
        for preset, router_patterns in expected.items():
            for count, pattern in enumerate(router_patterns):
                for links, expected_links in zip(study.BASELINE_HOPS, pattern):
                    with self.subTest(preset=preset, links=links, routers=count):
                        p = simulate.Point(preset, links + 7 + count, links, 3, 0, 1)
                        trial = create(p, 24000)
                        self.assertFalse(trial.conf.ENABLE_CONNECTIVITY_MAP)
                        self.assertEqual((trial.query_path_links, trial.answer_path_links),
                                         (expected_links, expected_links))

    def test_eight_link_control_and_paired_chat(self):
        layout = study.LAYOUTS[1]
        with experiment("unit-fixes"):
            create = simulate.make_engine(builder=True, topology_factory=study.topology)
            control = simulate.Point("LongFast", 15, 8, 3, 0, 1)
            relay = simulate.Point("LongFast", 17, 8, 3, 0, 1)
            off = run_trial(create, control, layout, 24000, study.WINDOW_MS)
            on = run_trial(create, relay, layout, 24000, study.WINDOW_MS)
        self.assertFalse(off["query_delivered"])
        self.assertEqual(off["arrivals_ms"], [None])
        self.assertTrue(on["query_delivered"])
        self.assertGreater(off["offered_chat"], 0)
        self.assertEqual(off["offered_chat"], on["offered_chat"])


if __name__ == "__main__":
    unittest.main()
