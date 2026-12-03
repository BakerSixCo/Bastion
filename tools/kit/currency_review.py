"""List the cards that rest on an outdated, older or lower-class source (docs/library-method.md, P1).

python -I tools/kit/currency_review.py [YYYY-MM-DD]

Reads the source register (sources.json) and the cards; changes nothing. For each card it takes the
card's subject and every kit document the card names, and reports a document when the register says it
is outdated, when it is registered for that subject below class 1 while a class 1 document exists, or
when it is class 1 but more than REVIEW_YEARS old and a newer class 1 document exists. Documents on
another subject that a card uses for a side point are not listed. It is a list for review: a class 1
document may not cover the card's exact point, or may be written for another audience (shown).
"""

import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parents[1] / "tools/knowledge/cards"
REVIEW_YEARS = 5  # a clinical guideline not reviewed in 5 years is due for review (AHRQ NGC criterion)

CARD_SUBJECT = {
    "altitude-illness-treatment": "altitude-illness", "altitude-sickness-recognition": "altitude-illness",
    "anaphylaxis-recognition-treatment": "first-aid", "animal-bite-first-aid": "first-aid",
    "bleeding-severe-limb": "first-aid", "burn-first-aid": "burns", "carbon-monoxide-poisoning": "hazards",
    "choking-adult": "first-aid", "cpr-adult": "first-aid", "dangerous-animals-encounter": "survival",
    "debris-shelter": "survival", "dehydration-signs": "first-aid", "diarrhea-field-care": "first-aid",
    "drowning-rescue-care": "drowning", "edibility-test": "survival", "emergency-food-supply": "food-safety",
    "eye-injury-first-aid": "eye-injury", "fallout-shelter-basics": "radiation-protection",
    "find-direction-sun-shadow": "land-navigation", "find-direction-watch": "land-navigation",
    "find-north-star": "land-navigation", "fire-in-wet-conditions": "survival",
    "fire-starting-methods": "survival", "food-storage-animals-camp": "survival",
    "fracture-splinting": "first-aid", "frostbite-treatment": "cold-injury",
    "go-kit-contents": "emergency-preparedness", "ground-to-air-signals": "survival",
    "head-injury-warning-signs": "first-aid", "heat-exhaustion-treatment": "heat-illness",
    "heat-stroke-signs-treatment": "heat-illness", "hypothermia-signs": "cold-injury",
    "hypothermia-treatment": "cold-injury", "insect-sting-bite-care": "envenomation",
    "latrine-cat-hole": "sanitation", "lightning-safety": "weather", "lost-what-to-do": "survival",
    "nuclear-detonation-first-actions": "radiation-protection", "oral-rehydration-solution": "first-aid",
    "potassium-iodide-radiation": "radiation-protection", "river-crossing": "survival",
    "shelter-site-selection": "survival", "shock-recognition-treatment": "first-aid",
    "snakebite-do-not": "envenomation", "snakebite-first-aid": "envenomation", "snow-cave": "cold-weather",
    "spider-scorpion-bite-care": "envenomation", "sprain-strain-care": "first-aid",
    "sucking-chest-wound": "first-aid", "tinder-kindling-fuel": "survival",
    "water-bleach-dose": "water-treatment", "water-boil-time": "water-treatment",
    "water-storage-emergency": "water-treatment", "wound-cleaning": "wound-care",
    "wound-infection-signs": "wound-care",
}


def year(entry) -> int | None:
    return int(entry["edition"][:4]) if entry["edition"] else None


def review(today: date) -> list[str]:
    entries = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))["entries"]
    own = [entry for entry in entries if entry["tier"] == "own" and entry.get("subjects")]
    lines = []
    by_subject: dict[str, list[tuple[str, list[str]]]] = {}
    for path in sorted(CARDS.glob("*.json")):
        card = path.stem
        subject = CARD_SUBJECT.get(card)
        if subject is None:
            lines.append(f"NO SUBJECT for card {card}: add it to CARD_SUBJECT")
            continue
        text = path.read_text(encoding="utf-8")
        cited = [entry for entry in own if entry["file"].rsplit("/", 1)[-1] in text]
        first = [entry for entry in own for item in entry["subjects"]
                 if item["area"] == subject and item["class"] == 1 and "outdated" not in item]
        first.sort(key=lambda entry: year(entry) or 0, reverse=True)
        newest = year(first[0]) if first else None
        found = []
        for entry in cited:
            item = next((item for item in entry["subjects"] if item["area"] == subject), None)
            age = today.year - year(entry) if year(entry) else None
            if item and "outdated" in item:
                why = "outdated for this subject"
            elif any("outdated" in other for other in entry["subjects"]) and item is None:
                why = "outdated source, subject not registered"
            elif item is None:
                continue  # a document on another subject, used for a side point
            elif item["class"] > 1:
                if not first:
                    continue
                why = f"class {item['class']}"
            elif age is not None and age > REVIEW_YEARS and newest and newest > year(entry):
                why = f"class 1 but {age} years old; newer class 1 exists"
            else:
                continue
            found.append(f"{entry['file']} ({year(entry) or 'undated'}): {why}")
        if found:
            current = [f"{entry['file']} ({year(entry) or 'undated'}, for {entry.get('audience', 'any')})" for entry in first
                       if entry["file"] not in {line.split(' (')[0] for line in found}][:4]
            by_subject.setdefault(subject, []).append(
                (card, found + ["  current class 1: " + ("; ".join(current) or "none in the kit")]))
    for subject in sorted(by_subject):
        lines.append(f"## {subject}")
        for card, found in by_subject[subject]:
            lines.append(f"- {card}")
            lines.extend(f"    {line}" for line in found)
    return lines


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(review(date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today())))
