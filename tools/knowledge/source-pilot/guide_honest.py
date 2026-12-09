"""Is the Guides screen honest about an uncovered topic? The screen lists pages under "Pages with these words", each
with the words it matched, and names the words no page holds ("Words not in any guide: malaria", GuideText.unknown).
An uncovered question is answered honestly when nothing is listed, or when a word of its topic is among the words
named as in no guide. Tuning set only here (guide_challenge.py uses the same test on the sealed set, once).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/guide_honest.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test as gt  # noqa: E402
import guide_tuned  # noqa: E402
import matcher  # noqa: E402
import measure  # noqa: E402
import questions  # noqa: E402


def topic_named(question, unknown, terms, terms_of=matcher.terms_of):
    """True if an occurrence of a topic key term in the question holds a word whose stem (by the filter's own
    stemmer) no page holds."""
    folded = questions.fold(question)
    unknown = set(unknown)
    for t in terms:
        for m in questions.term_pattern(t).finditer(folded):
            if any(s in unknown for s in terms_of(m.group())):
                return True
    return False


def honest(f, question, terms):
    """Every filter carries `terms_of`, the stemmer its unknown words are written in. There is no default: judging
    Snowball stems with matcher's stemmer marked words the screen names as in no guide as not named (guide-challenge-3:
    revised scored 197 of 218 judged so, 214 with its own stemmer; the hybrid 214)."""
    terms_of = getattr(f, "terms_of", None)
    if terms_of is None:
        raise TypeError(f"{f!r} carries no terms_of: the stemmer its unknown words use must be named")
    listed, unknown = f(question)
    return (not listed) or topic_named(question, unknown, terms, terms_of), bool(listed)


def main():
    items = measure.load(questions.TUNING)
    paraphrases = measure.load(HERE / "paraphrases-tuning.jsonl")
    for mode in ("any", "common"):
        f = gt.Filter(gt.PAGES, mode)
        units = {}
        for it in items:
            if it["kind"] == "neg-topic":
                ok, _ = honest(f, it["question"], it["check"]["terms"])
                units.setdefault(measure.unit_of(it), []).append(ok)
        lay, unc, cov = guide_tuned.score(f, items, paraphrases)
        h = sum(all(v) for v in units.values())
        print(f"{mode}: uncovered honest {h}/{len(units)} (nothing listed {unc[0]}/{unc[1]}) | lay {lay[0]}/{lay[1]} "
              f"| covered {cov[0]}/{cov[1]}")
        for it in items:
            if it["kind"] == "neg-topic" and not honest(f, it["question"], it["check"]["terms"])[0]:
                print(f"   not honest: {it['question']!r} -> {f(it['question'])[0][:2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
