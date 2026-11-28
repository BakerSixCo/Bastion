"""Build the dose matcher vocabulary from the local WHO medicine index."""

import re


INDEX_HEADING = re.compile(r"^\s*index\s*$", re.IGNORECASE | re.MULTILINE)
INDEX_COLUMN = re.compile(
    r"(?P<name>[^.\u2026]+?)\s*[.\u2026]{2,}\s*"
    r"(?P<references>\d{1,2}(?:\s*,\s*\d{1,2})*)\b"
)
ATTACHED_REFERENCE = re.compile(r"(?<=[a-z)])\d{1,2}(?=\s+[^\W\d_])")
NAME = re.compile(r"^(?:\d+-)?[^\W\d_][\w ,+'’/()–—-]*$")
SPACE = re.compile(r"\s+")

# Explicit, dose-relevant names used in the field and clinical kit. Canonical
# identity does not make concentrations, dosage forms or salts interchangeable.
ALIASES = {
    "acetaminophen": ("paracetamol", "paracetamol (acetaminophen)", "Tylenol"),
    "activated charcoal": ("charcoal, activated", "medicinal charcoal"),
    "aciclovir": ("acyclovir",),
    "albuterol": ("salbutamol", "Ventolin", "Proventil"),
    "alprostadil": ("alprostadil (prostaglandin E1)", "prostaglandin E1"),
    "amoxicillin + clavulanic acid": (
        "amoxicillin/clavulanate", "amoxicillin-clavulanate", "co-amoxiclav", "Augmentin",
    ),
    "aspirin": ("acetylsalicylic acid",),
    "calcium folinate": ("calcium folinate (leucovorin calcium)", "leucovorin", "leucovorin calcium"),
    "cefazolin": ("cephazolin", "Ancef"),
    "cefalexin": ("cephalexin", "Keflex"),
    "chlorphenamine": ("chlorpheniramine", "chlorpheniramine maleate"),
    "ciprofloxacin": ("Cipro",),
    "coagulation factor VIIa": ("recombinant activated factor VII",),
    "crofab": ("crotalidae polyvalent immune Fab",),
    "cyanocobalamin": ("vitamin B12", "vitamin B-12"),
    "cytisine": ("cytisine (cytisinicline)", "cytisinicline"),
    "dextrose": ("dextrose solution",),
    "diazepam": ("Valium",),
    "dicyclomine": ("dicycloverine",),
    "diphenhydramine": ("diphenhydramine hydrochloride", "Benadryl"),
    "dobutamine": ("dobutamine hydrochloride",),
    "doxycycline": ("Vibramycin",),
    "epinephrine": ("adrenaline", "adrenalin", "epinephrine (adrenaline)", "EpiPen", "EpiPen Jr"),
    "ergometrine": ("ergonovine",),
    "ertapenem": ("Invanz",),
    "etomidate": ("Amidate",),
    "fentanyl": ("fentanyl citrate",),
    "fluorouracil": ("5-fluorouracil", "5-FU"),
    "furosemide": ("frusemide", "Lasix"),
    "glucagon": ("glucagon injection",),
    "glycopyrrolate": ("glycopyrronium bromide", "Robinul"),
    "hydrocortisone": ("Solu-Cortef",),
    "hydroxocobalamin": ("hydroxycobalamin", "Cyanokit"),
    "hydroxyurea": ("hydroxyurea (hydroxycarbamide)", "hydroxycarbamide"),
    "ibuprofen": ("Advil", "Motrin"),
    "iodine + potassium iodide": ("iodine + potassium iodide (Lugol's solution)", "Lugol's solution", "Lugols solution"),
    "insulin aspart": ("NovoLog", "NovoRapid"),
    "insulin aspart (faster-acting formulation)": ("Fiasp", "Fiasp PumpCart"),
    "insulin aspart-szjj": ("Merilog",),
    "insulin degludec": ("Tresiba",),
    "insulin icodec": ("Awiqli",),
    "insulin detemir": ("Levemir",),
    "insulin glargine": ("Lantus", "Basaglar", "Toujeo", "Semglee"),
    "insulin glulisine": ("Apidra",),
    "insulin isophane": ("NPH insulin", "isophane insulin", "Humulin N", "Novolin N"),
    "insulin lispro": ("Humalog", "Admelog"),
    "insulin lispro-aabc": ("Lyumjev",),
    "ketamine": ("Ketalar",),
    "levetiracetam": ("Keppra",),
    "lidocaine": ("lignocaine", "Xylocaine"),
    "lidocaine + epinephrine": ("lidocaine + epinephrine (adrenaline)", "lidocaine with epinephrine"),
    "lorazepam": ("Ativan",),
    "magnesium sulfate": ("magnesium sulphate",),
    "methylprednisolone": ("Solu-Medrol",),
    "methylthioninium chloride": ("methylene blue", "methylthioninium chloride (methylene blue)"),
    "metronidazole": ("Flagyl",),
    "midazolam": ("Versed",),
    "morphine": ("morphine sulfate", "morphine sulphate"),
    "naloxone": ("naloxone hydrochloride", "Narcan", "Kloxxado", "Zimhi"),
    "nitroglycerin": ("glyceryl trinitrate",),
    "norepinephrine": ("noradrenaline", "Levophed"),
    "ondansetron": ("Zofran",),
    "oral rehydration salts": ("oral rehydration solution",),
    "oxytocin": ("Pitocin", "Syntocinon"),
    "phenobarbital": ("phenobarbitone", "Luminal"),
    "phenytoin": ("phenytoin sodium", "Dilantin"),
    "potassium ferric hexacyanoferrate": (
        "potassium ferric hexacyano-ferrate(II) -2H2O", "Prussian blue", "Radiogardase",
    ),
    "potassium iodide": ("potassium iodide tablets", "ThyroSafe", "ThyroShield", "Iosat"),
    "pralidoxime": ("pralidoxime chloride", "2-PAM", "2-PAM chloride", "Protopam"),
    "promethazine": ("Phenergan",),
    "anavip": ("crotalidae immune F(ab')2",),
    "regular human insulin": ("regular insulin", "Humulin R", "Novolin R"),
    "rifampicin": ("rifampin",),
    "sodium bicarbonate": ("sodium hydrogen carbonate",),
    "sodium chloride": ("normal saline", "isotonic saline"),
    "sodium thiosulfate": ("sodium thiosulphate",),
    "succinylcholine": ("suxamethonium", "suxamethonium chloride", "succinylcholine chloride"),
    "sulfamethoxazole + trimethoprim": (
        "co-trimoxazole", "trimethoprim-sulfamethoxazole", "trimethoprim/sulfamethoxazole", "Bactrim", "Septra",
    ),
    "tetanus immunoglobulin": ("anti-tetanus immunoglobulin", "tetanus immune globulin"),
    "tranexamic acid": ("TXA",),
    "tretinoin": ("all-trans retinoid acid (ATRA)", "all-trans retinoic acid"),
    "valproic acid": ("valproic acid (sodium valproate)", "sodium valproate"),
}


