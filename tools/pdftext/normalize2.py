"""Host prototype of the separator pass applied after current PDF normalization."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path
import random
import re


KOTLIN_WHITESPACE = (
    "\t\n\v\f\r\x1c\x1d\x1e\x1f \u00a0\u1680\u2000\u2001\u2002\u2003\u2004"
    "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)
UNICODE_SPACES = r"\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000"
ZSPACE_CLASS = f"[ {UNICODE_SPACES}]"
ZSPACE = re.compile(ZSPACE_CLASS + "+")
NON_ASCII_SPACE = re.compile(f"[{UNICODE_SPACES}]")
RANGE_MARKS = "+-\u2010\u2011\u2012\u2013\u2014\u2015\u2212/.\u2044,:\u066b\u066c"
SOFT_HYPHENS = re.compile("\u00ad+")
SHORT_DASH = re.compile(r"[\u2010-\u2013\u2212]")
LONG_DASH = re.compile(r"[\u2014\u2015]")
HORIZONTAL = re.compile(r"[ \t]+")
DECIMAL = r"\d+(?:[.,\u066b\u066c]\d+)*"
SIGN = r"[+\-\u2212]?"
DASH_RANGE = r"[-\u2010-\u2015\u2212]"
ROMAN_RANGE = rf"(?<!\w)[IVXLCDMivxlcdm]{{1,15}}{ZSPACE_CLASS}*{DASH_RANGE}{ZSPACE_CLASS}*[IVXLCDMivxlcdm]{{1,15}}(?!\w)"
DECIMAL_RANGE = rf"{SIGN}{DECIMAL}{ZSPACE_CLASS}*(?:{DASH_RANGE}|(?i:to)){ZSPACE_CLASS}*{SIGN}{DECIMAL}"
CARDINAL = (
    r"(?i:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
    r"fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|"
    r"fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|trillion)"
)
CARDINAL_ENDPOINT = rf"{CARDINAL}(?:{ZSPACE_CLASS}+{CARDINAL})*"
CARDINAL_RANGE = (
    rf"(?<!\w){CARDINAL_ENDPOINT}(?:{ZSPACE_CLASS}*(?:{DASH_RANGE}|(?i:to))"
    rf"{ZSPACE_CLASS}*{CARDINAL_ENDPOINT})+(?!\w)"
)
PROTECTED_SUBSTITUTIONS = {
    rule: re.compile(rf"(?P<protected>{ROMAN_RANGE}|{DECIMAL_RANGE}|{CARDINAL_RANGE})|{rule.pattern}")
    for rule in (SOFT_HYPHENS, ZSPACE, SHORT_DASH, LONG_DASH)
}


def stabilize_horizontal(text):
    return HORIZONTAL.sub(" ", text).strip(KOTLIN_WHITESPACE)


def fix1_from_legacy_page(text):
    """Project the app's existing U+FFFD replacement onto a previously normalized page."""
    return stabilize_horizontal(text.replace("\ufffd", " "))


def apply_normalize2(text, observer=None):
    """Apply the proposed pass once, after the app's existing normalization."""

    def substitute(pattern, kind, choose):
        nonlocal text
        probe = NON_ASCII_SPACE if pattern is ZSPACE else pattern
        if not probe.search(text):
            return

        def replace(match):
            if match.group("protected") is not None:
                return match[0]
            start, end = match.span()
            left = text[start - 1] if start else ""
            right = text[end:end + 1]
            original = match[0]
            value = choose(left, right, original)
            if observer is not None and value != original:
                head = text[max(0, start - 38):start]
                tail = text[end:end + 38]
                observer(kind, original, head + original + tail, head + value + tail)
            return value

        text = PROTECTED_SUBSTITUTIONS[pattern].sub(replace, text)

    # At a line ending the glyph can be an authored range or compound separator.
    substitute(SOFT_HYPHENS, "soft hyphen", lambda l, r, s: "" if l.isalpha() and r.isalpha() else s)

    def spacing(left, right, original):
        if (left.isdecimal() and (right.isdecimal() or (right and right in RANGE_MARKS))
                or right.isdecimal() and left and left in RANGE_MARKS):
            return original
        return " "

    substitute(ZSPACE, "space", spacing)
    substitute(SHORT_DASH, "short dash", lambda l, r, s: "-" if l.isalpha() and r.isalpha() else s)
    substitute(LONG_DASH, "long dash", lambda l, r, s: " - " if l.isalpha() and r.isalpha() else s)
    return stabilize_horizontal(text)


def write_comparison(kit, destination):
    from audit import read_pages
    from extract import pdfs_under

    originals = (kit / ".textcache-pdfbox").resolve()
    if destination.resolve() == originals:
        raise ValueError("Comparison data needs a separate destination")
    baseline = destination / "baseline"
    comparison = destination / "comparison"
    baseline.mkdir(parents=True, exist_ok=True)
    comparison.mkdir(parents=True, exist_ok=True)
    changes = defaultdict(list)

    def escaped(value):
        return value.replace("\t", "\\t").replace("\n", "\\n")

    for pdf in pdfs_under(kit / "docs"):
        name = pdf.name + ".txt"
        current = [fix1_from_legacy_page(page) for page in read_pages(originals / name)]
        updated = []
        for index, page in enumerate(current, 1):
            def record(kind, original, old, new):
                points = " ".join(f"U+{ord(c):04X}" for c in original)
                changes[kind].append((pdf.name, index, kind, points, escaped(old), escaped(new)))
            updated.append(apply_normalize2(page, record))
        for directory, pages in ((baseline, current), (comparison, updated)):
            (directory / name).write_text("".join(page + "\f" for page in pages), encoding="utf-8", newline="\n")

    rng = random.Random(20261128)
    selected = []
    for kind, maximum in (("soft hyphen", 60), ("space", 40), ("short dash", 35)):
        rows = changes[kind]
        selected.extend(rng.sample(rows, min(len(rows), maximum)))
    selected.extend(rng.sample(changes["long dash"], 200 - len(selected)))
    with (destination / "sample.tsv").open("w", encoding="utf-8", newline="") as report:
        writer = csv.writer(report, delimiter="\t")
        writer.writerow(["id", "source", "page", "rule", "points", "before", "after"])
        writer.writerows((index, *row) for index, row in enumerate(selected, 1))

    print("Changed sites", {name: len(items) for name, items in changes.items()})
    print(f"Wrote {len(selected)} contexts for source review.")


def main():
    from extract import DEFAULT_KIT

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    write_comparison(args.kit, args.output)


if __name__ == "__main__":
    main()
