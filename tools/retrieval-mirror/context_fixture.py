"""PC reproduction of the phone's three wrong-sense source reports."""
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import re

from build_index import DEFAULT_KIT, connect
from retrieve import Retriever
from zim_search import ZimLibrary


@dataclass(frozen=True)
class ContextCase:
    question: str
    expected: re.Pattern
    forbidden: re.Pattern


SPLINT = re.compile(r"\b(?:splint(?:ing)?|immobili[sz]\w*|fracture\w*)\b", re.I)
WRONG_SPLINT = re.compile(r"\b(?:shin splints?|solder\w*|iphone|espresso|sim card)\b", re.I)
CASES = (
    ContextCase("how to make a splint", SPLINT, WRONG_SPLINT),
    ContextCase("How do I treat hypothermia?", re.compile(r"\bhypothermia\b", re.I),
                re.compile(r"hyper[ -]?hypothermia|hypothermia systems?", re.I)),
    ContextCase("put splint", SPLINT, WRONG_SPLINT),
)


def evaluate_case(case, passages):
    top = passages[:5]
    rejected = [p for p in top if p.file.startswith("ifixit_") or case.forbidden.search(p.label)]
    relevant = [p for p in top if p not in rejected and case.expected.search(p.label)]
    return bool(relevant) and not rejected, rejected


def run_baseline(kit=DEFAULT_KIT):
    with closing(connect()) as db:
        mirror = Retriever(db, ZimLibrary(sorted(Path(kit).glob("*.zim"))))
        for case in CASES:
            passages = mirror.retrieve(case.question)
            passed, rejected = evaluate_case(case, passages)
            print(case.question, "PASS" if passed else "FAIL", len(rejected),
                  [p.label for p in passages], sep=" | ")


if __name__ == "__main__":
    run_baseline()