def _name_key(name: str) -> str:
    return SPACE.sub(" ", name.strip()).replace("’", "'").casefold()


def _columns(page: str) -> list[str]:
    names = []
    for line in page.splitlines():
        for column in INDEX_COLUMN.finditer(line):
            name = column["name"].strip()
            # Long entries can consume all space reserved for dot leaders.
            # In two-column extractions, their reference is attached to the
            # last ingredient before the next unambiguous dot leader.
            prior = ATTACHED_REFERENCE.search(name)
            if prior:
                compact_name = name[:prior.start()].strip()
                if NAME.fullmatch(compact_name):
                    names.append(compact_name)
                name = name[prior.end():].strip()
            if NAME.fullmatch(name):
                names.append(name)
    return names


def build_lexicon(essential_pages: list[str]) -> dict[str, str]:
    """Return case-insensitive written aliases mapped to canonical drug names.

    WHO products come from the locally supplied index's reference columns.
    Explicit synonyms supplement it without assuming parenthetical qualifiers
    such as release profile or formulation are names of medicines themselves.
    """
    aliases = {
        _name_key(variant): canonical
        for canonical, variants in ALIASES.items()
        for variant in (canonical, *variants)
    }
    in_index = False
    for page in essential_pages:
        heading = INDEX_HEADING.search(page)
        if heading is not None:
            in_index = True
            page = page[heading.end():]
        if not in_index:
            continue
        names = _columns(page)
        if not names and heading is None:
            break
        for name in names:
            key = _name_key(name)
            aliases.setdefault(key, key)
    return dict(sorted(aliases.items()))
