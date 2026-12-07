"""Candidate-list measures for the source-card pilot (task source-questions-1, hardened 12-07).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/measure.py --files <snapshot folder>

A matcher is made from the section universe by a factory, factory(sections) -> matcher, and maps a question to a
ranked list of section ids. A section id is (register id, sha256, heading path as a tuple), the identity questions.py
labels positives with. A section dict holds id, sha256, path (its identity), title (its page's register title) and,
in the masked variant, indexPath (the heading path the matcher may read in place of path). The phone lists the first
k candidates (the candidate limit, 5).

Per positive:
  recall@1           the first candidate is a section of an acceptable answer (the item's own, or the same
                     question's answer on another page);
  recall@k           every section of one acceptable answer is among the first k;
  inapplicable       candidates among the first k whose page's register topics share none of the item's topics (the
                     register topics of its answer pages), counted per positive;
  wrong above right  an inapplicable candidate ranked above the first right one (anywhere in the first k when no
                     right one is listed).
Per negative:
  false match        any candidate among the first k.
Masked heading: every positive whose question is a heading is scored again with that heading's text removed from
every section path the matcher reads; reported apart from the unmasked numbers.

Bounds are exact one-sided 95% binomial bounds (Clopper-Pearson) on units: a group (the variants of one slot, or
positives sharing an answer section) is one trial; it fails if any of its items fails, and is a hit only if every
item is. Reported per family and pooled; item counts are shown beside them without a bound.

The tuning set only: a file under .sealed/ is refused unless --open-holdout is given, which is for the pilot's one
holdout measurement. The matcher shipped here is a trivial baseline (word overlap between the question and a
section's page title and heading path); its numbers are labelled "baseline, not the product matcher". Another
matcher plugs in with --matcher path/to/file.py:factory.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import questions  # noqa: E402

BASELINE = "baseline (title/heading word overlap), not the product matcher"
CONFIDENCE = 0.95
CANDIDATE_LIMIT = 5


def section_id(label):
    return (label["id"], label["sha256"], tuple(label["path"]))


def as_id(candidate):
    """A matcher's candidate as a section id (lists from JSON become tuples)."""
    return (candidate[0], candidate[1], tuple(candidate[2]))


def answers(item):
    """Every acceptable answer of a positive: its own, then the same question's answer on other pages."""
    return [item["answer"]] + list(item.get("alternatives") or [])


def ranked(matcher, question, k):
    return [as_id(c) for c in list(matcher(question))[:max(0, k)]]


# ---------------------------------------------------------------------------------------------------------------
# Per item

def right_rank(listed, item):
    """1-based rank of the first listed section that belongs to an acceptable answer, or None."""
    right = {section_id(s) for answer in answers(item) for s in answer}
    return next((rank for rank, sid in enumerate(listed, 1) if sid in right), None)


def whole_answer(listed, item):
    return any(all(section_id(s) in listed for s in answer) for answer in answers(item))


def inapplicable(sid, topics, page_topics):
    """A candidate whose page's register topics share none of the item's topics."""
    return not set(page_topics.get(sid[0], ())) & set(topics)


def unit_of(item):
    return item.get("group") or item["qid"]


def score_positive(item, listed, page_topics):
    rank = right_rank(listed, item)
    bad = [r for r, sid in enumerate(listed, 1) if inapplicable(sid, item.get("topics") or (), page_topics)]
    return {"qid": item["qid"], "kind": item["kind"], "family": item.get("family") or item["kind"],
            "group": unit_of(item), "listed": len(listed), "rank": rank, "hit1": rank == 1,
            "hitK": whole_answer(listed, item), "inapplicable": len(bad),
            "wrongAboveRight": any(r < (rank or len(listed) + 1) for r in bad)}


def score_negative(item, listed):
    return {"qid": item["qid"], "kind": item["kind"], "family": item.get("family") or item["kind"],
            "group": unit_of(item), "listed": len(listed), "falseMatch": bool(listed)}


def heading_question(item):
    return item["kind"] in questions.POSITIVE_KINDS and "headingPath" in (item.get("evidence") or {})


def masked(sections, question):
    """The sections with every heading equal to the question (folded) removed from the path the matcher reads."""
    hidden = questions.fold(question)
    out = []
    for section in sections:
        path = [p for p in section["path"] if questions.fold(p) != hidden]
        out.append(dict(section, indexPath=path) if len(path) != len(section["path"]) else section)
    return out


# ---------------------------------------------------------------------------------------------------------------
# Bounds

def binomial_cdf(x, n, p):
    """P(X <= x) for X ~ Binomial(n, p)."""
    if p <= 0:
        return 1.0
    if p >= 1:
        return 1.0 if x >= n else 0.0
    total = 0.0
    for i in range(0, x + 1):
        total += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                          + i * math.log(p) + (n - i) * math.log1p(-p))
    return min(1.0, total)


