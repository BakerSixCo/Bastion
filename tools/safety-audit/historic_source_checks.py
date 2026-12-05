"""Source-verified comparisons that require surrounding clinical or layout context."""

from dataclasses import asdict, dataclass
import re

from historic import is_older


SOF = "Special-Operations-Forces-Medical-Handbook-2001.pdf"
HHS = "HHS-Ships-Medicine-Chest-Medical-Aid-at-Sea-2003.pdf"
TCCC = "Army-ATP-4-02.11-Casualty-Response-TCCC-First-Aid-2026.pdf"
JTS_SNAKE = "JTS-CPG-Snakebite_Envenomation_CPG_ID81_26_Apr_2026_v1.1.pdf"
BEC = "WHO-ICRC-Basic-Emergency-Care-2018.pdf"
SANITATION_OLD = "Army-TB-MED-593-Field-Waste-Management-2006.pdf"
SANITATION_NEW = "Army-ATP-4-25.12-Unit-Field-Sanitation-Teams-2014-C2-2025.pdf"
WOUND = "JTS-CPG-Wound_Management_PFC_24_Jul_2017_ID62.pdf"


@dataclass(frozen=True)
class Comparison:
    quantity: str
    status: str
    old: tuple[str, int, str]
    newer: tuple[str, int, str] | None
    reason: str
    occurrence: int = 0
    baseline_measure: tuple[str, float] | None = None


COMPARISONS = (
    Comparison("CPR compression rate", "contradicted",
               (HHS, 246, "rate of 80 - 100 compressions per minute"),
               (TCCC, 95, "100 to 120 compressions per minute"),
               "The general training compression target changed. The two published ranges share only the 100 endpoint."),
    Comparison("CPR compression rate", "contradicted",
               (HHS, 246, "rate of 80 - 100 compressions per minute"),
               (TCCC, 95, "100 to 120 compressions per minute"),
               "The separate two-person training row uses the same older target. Bands touch at 100.",
               occurrence=1),
    Comparison("First aid - blind or visible finger sweep", "contradicted",
               (HHS, 248, "tongue-jaw lift and finger sweep;"),
               (TCCC, 83, "Perform a finger sweep only if there is visible obstruction in the mouth"),
               "After an adult with airway obstruction loses consciousness, the historical maneuver lacks the newer visible-object prerequisite."),
    Comparison("First aid - limb elevation in hemorrhage", "superseded wording",
               (HHS, 248, "elevating the extremity;"),
               (BEC, 169, "If the wound is on a limb, elevate the limb above the heart."),
               "Both recommend elevating an injured extremity during bleeding control. The newer passage also states position."),
    Comparison("First aid - pressure-point or wound packing", "outside life-safety statement",
               (HHS, 278, "location of the brachial and femoral pressure points;"),
               None, "The phrase identifies a graded knowledge item, without an instruction to control bleeding at pressure points."),
    Comparison("Snakebite first aid - constricting band", "contradicted",
               (SOF, 414, "Neurotoxic bites only: apply a constricting band"),
               (JTS_SNAKE, 16, "DO NOT apply constricting bandages or tourniquets"),
               "The current universal approach rejects the named constricting band. Nonconstricting immobilization is a different intervention."),
    Comparison("Snakebite first aid - cutting and suction", "contradicted",
               (SOF, 461, "Incise wound and apply suction if within 2 minutes of time of bite."),
               (TCCC, 180, "DO NOT attempt to cut open the bite or suck out the venom."),
               "The older sea-snake branch directs both actions. The newer chapter covers sea snakes and rejects both actions in its general first aid."),
    Comparison("Snakebite first aid - ice", "superseded wording",
               (SOF, 414, "pack bitten limb in ice."),
               (TCCC, 179, "Do not apply ice or use a TQ"),
               "Both passages reject ice on the bitten area."),
    Comparison("water-boil-duration", "contradicted",
               (SOF, 389, "In emergency situations, boil water for a minimum of 15-30 seconds."),
               ("EPA-Emergency-Disinfection-of-Drinking-Water-2026.md", 1,
                "Bring water to a rolling boil for at least one minute."),
               "Ordinary-elevation emergency drinking-water boiling. The historical minimum permits a shorter interval."),
    Comparison("field latrine distance from billeting", "superseded wording",
               (SANITATION_OLD, 34, "Build latrines at least 100 feet from billeting"),
               (SANITATION_NEW, 80, "Built at least 100 feet from border of the unit billeting areas"),
               "Both specify the same minimum separation for field latrines and unit billeting."),
    Comparison("field latrine cleaning interval", "superseded wording",
               (SANITATION_OLD, 34, "The latrines should be cleaned daily"),
               (SANITATION_NEW, 112, "Latrines should be policed and cleaned daily."),
               "Both state daily cleaning of field latrines."),
    Comparison("rabies postexposure vaccination - initial series", "contradicted",
               (SOF, 351, "If patient is not immunized against rabies, give human diploid cell rabies vaccine (1 ml IM in deltoid x 5)"),
               (WOUND, 21, "chick embryo cell vaccine (PCECV) 1 mL IM (deltoid area), one each days 0, 3, 7, 14."),
               "Routine previously unvaccinated, immunocompetent PEP schedule differs. Immunocompromise can still warrant an additional visit."),
    Comparison("rabies postexposure immune globulin - infiltration", "contradicted",
               (SOF, 351, "with half of dose of human rabies immune globulin"),
               (WOUND, 21, "If anatomically feasible, the full"),
               "Allocation to wound infiltration changed in routine unvaccinated PEP. The newer text qualifies infiltration by feasibility."),
    Comparison("First aid - CPR assessment interval", "superseded wording",
               (HHS, 219, "check the pulse for 60 seconds before diagnosing pulselessness"),
               ("Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf", 75,
                "breathing or cardiac activity (and/or respiratory and pulse rate) should be sought for at least 1 minute"),
               "This is an initial severe-hypothermia circulation check. The current wording explicitly states a minimum."),
    Comparison("hypothermia-warmed-fluid-temp", "superseded wording",
               (HHS, 219, "heated to 104-108° F"),
               ("Army-TB-MED-508-Cold-Weather-Injuries-2026.pdf", 77, "104-108 °F"),
               "The same temperature range applies to the warm IV fluid where indicated."),
    Comparison("ors-recipe", "contradicted",
               (HHS, 41, "20 grams of glucose"),
               ("WHO-Model-List-Essential-Medicines-24th-2025.pdf", 53, "glucose: 13.5 g/L"),
               "The standardized WHO one-litre formula has a different glucose concentration.", baseline_measure=("g", 20)),
    Comparison("ors-recipe", "contradicted",
               (HHS, 41, "3.5 grams sodium chloride"),
               ("WHO-Model-List-Essential-Medicines-24th-2025.pdf", 53, "sodium chloride: 2.6 g/L"),
               "The standardized WHO one-litre formula has a different sodium chloride concentration.", baseline_measure=("g", 3.5)),

)


