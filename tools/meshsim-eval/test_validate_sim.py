import logging
import os
from pathlib import Path
from types import SimpleNamespace
import unittest

import simulate
import validate_sim as study


class GeometryTests(unittest.TestCase):
    def test_points_cover_both_paths_all_loads_and_part_counts(self):
        points = set(study.points())
        self.assertEqual(len(points), 16)
        self.assertEqual({point.parts for point in points}, {1, 4})
        self.assertEqual({point.nodes for point in points}, {5, 10, 20, 30})
        self.assertEqual({point.hops for point in points}, {3, 4})

    def test_preserve_first_queue_copy_keeps_native_origin_and_later_cancellation(self):
        queued = SimpleNamespace(origTxNodeId=3, isAck=False, seq=11)
        relay = SimpleNamespace(nodeid=2, packets=[])
        cancel = study.preserve_first_relay(lambda _node, _packet: True)
        self.assertFalse(cancel(relay, queued))
        relay.packets.append(SimpleNamespace(seq=11, txNodeId=2, startTime=100, endTime=200))
        self.assertTrue(cancel(relay, queued))
        self.assertTrue(cancel(SimpleNamespace(nodeid=3, packets=[]), queued))

    def test_local_busy_time_does_not_double_count_overlaps(self):
        packets = [SimpleNamespace(startTime=10, endTime=50, txNodeId=1, detectedByN=[True]),
                   SimpleNamespace(startTime=20, endTime=60, txNodeId=2, detectedByN=[True]),
                   SimpleNamespace(startTime=1, endTime=100, txNodeId=2, detectedByN=[False])]
        node = SimpleNamespace(env=SimpleNamespace(now=100), nodeid=0, packets=packets, airUtilization=200)
        delay = study.local_channel_union(lambda node: node.airUtilization)
        self.assertAlmostEqual(delay(node), 50)
        self.assertEqual(node.airUtilization, 200)


    def test_capture_threshold_selects_only_weaker_or_both(self):
        weak = SimpleNamespace(rssiAtN=[-123])
        strong = SimpleNamespace(rssiAtN=[-118])
        self.assertEqual(study.capture_rule(3)(weak, strong, 0), (weak,))
        self.assertEqual(study.capture_rule(12)(weak, strong, 0), (weak, strong))


@unittest.skipUnless(os.environ.get("BASTION_MESHTASTICATOR"), "set BASTION_MESHTASTICATOR")
class PinnedEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        simulate.load_simulator(Path(os.environ["BASTION_MESHTASTICATOR"]))

    def test_explicit_coding_denominator_and_binding_restore(self):
        from lib import mac, node, packet, phy
        from lib.config import Config

        conf = Config()
        preset = conf.current_preset
        params = (conf, preset["sf"], preset["cr"], 200, preset["bw"])
        unmodified = phy.airtime
        self.assertAlmostEqual(unmodified(*params), 3180.544)
        with study.experiment("unit-fixes"):
            for module in (mac, node, packet, phy):
                self.assertAlmostEqual(module.airtime(*params), 1869.824)
        self.assertIs(phy.airtime, unmodified)

    def test_collision_threshold_compares_in_milliseconds(self):
        from lib import phy
        from lib.config import Config

        conf = Config()
        env = SimpleNamespace(now=1000)
        incoming = SimpleNamespace(sf=11, bw=250_000)
        ongoing = SimpleNamespace(endTime=1040)
        self.assertTrue(phy.timing_collision(conf, env, incoming, ongoing))
        with study.experiment("collision-ms"):
            self.assertFalse(phy.timing_collision(conf, env, incoming, ongoing))
        self.assertTrue(phy.timing_collision(conf, env, incoming, ongoing))

    def test_duty_uses_completed_transmission_and_spaces_next(self):
        from simpy import Environment

        env = Environment()
        station = SimpleNamespace(env=env)
        first, second = (SimpleNamespace(startTime=0, endTime=0, timeOnAir=1000) for _ in range(2))

        def send(node, packet):
            packet.startTime = node.env.now
            packet.endTime = node.env.now + packet.timeOnAir
            yield node.env.timeout(packet.timeOnAir)

        limited = study.duty_stress(send)
        env.process(limited(station, first))
        env.process(limited(station, second))
        env.run()
        self.assertEqual((first.startTime, first.endTime), (0, 1000))
        self.assertEqual((second.startTime, second.endTime), (10_000, 11_000))

    def test_no_source_retries_changes_generator_configuration_only_inside_scope(self):
        from lib.config import Config

        self.assertEqual(Config().maxRetransmission, 3)
        with study.experiment("no-source-retries"):
            self.assertEqual(Config().maxRetransmission, 0)
        self.assertEqual(Config().maxRetransmission, 3)


if __name__ == "__main__":
    unittest.main()
