"""Builds the phone's guide data (owner 12-07 "Proceed" on guide-test-1; make-it-work trinity 12-07): the pilot's
official pages, word for word from html_tree's rows, grouped under the register's topic names, plus the filter's
golden cases for the phone's port of it.

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/guides_build.py

Writes android/app/src/main/assets/knowledge/guides.json and android/app/src/test/resources/guides-filter-golden.json.
Pages are the ones guide_test.py measured: not withheld by the register, with section rows. No text is written by
BASTION: titles, headings and rows are the publisher's; topic names and area names are the register's index labels.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_prototype  # noqa: E402
import guide_test  # noqa: E402
import matcher  # noqa: E402
import measure  # noqa: E402
import questions  # noqa: E402

ROOT = HERE.parents[2]
ASSET = ROOT / "android" / "app" / "src" / "main" / "assets" / "knowledge" / "guides.json"
GOLDEN = ROOT / "android" / "app" / "src" / "test" / "resources" / "guides-filter-golden.json"
GOLDEN_WORDS = GOLDEN.with_name("guides-filter-golden-words.json")      # guide_v2.py: the hybrid's word part
EXTRA = ["my buddy got bit by a rattlesnake what do I do", "what are the signs of malaria", "snake", "bleeding",
         "Heat stroke", "hypothermia what to do", "how long do I boil water", "KI dose for a child", "", "the a of",
         "dehydrated", "signs of dehydration", "my hands are burning", "bitten by a dog", "stings and bites",
         "frostbitten toes", "choked on food", "hypothermic hiker", "lightning strikes", "drowned"]


def row(r):
    out = {"kind": r["kind"], "text": r.get("text") or ""}
    if r.get("cells"):
        out["cells"] = r["cells"]
    if r.get("caption"):
        out["caption"] = r["caption"]
    return out


def build():
    register = json.loads(questions.REGISTER.read_text(encoding="utf-8"))
    entries = {e["id"]: e for e in register["entries"]}
    proto = guide_prototype.build()
    pages = []
    for p in guide_test.PAGES:
        e = entries[p["id"]]
        rows, _ = questions.section_rows(e, questions.REGISTER.parent, questions.FILES)
        sections = []
        for r in rows:
            path = list(r["path"])
            if not sections or sections[-1]["path"] != path:
                sections.append({"path": path, "rows": []})
            sections[-1]["rows"].append(row(r))
        reviewed = e.get("lastReviewed") or {}
        pages.append({"id": e["id"], "title": e["title"], "publisher": e["publisher"], "url": e["url"],
                      "sha256": e["sha256"], "edition": e.get("edition") or "",
                      "retrieved": str(e["retrieved"])[:10], "recheckBy": e["recheckBy"],
                      "lastReviewed": {"text": reviewed.get("text"), "date": reviewed.get("date")} if reviewed else None,
                      "audience": e["audience"], "subjects": [s["area"] for s in e["subjects"] if s["class"] == 1],
                      "topics": e["topics"],
                      "rights": {"basis": e["rights"]["basis"], "attribution": e["rights"]["attribution"]},
                      "sections": sections})
    return {"format": 1, "builtFrom": {"register": questions.text_sha256(questions.REGISTER),
                                       "builder": questions.text_sha256(Path(__file__))},
            "pages": pages, "topics": proto["topics"], "pinned": proto["pinned"]}


def golden(words=False):
    """The plain filter's golden cases, or (words) guide_v2.py's: the Snowball word part of the meaning hybrid."""
    import guide_v2
    f = guide_v2.candidate() if words else guide_test.Filter(guide_test.PAGES, "common")
    terms_of = guide_v2.terms_of if words else matcher.terms_of
    asked = [i["question"] for i in measure.load(questions.TUNING)]
    asked += [i["question"] for i in measure.load(HERE / "paraphrases-tuning.jsonl")] + EXTRA
    cases = []
    for q in asked:
        listed, unknown = f(q)
        cases.append({"q": q, "terms": terms_of(q), "pages": listed, "unknown": unknown})
    which = ("guide_v2.py (variant \"common\" with the Snowball stemmer: the meaning hybrid's word part); the phone's "
             "GuideFilter with Stemmer.SNOWBALL" if words else
             "guide_test.py variant \"common\", guide-tuned-1; the phone's GuideFilter")
    return {"about": f"guides_build.py: the PC filter {which} must list the same pages", "limit": guide_test.LIMIT,
            "functionWords": sorted(matcher.FUNCTION_WORDS), "cases": cases}


def main():
    data = build()
    ASSET.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(json.dumps(golden(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    GOLDEN_WORDS.write_text(json.dumps(golden(words=True), ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                            newline="\n")
    print(f"{len(data['pages'])} pages, {len(data['topics'])} topics -> {ASSET.relative_to(ROOT)} "
          f"({ASSET.stat().st_size // 1024} KB); golden -> {GOLDEN.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
