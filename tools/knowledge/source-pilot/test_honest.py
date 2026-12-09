"""Checks for the uncovered-topic honesty judge (guide_honest.py) after guide-challenge-3 (12-09).

Run: tools/.venv-litert/Scripts/python -I tools/knowledge/source-pilot/test_honest.py

guide-challenge-3 judged revised's unknown words (Snowball stems) with matcher's stemmer and scored it 197 of 218
honest; with its own stemmer it scores 214, as the hybrid. These checks keep every filter naming its own stemmer. No
embedding model is loaded and nothing here reads a sealed set.
"""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_honest  # noqa: E402
import guide_test as gt  # noqa: E402
import guide_v2  # noqa: E402
import matcher  # noqa: E402


def snowball_filter(question):
    """Lists one page and names the question's words as in no guide, in Snowball stems, as the hybrid does."""
    return ["some-page"], guide_v2.terms_of(question)


class HonestJudge(unittest.TestCase):
    def test_stemmers_differ_on_the_case(self):
        self.assertNotEqual(matcher.terms_of("rabies"), guide_v2.terms_of("rabies"))

    def test_no_terms_of_is_refused(self):
        with self.assertRaises(TypeError):
            guide_honest.honest(snowball_filter, "what do I do about rabies", ["rabies"])

    def test_own_stemmer_finds_the_named_word(self):
        f = lambda q: snowball_filter(q)
        f.terms_of = guide_v2.terms_of
        self.assertEqual(guide_honest.honest(f, "what do I do about rabies", ["rabies"]), (True, True))

    def test_wrong_stemmer_misses_it(self):
        """The defect itself: the same screen judged with the other stemmer is called not honest."""
        f = lambda q: snowball_filter(q)
        f.terms_of = matcher.terms_of
        self.assertEqual(guide_honest.honest(f, "what do I do about rabies", ["rabies"]), (False, True))

    def test_nothing_listed_is_honest(self):
        f = lambda q: ([], [])
        f.terms_of = guide_v2.terms_of
        self.assertEqual(guide_honest.honest(f, "what do I do about rabies", ["rabies"]), (True, False))


class FiltersNameTheirStemmer(unittest.TestCase):
    def test_phone_words_filter(self):
        f = gt.Filter([{"id": "a", "words": ["burn"]}], "common")
        self.assertIs(f.terms_of, matcher.terms_of)

    def test_tag_search_closures(self):
        """revised and shipped are built without the embedding model: the tags ranking and hybrid are stand-ins."""
        try:
            import guide_tags
        except ImportError as e:       # numpy missing: run in tools/.venv-litert
            self.skipTest(str(e))
        s = object.__new__(guide_tags.Search)
        s.hybrid = lambda q: ([], [])
        s.final = lambda: guide_tags.snowball(lambda q: ([], []))
        for order in ("tags", "protect", "fuse"):
            self.assertIs(s.revised(order).terms_of, guide_v2.terms_of)
        self.assertIs(s.shipped().terms_of, guide_v2.terms_of)


if __name__ == "__main__":
    unittest.main()
