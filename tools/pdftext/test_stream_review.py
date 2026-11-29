import unittest

from stream_review import folded, location_flags, number_differences, relation_flags, word_differences


class StreamReviewTests(unittest.TestCase):
    def test_numeric_label_adjacency_and_repetition(self):
        spatial = ["Power rating     17 W     Class A"]
        current = list(map(folded, ["Power rating 17 W Class A", "Notes start", "third", "last"]))
        stream = list(map(folded, ["Power rating", "Notes start", "third", "last 17 W"]))
        self.assertEqual(relation_flags(spatial, current, stream), [
            ("row separated", "power rating", "17 w", 0, 3),
        ])
        self.assertFalse(relation_flags(spatial, current, stream + ["17 w"]))

    def test_footer_moves_from_end_to_start(self):
        current = ["title", "body one", "body two", "body three", "1 24"]
        stream = ["1 24", "title", "body one", "body two", "body three"]
        self.assertEqual(list(location_flags(["title", "body three", "1-24"], current, stream)), [
            ("footer advanced", "1 24", "", 5, 1),
        ])

    def test_multiset_differences_ignore_reordering(self):
        self.assertEqual(word_differences("Code 15 x", "x CODE 15"), (3, 0, 0))
        self.assertEqual(number_differences("1,000 8", "1000 9"), (1, 1))


if __name__ == "__main__":
    unittest.main()
