"""Menu recall and false matches for the source-card candidate list (task source-questions-1).

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/measure.py --files <snapshot folder>

A matcher is any function from a question to a ranked list of section ids; a section id is (register id, sha256,
heading path as a tuple), the same identity questions.py labels positives with. The phone lists the first k.

  menu recall   a positive is a hit when every section of its answer (a spanning answer has more than one) is among
                the first k candidates; when the same question was found on several pages, any one page's whole
                answer counts.
  false match   a negative is a false match when it gets any candidate at all (the first k is non-empty).

Both are reported with exact one-sided 95% bounds (Clopper-Pearson): a lower bound on recall, an upper bound on false
matches. The tuning set only: a file under .sealed/ is refused unless --open-holdout is given, which is for the
pilot's one holdout measurement.

The matcher shipped here is a trivial baseline (word overlap between the question and a section's page title and
heading path), so the measures run end to end. Its numbers are labelled "baseline, not the product matcher".
"""
from __future__ import annotations

import argparse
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


def section_id(label):
    return (label["id"], label["sha256"], tuple(label["path"]))


def as_id(candidate):
    """A matcher's candidate as a section id (lists from JSON become tuples)."""
    return (candidate[0], candidate[1], tuple(candidate[2]))


def answers(item):
    """Every acceptable answer of a positive: its own, then the same question's answer on other pages."""
    return [item["answer"]] + list(item.get("alternatives") or [])


def menu_recall(positives, matcher, k=5):
    rows = []
    for item in positives:
        listed = [as_id(c) for c in matcher(item["question"])[:k]]
        hit = any(all(section_id(s) in listed for s in answer) for answer in answers(item))
        rows.append({"qid": item["qid"], "kind": item["kind"], "hit": hit, "listed": len(listed)})
    hits = sum(r["hit"] for r in rows)
    return {"measure": "menu recall", "k": k, "n": len(rows), "hits": hits,
            "rate": hits / len(rows) if rows else None,
            "lower95": lower_bound(hits, len(rows)) if rows else None, "items": rows}


def false_match(negatives, matcher, k=5):
    rows = []
    for item in negatives:
        listed = list(matcher(item["question"])[:k])
        rows.append({"qid": item["qid"], "kind": item["kind"], "falseMatch": bool(listed), "listed": len(listed)})
    bad = sum(r["falseMatch"] for r in rows)
    return {"measure": "false match", "k": k, "n": len(rows), "falseMatches": bad,
            "rate": bad / len(rows) if rows else None,
            "upper95": upper_bound(bad, len(rows)) if rows else None, "items": rows}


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
    register order). Words come from the section's page title (register) and heading path only."""

    def __init__(self, sections, min_overlap=1):
        self.min_overlap = min_overlap
        self.sections = [(section_id(s), words(" ".join([s.get("title", "")] + list(s["path"])))) for s in sections]

    def __call__(self, question):
        asked = words(question)
        scored = [(len(asked & vocabulary), order, sid) for order, (sid, vocabulary) in enumerate(self.sections)]
        scored = [s for s in scored if s[0] >= self.min_overlap]
        return [sid for _, _, sid in sorted(scored, key=lambda s: (-s[0], s[1]))]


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


def evaluate(items, matcher, k):
    positives = [i for i in items if i["kind"] in questions.POSITIVE_KINDS]
    negatives = [i for i in items if i["kind"] in questions.NEGATIVE_KINDS]
    recall = menu_recall(positives, matcher, k)
    false = false_match(negatives, matcher, k)
    by_kind = {}
    for kind in questions.KINDS:
        if kind in questions.POSITIVE_KINDS:
            rows = [r for r in recall["items"] if r["kind"] == kind]
            if rows:
                by_kind[kind] = {"n": len(rows), "hits": sum(r["hit"] for r in rows)}
        else:
            rows = [r for r in false["items"] if r["kind"] == kind]
            if rows:
                by_kind[kind] = {"n": len(rows), "falseMatches": sum(r["falseMatch"] for r in rows)}
    return {"recall": recall, "falseMatch": false, "byKind": by_kind}


def report(result, label):
    recall, false = result["recall"], result["falseMatch"]
    pct = lambda x: "n/a" if x is None else f"{100 * x:.1f}%"
    lines = [f"{label}; k = {recall['k']}",
             f"menu recall: {recall['hits']}/{recall['n']} = {pct(recall['rate'])} "
             f"(one-sided 95% lower bound {pct(recall['lower95'])})",
             f"false match: {false['falseMatches']}/{false['n']} = {pct(false['rate'])} "
             f"(one-sided 95% upper bound {pct(false['upper95'])})"]
    for kind, part in result["byKind"].items():
        if "hits" in part:
            lines.append(f"  {kind}: {part['hits']}/{part['n']} in the menu")
        else:
            lines.append(f"  {kind}: {part['falseMatches']}/{part['n']} got a candidate")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", type=Path, default=questions.TUNING, help="question set (default: the tuning set)")
    parser.add_argument("--register", type=Path, default=questions.REGISTER)
    parser.add_argument("--files", type=Path, default=questions.FILES, help="snapshot folder")
    parser.add_argument("--html-tree", type=Path, help="folder holding html_tree.py (until html-tree-1 merges)")
    parser.add_argument("-k", type=int, default=5, help="candidates the phone lists (default 5)")
    parser.add_argument("--min-overlap", type=int, default=1, help="baseline: shared words needed to list a section")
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
    universe = questions.section_universe(args.register, args.files, args.html_tree)
    stale = stale_labels(items, universe)
    if stale:
        print(f"measure: {len(stale)} answer section(s) are not in the current html_tree rows; rebuild the question "
              "set (questions.py) before measuring", file=sys.stderr)
        return 1
    matcher = OverlapMatcher(universe, args.min_overlap)
    result = evaluate(items, matcher, args.k)
    label = f"{BASELINE}, min overlap {args.min_overlap}; {len(universe)} sections"
    print(report(result, label))
    if args.json:
        args.json.write_text(json.dumps(dict(result, matcher=label), indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
