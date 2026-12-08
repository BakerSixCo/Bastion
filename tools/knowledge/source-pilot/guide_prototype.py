"""guide-test-1: a clickable prototype of the guide screen, built from the real pilot pages (word for word, from
html_tree's rows) with the same topic filter as guide_test.py (variant A, any word), so the owner can try it before
any phone code is written. One self-contained HTML file; no network use; nothing is written to the repo.

    tools/.venv-docling/Scripts/python -I tools/knowledge/source-pilot/guide_prototype.py OUT.html
"""
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guide_test  # noqa: E402
import matcher  # noqa: E402
import questions  # noqa: E402

PINNED = ["CPR for an adult", "Choking adult: clearing a blocked airway", "Severe bleeding from an arm or leg",
          "Severe allergic reaction (anaphylaxis): signs and what to do", "Snakebite: what to do",
          "Heat stroke: signs and what to do", "Hypothermia: what to do", "Drowning: rescue and first care"]
AREA_NAMES = {"cbrn-medical": "Radiation emergencies (medical)", "first-aid": "First aid", "trauma-care": "Trauma",
              "eye-injury": "Eye injuries", "envenomation": "Bites and stings"}


def area_name(area):
    return AREA_NAMES.get(area) or area.replace("-", " ").capitalize()


def build():
    register = json.loads(questions.REGISTER.read_text(encoding="utf-8"))
    shown = {p["id"]: p for p in guide_test.PAGES}
    pages, topic_pages, topic_areas = [], collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for entry in register["entries"]:
        if entry["id"] not in shown:
            continue
        rows, _ = questions.section_rows(entry, questions.REGISTER.parent, questions.FILES)
        sections = []
        for row in rows:
            path = list(row["path"])
            if not sections or sections[-1]["path"] != path:
                sections.append({"path": path, "heads": sorted(set(matcher.words_of(" ".join(path)))),
                                 "last": sorted(set(matcher.words_of(path[-1] if path else ""))), "rows": []})
            sections[-1]["rows"].append({"k": row["kind"], "t": row.get("text") or ""})
        areas = [s["area"] for s in entry["subjects"] if s["class"] == 1]
        for topic in entry["topics"]:
            topic_pages[topic].append(entry["id"])
            topic_areas[topic].update(areas)
        pages.append({"id": entry["id"], "title": entry["title"], "publisher": entry["publisher"],
                      "date": (entry.get("lastReviewed") or {}).get("date") or entry.get("edition") or "", "url": entry["url"],
                      "topics": entry["topics"], "words": sorted(shown[entry["id"]]["words"]), "sections": sections})
    topics = [{"name": t, "area": area_name(topic_areas[t].most_common(1)[0][0]), "pages": ids}
              for t, ids in sorted(topic_pages.items())]
    idf = guide_test.Filter(guide_test.PAGES, "any").idf
    # Bar 3: every page at most 2 taps from the guide screen (a topic row, then the page; a one-page topic opens it).
    reach = {pid for t in topics for pid in t["pages"]}
    assert reach == {p["id"] for p in pages}, "a page is in no topic"
    return {"pages": pages, "topics": topics, "pinned": [t for t in PINNED if t in topic_pages],
            "idf": idf, "functionWords": sorted(matcher.FUNCTION_WORDS)}


def main(out):
    data = build()
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\u003c")
    html = (HERE / "guide_prototype.html").read_text(encoding="utf-8").replace("__DATA__", blob)
    Path(out).write_text(html, encoding="utf-8")
    print(f"{len(data['pages'])} pages, {len(data['topics'])} topics, {len(data['pinned'])} pinned; every page at most "
          f"2 taps from the guide screen; {len(html) // 1024} KB -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