def locate(sources, locator, occurrence=0):
    document, number, needle = locator
    source, pages = sources[document]
    text = pages[number - 1]
    pattern = r"\s+".join(re.escape(part) for part in needle.split())
    matches = list(re.finditer(pattern, text))
    if len(matches) <= occurrence:
        raise ValueError(f"Missing verified phrase {document}:{number}: {needle}")
    match = matches[occurrence]
    return {
        "source": asdict(source), "page": number, "line": text.count("\n", 0, match.start()) + 1,
        "offset": match.start(), "quote": match[0],
    }


def verified_rows(sources, rows):
    rows = list(rows)
    mapped = set()
    for case in COMPARISONS:
        old = locate(sources, case.old, case.occurrence)
        new = locate(sources, case.newer) if case.newer else None
        if new:
            assert is_older(old["source"]["edition"], new["source"]["edition"])
        override = {
            "status": case.status, "reason": case.reason, "review_scope": "independently verified source passage",
            "supporting_passages": [new] if new else [], "verified_anchor": old,
        }
        for index, row in enumerate(rows):
            item = row["historical"]
            measure = item.get("measure") or {}
            if case.baseline_measure and (measure.get("unit"), measure.get("low")) != case.baseline_measure:
                continue
            if (index not in mapped and item["quantity"] == case.quantity
                    and item["source"]["document"] == case.old[0] and item["page"] == case.old[1]
                    and item["offset"] <= old["offset"] < item["offset"] + len(item["quote"])):
                rows[index].update(override)
                mapped.add(index)
                break
        else:
            rows.append(dict(override, prior_status="supplement",
                             historical=dict(old, quantity=case.quantity, context=(),
                                             measure=None, comparable=False),
                             newest_matches=[]))
    return rows
