"""Entry terms for the Guides topic filter: official other names for the register's plain topic names, taken word for
word from NLM's MedlinePlus health-topics XML (owner 12-08 "Yes, build them"; guide-dense trinity point 4, a
controlled vocabulary with entry terms, like MeSH entry terms).

    tools/.venv-docling/Scripts/python -I tools/knowledge/entry-terms/build.py

The XML (public domain, US government work) is read from source/ (gitignored) and checked against its pinned SHA-256;
it is never downloaded here. Writes entry-terms.json: for each register topic name, the names that point to it, each
with the MedlinePlus topic and field it came from.

Mapping rule (fixed before measuring): a name goes to a register topic only if it names the same subject as that topic
or a part of it, never a broader one ("Snake Bites", a see-reference under Animal Bites, goes to the snakebite topics;
"Animal Bites" itself does not). Names too general to point anywhere ("Cold (Temperature)", "Water") are left out, and
so is any name for a case the topic's pages do not treat ("Septic Shock"). The map below is the whole judgement; every
name in it must be in the XML exactly as written.
"""
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source" / "mplus_topics_2026-12-08.xml"
SOURCE_URL = "https://medlineplus.gov/xml/mplus_topics_2026-12-08.xml"
SOURCE_SHA256 = "88da979b1ca2c110011dbd9978bea890fded5f069f129368ac41d1f95e3019d5"
REGISTER = HERE.parent / "source-pilot" / "register.json"
OUT = HERE / "entry-terms.json"

HEAT_EXH = "Heat exhaustion: signs and first aid"
HEAT_STROKE = "Heat stroke: signs and what to do"
HYPO = ("Hypothermia: signs to look for", "Hypothermia: what to do")
SNAKE = ("Snakebite: what to do", "Snakebite: what NOT to do")
ANIMAL = "Animal bite: first aid and rabies"

# MedlinePlus topic title -> [(name as written in the XML, the register topics it names)]. The title itself is a
# name too, listed where it applies.
MAP = {
    "Heat Illness": [("Heat Illness", (HEAT_EXH, HEAT_STROKE)), ("Heat exhaustion", (HEAT_EXH,)),
                     ("Heat stroke", (HEAT_STROKE,)), ("Sunstroke", (HEAT_STROKE,))],
    "Hypothermia": [("Hypothermia", HYPO), ("Cold-related illness", HYPO)],
    "Frostbite": [(n, ("Frostbite: what to do and what not to do",)) for n in ("Frostbite", "Chilblains", "Frostnip")],
    "Animal Bites": [("Animal Bites", (ANIMAL,)), ("Cat bites", (ANIMAL,)), ("Dog bites", (ANIMAL,)),
                     ("Snake Bites", SNAKE)],
    "Rabies": [("Rabies", (ANIMAL,)), ("Hydrophobia", (ANIMAL,))],
    "Spider Bites": [(n, ("Spider bites and scorpion stings: what to do",))
                     for n in ("Spider Bites", "Black Widow Spider Bites", "Brown Recluse Spider Bites")],
    "Insect Bites and Stings": [(n, ("Insect stings and bites: first aid",))
                                for n in ("Insect Bites and Stings", "Bug bites", "Bee Stings", "Flea Bites")],
    "Carbon Monoxide Poisoning": [(n, ("Carbon monoxide poisoning: signs and what to do",))
                                  for n in ("Carbon Monoxide Poisoning", "CO poisoning")],
    "Dehydration": [(n, ("Signs of dehydration",)) for n in ("Dehydration", "Thirst")],
    "Diarrhea": [(n, ("Diarrhea in the field: what to do",)) for n in ("Diarrhea", "Dysentery", "The runs", "The trots")],
    "Cholera": [("Cholera", ("Diarrhea in the field: what to do",))],
    "CPR": [(n, ("CPR for an adult",)) for n in ("CPR", "Cardiopulmonary resuscitation")],
    "Anaphylaxis": [(n, ("Severe allergic reaction (anaphylaxis): signs and what to do",))
                    for n in ("Anaphylaxis", "Anaphylactic shock")],
    "Shock": [("Shock", ("Shock: how to recognize it and what to do",))],
    "Head Injuries": [(n, ("Head injury: warning signs of a serious problem",))
                      for n in ("Head Injuries", "Cranial injuries", "Skull fractures", "Skull injuries")],
    "Concussion": [(n, ("Head injury: warning signs of a serious problem",))
                   for n in ("Concussion", "Brain concussion", "Brain Injury")],
    "Sprains and Strains": [(n, ("Care for a sprain or strain (RICE)",))
                            for n in ("Sprains and Strains", "Ligament Injuries", "Muscle Strain")],
    "Choking": [(n, ("Choking adult: clearing a blocked airway",)) for n in ("Choking", "Heimlich Maneuver")],
    "Eye Injuries": [("Eye Injuries", ("First aid for an eye injury",))],
    "Drowning": [("Drowning", ("Drowning: rescue and first care",))],
    "Electrical Injuries": [("Lightning Strikes", ("Lightning and thunderstorms: what to do",))],
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    if sha256(SOURCE) != SOURCE_SHA256:
        sys.exit(f"{SOURCE.name}: SHA-256 is not the pinned {SOURCE_SHA256}")
    root = ET.parse(SOURCE).getroot()
    found = {}
    for t in root:
        if t.get("language") != "English" or t.get("title") not in MAP:
            continue
        fields = [("title", t.get("title"))] + [(c.tag, c.text) for c in t if c.tag in ("also-called", "see-reference")]
        found[t.get("title")] = {"id": t.get("id"), "url": t.get("url"), "fields": fields}
    register_topics = {x for e in json.loads(REGISTER.read_text(encoding="utf-8"))["entries"] for x in e["topics"]}
    out, errors = {}, []
    for title, names in MAP.items():
        if title not in found:
            errors.append(f"no English MedlinePlus topic titled {title!r}")
            continue
        topic = found[title]
        for name, targets in names:
            field = next((f for f, text in topic["fields"] if text == name), None)
            if field is None:
                errors.append(f"{name!r} is not a name of {title!r}")
                continue
            for target in targets:
                if target not in register_topics:
                    errors.append(f"{target!r} is not a register topic")
                    continue
                entry = {"name": name, "from": f"MedlinePlus {title} ({topic['id']}), {field}", "url": topic["url"]}
                if entry not in out.setdefault(target, []):
                    out[target].append(entry)
    if errors:
        sys.exit("\n".join(errors))
    doc = {
        "about": "Official other names for the register's plain topic names (Guides topic filter entry terms). "
                 "Built by tools/knowledge/entry-terms/build.py; the mapping rule is in its docstring.",
        "source": {"url": SOURCE_URL, "sha256": SOURCE_SHA256, "dateGenerated": root.get("date-generated"),
                   "publisher": "U.S. National Library of Medicine (MedlinePlus health topics XML)",
                   "licence": "US government work (public domain)"},
        "topics": {k: out[k] for k in sorted(out)},
    }
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{sum(len(v) for v in out.values())} names for {len(out)} register topics -> {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