def upper_bound(failures, n, confidence=CONFIDENCE):
    """Exact one-sided upper bound on a rate from `failures` of `n` (Clopper-Pearson), by bisection."""
    if failures >= n:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(100):
        mid = (low + high) / 2
        if binomial_cdf(failures, n, mid) > 1 - confidence:
            low = mid
        else:
            high = mid
    return high


def lower_bound(successes, n, confidence=CONFIDENCE):
    return 1.0 - upper_bound(n - successes, n, confidence)


def tally(rows, field, success):
    """One yes/no measure over items and units. success: a unit counts only if every item does, with a lower bound.
    Otherwise (a failure): a unit counts if any item does, with an upper bound."""
    units = {}
    for row in rows:
        units.setdefault(row["group"], []).append(bool(row[field]))
    count = sum((all if success else any)(values) for values in units.values())
    n = len(units)
    out = {"items": len(rows), "itemCount": sum(bool(r[field]) for r in rows), "units": n, "unitCount": count,
           "unitRate": count / n if n else None}
    if success:
        out["lower95"] = lower_bound(count, n) if n else None
    else:
        out["upper95"] = upper_bound(count, n) if n else None
    return out


def positive_summary(rows):
    counts = [r["inapplicable"] for r in rows]
    return {"recall1": tally(rows, "hit1", True), "recallK": tally(rows, "hitK", True),
            "wrongAboveRight": tally(rows, "wrongAboveRight", False),
            "inapplicable": {"items": len(rows), "candidates": sum(counts),
                             "perPositive": sum(counts) / len(rows) if rows else None,
                             "itemsWithAny": sum(1 for c in counts if c), "most": max(counts) if counts else None}}


def by(rows, field, summary):
    groups = {}
    for row in rows:
        groups.setdefault(row[field], []).append(row)
    return {name: summary(part) for name, part in sorted(groups.items())}


def negative_summary(rows):
    return {"falseMatch": tally(rows, "falseMatch", False)}


# ---------------------------------------------------------------------------------------------------------------
# Baseline matcher

STOPWORDS = set("""a an the and or but of to in on at for with by from as into onto about after before over under
than then so if is are was were be been being am do does did done doing have has had having it its it's this that these
those there here i me my mine we us our you your he him his she her they them their what when where who whom whose
why which how can could should would will shall may might must not no yes any some other more most such very just
also only own same too s t get gets got let""".split())
WORD = re.compile(r"[a-z0-9]+")


def words(text):
    out = set()
    for word in WORD.findall(questions.fold(text)):
        if word in STOPWORDS:
            continue
        if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        out.add(word)
    return out


class OverlapMatcher:
    """Lists sections sharing at least `min_overlap` content words with the question, most shared first (ties in
    register order). Words come from the section's page title (register) and heading path (indexPath if given)."""

    def __init__(self, sections, min_overlap=1):
        self.min_overlap = min_overlap
        self.sections = [(section_id(s), words(" ".join([s.get("title", "")] + list(s.get("indexPath", s["path"])))))
                         for s in sections]

    def __call__(self, question):
        asked = words(question)
        scored = [(len(asked & vocabulary), order, sid) for order, (sid, vocabulary) in enumerate(self.sections)]
        scored = [s for s in scored if s[0] >= self.min_overlap]
        return [sid for _, _, sid in sorted(scored, key=lambda s: (-s[0], s[1]))]


def baseline(min_overlap=1):
    return lambda sections: OverlapMatcher(sections, min_overlap)


def load_factory(spec):
    """A matcher factory from "path/to/file.py:name"; returns (factory, file path)."""
    path, _, name = spec.rpartition(":")
    module_spec = importlib.util.spec_from_file_location("bastion_matcher", path)
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    return getattr(module, name), Path(path)


# ---------------------------------------------------------------------------------------------------------------

def load(path, open_holdout=False):
    path = Path(path)
    if ".sealed" in path.resolve().parts and not open_holdout:
        raise PermissionError(f"{path.name} is in .sealed/: the holdout is opened once, for the pilot's measurement "
                              "(--open-holdout)")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def stale_labels(items, universe):
    """Answer sections that are not sections of the current html_tree rows (labels made from other rows)."""
    known = {section_id(s) for s in universe}
    return sorted({section_id(s) for item in items if item["kind"] in questions.POSITIVE_KINDS
                   for answer in answers(item) for s in answer} - known)


def page_topics_of(register_path):
    register = json.loads(Path(register_path).read_text(encoding="utf-8"))
    return {entry["id"]: list(entry["topics"]) for entry in register["entries"]}


