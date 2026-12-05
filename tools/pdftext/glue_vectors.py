"""Host SQLite checks for the proposed, conservative PDF text normalization."""

from contextlib import closing
from dataclasses import dataclass
import json
import re
import sqlite3
import unicodedata

from extract import KOTLIN_WHITESPACE, normalize_pdf


ZSPACE_RUN = re.compile(r"[ \u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]+")
DASH = re.compile(r"[\u2010-\u2015\u2212]")
SOFT_WRAP = re.compile("\u00ad\n")


def neighbors(text, match):
    left = text[match.start() - 1] if match.start() else ""
    return left, text[match.end():match.end() + 1]


def proposal(raw):
    """Reference for Kotlin test vectors, following existing ASCII dehyphenation."""
    text = normalize_pdf(raw)

    def join_soft_wrap(match):
        left, right = neighbors(text, match)
        if left.isalpha() and right and unicodedata.category(right) == "Ll":
            return ""
        return match[0]

    text = SOFT_WRAP.sub(join_soft_wrap, text).replace("\u00ad", "")

    def normalize_spaces(match):
        left, right = neighbors(text, match)
        return match[0] if left.isdecimal() and right.isdecimal() else " "

    text = ZSPACE_RUN.sub(normalize_spaces, text)

    def normalize_dash(match):
        left, right = neighbors(text, match)
        if left.isalpha() and right.isalpha():
            return " " if match[0] in "\u2014\u2015" else "-"
        return match[0]

    text = DASH.sub(normalize_dash, text)
    return re.sub("[ \t]+", " ", text).strip(KOTLIN_WHITESPACE)


@dataclass(frozen=True)
class Vector:
    name: str
    raw: str
    expected: str
    prefix: str
    current_hit: bool
    proposal_hit: bool


VECTORS = (
    Vector("no_break_space", "Field\u00a0Guide", "Field Guide", "guide", False, True),
    Vector("mixed_spacing", "Field\u2002\u2009\u202fGuide", "Field Guide", "guide", False, True),
    Vector("figure_space", "Field\u2007Guide", "Field Guide", "guide", False, True),
    Vector("ideographic_space", "Field\u3000Guide", "Field Guide", "guide", False, True),
    Vector("digit_grouping", "count 1\u202f000", "count 1\u202f000", "000", False, False),
    Vector("mixed_digit_grouping", "count 1\u2009\u202f000", "count 1\u2009\u202f000", "000", False, False),
    Vector("value_and_unit", "width 8\u2009mm", "width 8 mm", "mm", False, True),
    Vector("hyphen", "cross\u2010link", "cross-link", "link", False, True),
    Vector("nonbreaking_hyphen", "cross\u2011link", "cross-link", "link", False, True),
    Vector("figure_dash", "cross\u2012link", "cross-link", "link", False, True),
    Vector("en_dash", "open\u2013closed", "open-closed", "closed", False, True),
    Vector("em_dash", "north\u2014anchor", "north anchor", "anchor", False, True),
    Vector("horizontal_bar", "north\u2015anchor", "north anchor", "anchor", False, True),
    Vector("minus_between_letters", "expression x\u2212a", "expression x-a", "a", False, True),
    Vector("hard_wrap", "cross\u2011\nlink", "cross\u2011\nlink", "link", True, True),
    Vector("numeric_figure_dash", "pages 3\u20125", "pages 3\u20125", "5", False, False),
    Vector("numeric_en_dash", "pages 3\u20135", "pages 3\u20135", "5", False, False),
    Vector("numeric_em_dash", "figure 8\u2014label", "figure 8\u2014label", "label", False, False),
    Vector("numeric_horizontal_bar", "figure 8\u2015label", "figure 8\u2015label", "label", False, False),
    Vector("numeric_minus", "label \u221212", "label \u221212", "12", False, False),
    Vector("dash_run_preserved", "north\u2014\u2014anchor", "north\u2014\u2014anchor", "anchor", False, False),
    Vector("soft_hyphen_inline", "petro\u00adleum", "petroleum", "petroleum", False, True),
    Vector("soft_hyphen_wrap", "petrol\u00ad\r\neum", "petroleum", "petroleum", False, True),
    Vector("soft_hyphen_paragraph", "petrol\u00ad\n\neum", "petrol\n\neum", "petroleum", False, False),
    Vector("soft_hyphen_heading", "petrol\u00ad\nEngine", "petrol\nEngine", "engine", True, True),
    Vector("ascii_hyphen_wrap", "petrol-\neum", "petroleum", "petroleum", True, True),
    Vector("apostrophe", "home\u2019s anchor", "home\u2019s anchor", "s", False, False),
    Vector("accent_preserved", "cafe\u0301teria", "cafe\u0301teria", "teria", False, False),
    Vector("replacement_separate", "field\ufffdguide", "field\ufffdguide", "guide", False, False),
)


def prefix_hit(db, content, prefix):
    db.execute("DELETE FROM idx")
    db.execute("INSERT INTO idx VALUES (?)", (content,))
    query = f'"{prefix}*"'
    return db.execute("SELECT 1 FROM idx WHERE idx MATCH ?", (query,)).fetchone() is not None


def kotlin_string(value):
    return json.dumps(value, ensure_ascii=True).replace(r"\f", r"\u000c")


def main():
    print("case", "input_kotlin", "expected_kotlin", "prefix", "baseline_hit", "proposal_hit", sep="\t")
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE VIRTUAL TABLE idx USING fts4(content)")
        for case in VECTORS:
            current_hit = prefix_hit(db, normalize_pdf(case.raw), case.prefix)
            actual = proposal(case.raw)
            proposal_hit = prefix_hit(db, actual, case.prefix)
            if (actual, current_hit, proposal_hit) != (case.expected, case.current_hit, case.proposal_hit):
                raise ValueError(f"unexpected normalization or FTS4 result for {case.name}")
            print(
                case.name, kotlin_string(case.raw), kotlin_string(actual), case.prefix,
                int(current_hit), int(proposal_hit), sep="\t",
            )


if __name__ == "__main__":
    main()
