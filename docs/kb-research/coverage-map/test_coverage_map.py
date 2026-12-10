"""Coverage-policy fixtures for the offline inventory."""
import importlib.util
import sqlite3
import unittest
from collections import defaultdict
from contextlib import closing
from pathlib import Path

SCRIPT = Path(__file__).with_name("coverage_map.py")
spec = importlib.util.spec_from_file_location("coverage_map", SCRIPT)
coverage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coverage)


class CoverageTest(unittest.TestCase):
    def setUp(self):
        self.items = {
            "docs/water.pdf": {"tier": "OWN"},
            "wiki.zim": {"tier": "REFERENCE"},
        }
        self.index = defaultdict(list)
        for label in ("Gravity-fed Water Systems", "Water Filtration"):
            words = coverage.terms(label)
            hit = coverage.make_hit("docs/water.pdf", label, "archived document outline", True)
            self.index[words[0]].append((words, hit))

    def test_coverage_call_from_inventory_fixture(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("create table titles(t text primary key, zim text)")
            db.execute("insert into titles values ('hydrology', 'wiki.zim')")
            zims = {"wiki.zim": "wiki.zim"}

            cases = (
                ("Gravity-fed water systems", [], "covered"),
                ("Water purification and filtration", ["water filtration"], "thin"),
                ("Hydrology", [], "thin"),
                ("Groundwater", [], "missing"),
            )
            for topic, aliases, expected in cases:
                with self.subTest(topic=topic):
                    hits = coverage.find_hits(topic, aliases, self.items, self.index, db, zims)
                    self.assertEqual(coverage.coverage_call(hits), expected)

            hits = coverage.find_hits("Hydrology", [], self.items, self.index, db, {})
            self.assertEqual(coverage.coverage_call(hits), "missing")

    def test_historic_forum_and_unrated_cannot_set_covered(self):
        for tier in ("HISTORIC", "FORUM", "UNRATED"):
            with self.subTest(tier=tier):
                self.assertEqual(coverage.coverage_call([{"tier": tier, "direct": True}]), "thin")

    def test_domain_rollup(self):
        for states, expected in (
                (("covered", "covered"), "covered"),
                (("missing", "missing"), "missing"),
                (("covered", "missing"), "thin"),
        ):
            self.assertEqual(coverage.domain_call([{"coverage": state} for state in states]), expected)

    def test_android_tier_rules_and_document_precedence(self):
        rules = coverage.parse_tier_rules(
            coverage.APP / "java/com/bastion/terminal/ai/SourceTier.kt")
        for name, expected in (
                ("wikipedia_en_all_nopic_2026-06.zim", "REFERENCE"),
                ("bastion-web_cfaes.osu.edu_2026-12.zim", "REFERENCE"),
                ("bastion-web_weather.gov_2026-12.zim", "OFFICIAL"),
                ("gardening.stackexchange.com_en_all_2026-10.zim", "FORUM"),
                ("imaginary.zim", "UNRATED"),
        ):
            with self.subTest(name=name):
                self.assertEqual(coverage.zim_tier(name, rules), expected)

        historic = {"old.pdf"}
        self.assertEqual(coverage.doc_tier("docs/reference/old.pdf", None, None, historic), "HISTORIC")
        self.assertEqual(coverage.doc_tier("library/files/new.pdf", "docs/reference/new.pdf",
                                           "own", historic), "REFERENCE")
        self.assertEqual(coverage.doc_tier("library/files/new.pdf", None, "reference", historic),
                         "REFERENCE")


if __name__ == "__main__":
    unittest.main()
