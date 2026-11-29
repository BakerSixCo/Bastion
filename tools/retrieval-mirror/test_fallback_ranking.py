import unittest

from ranking import REFERENCE_DOCS_PROVENANCE, SourceTier, prefer_truth


class HistoricFallbackPolicyTest(unittest.TestCase):
    def test_tier_order_and_flags(self):
        tiers = tuple(SourceTier)
        self.assertEqual([tier.name for tier in tiers], [
            "OWN", "OFFICIAL", "REFERENCE", "HISTORIC", "FORUM", "UNRATED",
        ])
        self.assertEqual([int(tier) for tier in tiers], list(range(6)))
        self.assertEqual([tier for tier in tiers if tier.used_for_answers], list(tiers[:4]))
        self.assertEqual([tier for tier in tiers if tier.is_truth], list(tiers[:2]))
        self.assertEqual([tier for tier in tiers if tier.is_fallback], list(tiers[2:4]))

    def test_exact_historic_basename_overrides_provenance(self):
        history = {"Archive.pdf"}
        for path in ("Archive.pdf", "bundle/Archive.pdf", r"C:\kit\Archive.pdf"):
            self.assertIs(SourceTier.for_library_document(path, REFERENCE_DOCS_PROVENANCE, history),
                          SourceTier.HISTORIC)
        self.assertIs(SourceTier.for_library_document("archive.pdf", REFERENCE_DOCS_PROVENANCE, history),
                      SourceTier.REFERENCE)
        self.assertIs(SourceTier.for_library_document("Archive.pdf", "Independent imported document", set()),
                      SourceTier.OWN)
        self.assertIs(SourceTier.for_library_document("Other.pdf", "From (wwwnc.cdc.gov_en_all.zim)", history),
                      SourceTier.OFFICIAL)

    def test_strong_full_coverage_drops_both_fallback_tiers(self):
        items = [
            (SourceTier.OFFICIAL, "A detailed ridge survey checks several mountain contour changes."),
            (SourceTier.REFERENCE, "Ridge surveys appear in a separate independent travel reference."),
            (SourceTier.HISTORIC, "Historic stock records contain an alternative mountain ridge survey."),
        ]
        terms = ["ridge", "survey"]
        self.assertEqual(prefer_truth(items, terms, [1.0, 2.0, 2.0]), {0})
        self.assertEqual(prefer_truth(items, terms, [0.99, 2.0, 2.0]), {0, 1, 2})
        self.assertEqual(prefer_truth(items, terms), {0})
        self.assertEqual(prefer_truth(items, ["ridge", "travel"], [2.0, 2.0, 2.0]), {0, 1, 2})
        self.assertEqual(prefer_truth(items, [], [2.0, 2.0, 2.0]), {0, 1, 2})

    def test_reference_only_precedes_historic_for_duplicate_text(self):
        duplicate = "The print map shows ridges and summit elevations along the trail."
        separate = "History of another hill includes cadastral notes about old access."
        items = [
            (SourceTier.HISTORIC, duplicate), (SourceTier.HISTORIC, separate),
            (SourceTier.REFERENCE, duplicate), (SourceTier.FORUM, separate),
        ]
        self.assertEqual(prefer_truth(items, ["print", "map"], [2.0, 1.8, 1.0, 1.0]), {1, 2})
        self.assertEqual(prefer_truth(items, ["print", "map"]), {1, 2})



class HistoricOutputOrderTest(unittest.TestCase):
    def test_historic_passage_stays_after_other_selected_library_passages(self):
        from contextlib import closing

        from build_index import add_document, connect
        from retrieve import Retriever

        with closing(connect()) as db:
            add_document(db, "dated.md", "Alpine alpine alpine alpine.")
            add_document(db, "current.md", "Lantern equipment inventory for logistics records, with replacement batteries in the supply bin.")
            default = Retriever(db).retrieve("alpine lantern")
            fallback = Retriever(db, historic_filenames={"dated.md"}).retrieve("alpine lantern")

        self.assertEqual([p.file for p in default], ["dated.md", "current.md"])
        self.assertEqual([p.file for p in fallback], ["current.md", "dated.md"])
        self.assertEqual([p.index for p in fallback], [1, 2])


if __name__ == "__main__":
    unittest.main()