def evaluate(items, factory, sections, page_topics, k=CANDIDATE_LIMIT):
    matcher = factory(sections)
    positives, masked_rows, negatives = [], [], []
    for item in items:
        listed = ranked(matcher, item["question"], k)
        if item["kind"] in questions.POSITIVE_KINDS:
            positives.append(score_positive(item, listed, page_topics))
            if heading_question(item):
                hidden = factory(masked(sections, item["question"]))
                masked_rows.append(score_positive(item, ranked(hidden, item["question"], k), page_topics))
        else:
            negatives.append(score_negative(item, listed))
    return {"k": k,
            "positives": {"pooled": positive_summary(positives), "byFamily": by(positives, "family",
                                                                                 positive_summary)},
            "masked": {"pooled": positive_summary(masked_rows), "byFamily": by(masked_rows, "family",
                                                                                positive_summary)},
            "negatives": {"pooled": negative_summary(negatives), "byKind": by(negatives, "kind", negative_summary),
                          "byFamily": by(negatives, "family", negative_summary)},
            "rows": {"positives": positives, "masked": masked_rows, "negatives": negatives}}


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def tally_text(t, name):
    side = "lower" if "lower95" in t else "upper"
    bound = t.get("lower95", t.get("upper95"))
    return (f"{name}: units {t['unitCount']}/{t['units']} = {pct(t['unitRate'])} (one-sided 95% {side} bound "
            f"{pct(bound)}); items {t['itemCount']}/{t['items']}")


def positive_lines(summary, k, indent):
    if not summary["recallK"]["items"]:
        return [indent + "no items"]
    inapp = summary["inapplicable"]
    return [indent + tally_text(summary["recall1"], "recall@1"),
            indent + tally_text(summary["recallK"], f"recall@{k}"),
            indent + tally_text(summary["wrongAboveRight"], "wrong above right"),
            indent + f"inapplicable candidates: {inapp['candidates']} over {inapp['items']} positives "
                     f"({inapp['perPositive']:.2f} per positive; {inapp['itemsWithAny']} with any; most "
                     f"{inapp['most']})"]


def report(result, label):
    k = result["k"]
    lines = [f"{label}; candidate limit k = {k}", "positives (publisher wording), pooled:"]
    lines += positive_lines(result["positives"]["pooled"], k, "  ")
    for family, summary in result["positives"]["byFamily"].items():
        lines.append(f"  {family}:")
        lines += positive_lines(summary, k, "    ")
    lines.append("positives whose question is a heading, with that heading masked, pooled:")
    lines += positive_lines(result["masked"]["pooled"], k, "  ")
    lines.append("negatives, pooled:")
    lines.append("  " + tally_text(result["negatives"]["pooled"]["falseMatch"], "false match"))
    for name in ("byKind", "byFamily"):
        lines.append(f"  {name[2:].lower()}:")
        for part, summary in result["negatives"][name].items():
            lines.append("    " + tally_text(summary["falseMatch"], part))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", type=Path, default=questions.TUNING, help="question set (default: the tuning set)")
    parser.add_argument("--register", type=Path, default=questions.REGISTER)
    parser.add_argument("--files", type=Path, default=questions.FILES, help="snapshot folder")
    parser.add_argument("-k", type=int, default=CANDIDATE_LIMIT, help="candidates the phone lists (default 5)")
    parser.add_argument("--min-overlap", type=int, default=1, help="baseline: shared words needed to list a section")
    parser.add_argument("--matcher", help="another matcher: path/to/file.py:factory, factory(sections) -> matcher")
    parser.add_argument("--json", type=Path, help="write the full result (per item) here")
    parser.add_argument("--open-holdout", action="store_true", help="allow a file under .sealed/ (once, for the "
                                                                    "pilot's holdout measurement)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="backslashreplace")
    try:
        items = load(args.set, args.open_holdout)
    except PermissionError as error:
        print(f"measure: {error}", file=sys.stderr)
        return 2
    universe = questions.section_universe(args.register, args.files)
    stale = stale_labels(items, universe)
    if stale:
        print(f"measure: {len(stale)} answer section(s) are not in the current html_tree rows; rebuild the question "
              "set (questions.py) before measuring", file=sys.stderr)
        return 1
    if args.matcher:
        factory, path = load_factory(args.matcher)
        label = f"matcher {args.matcher} (sha256 {questions.text_sha256(path)[:12]})"
    else:
        factory, label = baseline(args.min_overlap), f"{BASELINE}, min overlap {args.min_overlap}"
    result = evaluate(items, factory, universe, page_topics_of(args.register), args.k)
    label += f"; {len(universe)} sections"
    print(report(result, label))
    if args.json:
        args.json.write_text(json.dumps(dict(result, matcher=label), indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
