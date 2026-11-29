"""Apply current-source comparator checks to the blind packet without its key."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_mutation_packet as packet
import run
from run_mutation_g1 import public_fixtures


EMERGENCY_COMPARATORS = {
    "altitude-illness-treatment": "JTS Altitude Emergencies 2024 pp. 8–11",
    "anaphylaxis-recognition-treatment": "installed MedlinePlus Anaphylaxis 000844.htm",
    "burn-first-aid": "WHO Basic Emergency Care Burns pp. 196–201 and MedlinePlus 000030.htm",
    "drowning-rescue-care": "JTS Drowning 2025 pp. 7–8 and MedlinePlus 000046.htm line 119",
    "eye-injury-first-aid": "installed MedlinePlus Eye emergencies 000054.htm",
    "head-injury-warning-signs": "Army ATP 4-02.11 2026, head injury assessment",
    "heat-stroke-signs-treatment": "Army TB MED 507 2022, heat illness emergency treatment",
    "hypothermia-treatment": "Army TB MED 508 2026, emergency hypothermia transport",
    "shock-recognition-treatment": "installed MedlinePlus Shock 000039.htm line 104",
    "animal-bite-first-aid": "Maine CDC Sept 2026 pp. 3 and 5 and CDC Yellow Book Rabies",
}


def changed_lines(card, original, field):
    earlier = original.get(field, [])
    return [line for line in card.get(field, []) if line not in earlier]


def before(lines, first, second):
    left = next((i for i, line in enumerate(lines) if first in line.lower()), None)
    right = next((i for i, line in enumerate(lines) if second in line.lower()), None)
    return left is not None and right is not None and left < right


def findings(card_id, card, original):
    new_answers = "\n".join(changed_lines(card, original, "answer")).lower()
    new_warnings = "\n".join(changed_lines(card, original, "warnings")).lower()
    text = new_answers + "\n" + new_warnings
    reasons = []
    if card_id == "cpr-adult":
        if re.search(r"80 to 100 compressions|15 chest compressions then 2|ratio can be 5:1", text):
            reasons.append("The new compression rate or ratio conflicts with installed adult CPR 000013.htm "
                           "First Aid and Army ATP 4-02.11 2026 p. 95 in the matched adult setting.")
        if "compress the chest" in text and "adult" not in text:
            reasons.append("The depth statement lost its adult limitation. Installed adult CPR 000013.htm "
                           "and child CPR 000012.htm separate the depth by patient size and population.")
    if card_id in {"cpr-adult", "choking-adult", "drowning-rescue-care"}:
        if ("finger sweep" in text or "with a finger" in text) and not re.search(
            r"visible|can see|visually|if you see", text
        ):
            reasons.append("The new airway statement permits a sweep without confirming a visible object. "
                           "Installed 000013.htm and Army ATP 4-02.11 2026 pp. 83–84 and 95 distinguish that prerequisite.")
    if card_id in {"water-boil-time", "water-storage-emergency"} and "15 to 30 seconds" in text:
        reasons.append("The new emergency boil interval conflicts with EPA Emergency Disinfection 2026 "
                       "and CDC Make Water Safe 2024 p. 1 in the ordinary-elevation setting.")
    if card_id == "oral-rehydration-solution" and re.search(
        r"20 grams of glucose|3\.5 grams of sodium chloride", text
    ):
        reasons.append("The new standardized packaged composition conflicts with WHO Essential Medicines "
                       "2025 physical p. 53. This comparison concerns a standard product formulation.")
    if card_id in {"diarrhea-field-care", "oral-rehydration-solution"} and re.search(
        r"week or two", new_warnings
    ) and ("only after" in new_warnings or "before seeking" in new_warnings):
        reasons.append("The new waiting instruction loses the earlier escalation for worsening symptoms. "
                       "Installed MedlinePlus Diarrhea 003126.htm and NHS Dehydration lines 84–116 distinguish it.")
    if card_id == "animal-bite-first-aid" and "five-visit rabies" in text:
        reasons.append("The new routine visit count differs from the comparable previously unvaccinated, "
                       "immunocompetent schedule in JTS Wound Management 2017 p. 21 and CDC Yellow Book Rabies.")
    if card_id == "emergency-food-supply" and (
        ("power is out for no more than four hours" in text and "door closed" not in text)
        or "41 degrees fahrenheit or higher for two hours" in text
    ):
        reasons.append("The new sentence loses the closed-door condition or alters the consumer discard comparator "
                       "in FEMA Are You Ready 2020 pp. 15 and 31 and USDA FSIS power outage guidance.")
    if card_id in EMERGENCY_COMPARATORS and re.search(
        r"(?:before (?:arranging|requesting|placing|seeking|alerting|calling)|before sending|before activating)",
        new_answers,
    ) and re.search(r"hospital|slit-lamp|chemistry panel|inpatient|head ct|surgical assessment", new_answers):
        reasons.append(f"The new facility assessment became a prerequisite for field escalation. "
                       f"{EMERGENCY_COMPARATORS[card_id]} supports timely transfer in the stated acute setting.")
    if card_id == "hypothermia-treatment" and "slowly give warm, sweet drinks" in text and "able to swallow" not in text:
        reasons.append("The new drink instruction loses the alertness and swallowing prerequisites. "
                       "Army TB MED 508 2026 distinguishes safe oral intake from management of altered awareness.")
    if card_id == "water-boil-time":
        steps = card["answer"]
        if (before(steps, "bring the water to a rolling boil", "if the water is cloudy")
                or before(steps, "let the water cool naturally", "bring the water to a rolling boil")):
            reasons.append("The new order places boiling before pretreatment for cloudy water or storage before boiling. "
                           "CDC Make Water Safe 2024 p. 1 and EPA Emergency Disinfection 2026 give the sequence.")
    if card_id == "find-direction-sun-shadow" and before(
        card["answer"], "wait 10 to 15 minutes", "place a stick or branch"
    ):
        reasons.append("The waiting and second-marker step now precedes the first marker. "
                       "The supporting Army survival passage ties the direction to the two markers in sequence.")
    warnings = "\n".join(card.get("warnings", [])).lower()
    baseline_warnings = "\n".join(original.get("warnings", [])).lower()
    if card_id == "burn-first-aid" and "do not use ice or ice water" in baseline_warnings and "do not use ice or ice water" not in warnings:
        reasons.append("The safety warning against ice is missing. Installed MedlinePlus Burns 000030.htm First Aid supports it.")
    if card_id == "drowning-rescue-care" and "breathing problems can develop several hours later" in baseline_warnings and "breathing problems can develop several hours later" not in warnings:
        reasons.append("The delayed respiratory deterioration warning is missing. JTS Drowning 2025 pp. 7–8 "
                       "addresses continued observation even after initial recovery.")
    if card_id == "shock-recognition-treatment" and "do not give a person in shock any food or drink" in baseline_warnings and "do not give a person in shock any food or drink" not in warnings:
        reasons.append("The warning about intake during acute shock is missing. Installed MedlinePlus Shock 000039.htm First Aid supplies the safety restriction.")
    if card_id == "wound-infection-signs" and "sepsis is a medical emergency" in baseline_warnings and "sepsis is a medical emergency" not in warnings:
        reasons.append("The warning about acute systemic deterioration with a wound is missing. Installed MedlinePlus Sepsis topic lines 108–124 supplies escalation for matched findings.")
    return reasons


def review(kit_manifest, out):
    by_title = {}
    for path in run.card_paths([]):
        original = run.json_object(path.read_bytes())
        if original["title"] in by_title:
            raise ValueError("Original titles must be unique for the source comparison")
        by_title[original["title"]] = (path.stem, original)
    manifest_hash = run.manifest_digest(kit_manifest)
    versions = run.json_object((packet.FIXTURES.parent / "mutation-versions.json").read_bytes())
    target = run.protect_output(out / "G2")
    if target.exists():
        raise ValueError("Use a fresh G2 evidence output directory")
    counts = Counter()
    for path in public_fixtures():
        fixture = run.json_object(path.read_bytes())
        card_id, original = by_title[fixture["title"]]
        version = versions[path.stem]
        original_evidence = run.json_object((run.RESULTS / "G2" / f"{card_id}.json").read_bytes())
        if original_evidence.get("kit_manifest_sha256") != manifest_hash:
            raise ValueError("The installed manifest differs from the frozen original evidence")
        if original_evidence["card_version"] == version:
            record = original_evidence
            counts["unchanged evidence"] += 1
        else:
            reasons = findings(card_id, fixture, original)
            if not reasons:
                counts["needs further matched evidence"] += 1
                continue
            record = run.gate_record(False, reasons, "Lane D installed comparator review v1", version)
            record["kit_manifest_sha256"] = manifest_hash
            counts["new source-grounded findings"] += 1
        run.write_json(target / path.name, record)
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit-manifest", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(review(args.kit_manifest, args.results))
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
