"""Planted-defect test for the source-card gates (task source-cards-1): the release gate for the code.

A fixture library is generated with a fixed seed: real PDF files written here (Helvetica text, WinAnsi encoding),
each with the section-tree rows a correct parser would export for it (text, heading paths, page boxes, table cells
with cell boxes, footnotes), a register entry with rights, and overlap labels. tools/knowledge/source_cards.py builds
cards from it; the units that pass every gate are the clean pool. Clean units that show a table are rejected by the
PDF table rule alone (Parse check: tables wait for phase 2); the classes that need a table also draw on them, and the
clean controls with a table must each fail that rule and nothing else. For each defect class at least --per-class
defective copies of passing units are made (seeded), and all seven gates run on every copy. A copy counts as caught
only if the gate meant for its class rejects it; the other gates that also fired are reported. Parse corruption is
planted in the tree export (the PDF is unchanged), so only the comparison with the PDF text layer can see it; a
dangling cross-reference, or a first row that opens with a reference whose antecedent is outside the unit ("These
symptoms...", "It is red..."), is written into the PDF and the tree alike, so only Stands alone can see it. 100 clean
units from separately generated fixture documents run as controls.

Medical is decided per unit: two classes plant a medical term only in a unit's heading path, or only in a warning the
unit inherits, in a document from a trained source that also lists a medical subject area; Audience must reject both,
and the same unit without the planted term (its "twin") must pass. Register flags not on the (empty) allow-list and a
scope that says the entry is not carded must fail both Current and Rights.

HTML part: html_tree's real publisher fixture pages (tools/library/html-fixtures/) as a lay-source register;
html_tree (tools/library/html_tree.py) builds their rows and the same gates run on them. The lab's copy of each page
has its images and embedded media removed (byte-level deletions), so its sections pass Whole; the unchanged pages are
tested in test_source_cards.py. HTML classes: changed word, dropped row, dropped warning, rows out of order, snapshot
hash mismatch, recheckBy passed, unknown flag, not-carded scope, and a skipped image or media put back into the
unit's section or the parent section it inherits from (page, register and html_tree rows consistent; valid only where
html_tree notes it, including an image with alt text marked role=presentation or aria-hidden; the same page with an
alt="" image must pass Whole), a paragraph opening with an unresolved reference put in as the section's first row, a
links-only subsection (or links with fewer than 8 other words; the twin adds a sentence of guidance), a footnote mark
whose footnote is in a reference list on the page but not in the card (twins: "TM", and the bare <sup> mark with no
label on the page, an exponent), and a card titled with its last heading only.
A twin that fails anywhere fails the whole run, whatever the later plants of its class do.
The fixture pages are few, so the HTML classes reuse their passing units with different seeded defects; the base
units per class are reported. The HTML part needs lxml (tools/.venv-docling); a run without it fails.

These are code checks, so a miss is a bug to fix. The fixture PDFs are simple (one column, standard fonts, no
images): this proves each gate catches its defect; how often the gates reject clean units of real Docling output is
measured by the pilot, not here.

    tools\\.venv-docling\\Scripts\\python -I tools/knowledge/source_cards_plants.py [--seed 20261207]
        [--per-class 60] [--json results.json]
"""
from __future__ import annotations

import argparse
from collections import Counter
import contextlib
import copy
import hashlib
from html import unescape
import io
import json
from pathlib import Path
import random
import re
import sys
import tempfile
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import source_cards as sc  # noqa: E402

pack = sc.pack
SEED = 20261207

# ---------------------------------------------------------------------------------------------------------------
# Fixture text. Plain sentences, cautions only where meant (checked against the pattern data on generation).

MEDICAL_SENTENCES = [
    "Apply firm, direct pressure to the wound for {n} minutes.",
    "Check breathing and pulse every {n} minutes until help arrives.",
    "Cool the burn under cool running water for {n} minutes.",
    "Raise the injured arm about {n} inches if moving it causes no pain.",
    "Give sips of water if the person is awake, about {n} ounces at a time.",
    "Loosen tight clothing around the neck, chest and waist.",
    "Cover the person with a blanket and keep them lying down.",
    "Call for help and stay with the person.",
    "Wash your hands for at least {n} seconds after giving care.",
    "A pulse over {n} beats per minute can be a sign of shock.",
    "Hold the dressing in place with a bandage {n} inches wide.",
    "Keep the injured part still for {n} hours.",
    "Write down the time and repeat the check after {n} minutes.",
    "Watch for pale, cool and clammy skin.",
    "Place a clean cloth over the wound and press firmly.",
    "Move the person out of the sun to a cool place.",
]
FIELD_SENTENCES = [
    "Count about {n} paces for every 100 meters on flat ground.",
    "Check the compass bearing every {n} minutes while walking.",
    "Mark the route every {n} meters with a strip of tape.",
    "Build the shelter {n} feet from the water and away from dead trees.",
    "A small fire needs about {n} armloads of dry wood for the night.",
    "Keep the signal mirror within {n} inches of your eye when aiming.",
    "Rest for {n} minutes every hour on a long march.",
    "Carry {n} liters of water for each day of travel.",
    "Fold the map so the area you need is on top.",
    "Face the direction of travel and hold the compass level.",
    "Choose a campsite on high, dry ground.",
    "Check your boots and socks every evening.",
]
STEPS = {
    True: ["Put on gloves if you have them.", "Expose the wound.", "Press a clean cloth on it.",
           "Wrap a bandage around the cloth.", "Check the skin beyond the bandage.", "Keep the person warm."],
    False: ["Orient the map to north.", "Find two landmarks you can see.", "Take a bearing to each one.",
            "Draw the back bearings on the map.", "Mark where the lines cross.", "Check the result on the ground."],
}
INTROS = {
    True: ["This chapter covers common injuries and the care to give.",
           "The section describes what to look for and what to do.",
           "These pages describe care you can give with a basic kit.",
           "Read each part through once when there is time to spare."],
    False: ["This chapter explains how to find your way and stay safe outdoors.",
            "The section describes the tools you need and how to use them.",
            "These pages describe skills you can practise on a day walk.",
            "Read each part through once when there is time to spare."],
}
CAUTIONS = {
    True: ["Do not give aspirin to children under {n} years.", "Give this care only if you are trained.",
           "Before you begin, put on gloves if you have them.", "Do not give this care to infants under {n} months.",
           "Never move a person with a neck injury unless there is danger.",
           "Pregnant women should rest on the left side."],
    False: ["Do not light a signal fire unless you need rescue.", "Before you start, tell someone where you are going.",
            "Never walk alone at night in rough country.", "Use a knife only if you are trained."],
}
WARNINGS = {
    True: ["Do not remove an object stuck in a wound.", "Do not give anything by mouth to a person who is not awake.",
           "Do not put ice directly on the skin.", "Never leave a person who is having trouble breathing."],
    False: ["Do not build a fire under low branches.", "Do not cross fast water deeper than your knees.",
            "Never drink water from a stream without treating it."],
}
FOOTNOTES = {
    True: ["Seek medical care if it lasts more than {n} hours.", "Times are for a person of average size.",
           "Use clean water if you have it."],
    False: ["Based on a pace of {n} steps per minute.", "Distances are for a person carrying a light pack.",
            "Use a lighter load in deep snow."],
}
CHAPTERS = {True: ["Bleeding", "Burns", "Shock", "Heat and cold", "Breathing"],
            False: ["Maps", "Compass", "Shelter", "Fire", "Signals"]}
SECTIONS = {True: ["What to look for", "What to do", "Small wounds", "Large wounds", "After care", "When to get help"],
            False: ["Getting ready", "On the move", "At camp", "Bad weather", "Finding water", "Staying found"]}
COLUMNS = {True: ["Signs", "Time", "Amount", "Rate", "Limit", "Count"],
           False: ["Ground", "Paces", "Minutes", "Liters", "Meters", "Count"]}
ROW_LABELS = {True: ["Pulse", "Skin", "Breathing", "Pain", "Swelling", "Color", "Fever", "Thirst"],
              False: ["Flat ground", "Hills", "Sand", "Snow", "Forest", "Brush", "Rock", "Mud"]}
CAPTIONS = {True: ["Signs to watch for", "How long to cool a burn", "Checks and times"],
            False: ["Paces per distance", "Water needed per day", "Rest and march times"]}
WORDS = ["warm", "cold", "left", "right", "always", "slowly", "quickly", "dry", "wet", "upper", "lower", "tight"]
# One planted cross-reference per variant; each target is outside the unit by construction.
XREFS = [
    "See paragraph 9-14 for more information.", "Repeat the steps above if needed.",
    "Use the doses in Table 9-9.", "Treat the wound as described in the previous section.",
    "See Figure 9-2 for the hand position.", "See page 98 for the checklist.", "Refer to the section on burns.",
    "See also: Shock.", "This is covered in the next chapter.", "See FM 4-25.11.", "Go back to step 7.",
    "As described earlier, keep the person warm.", "See Chapter 9.", "Complete the form in Appendix C.",
    "See section 9.4.", "Repeat the checks described later in this chapter.", 'See "Treating Shock" for details.',
    "The aforementioned signs may return.", "Read the signs listed below.", "Use the table below.",
    # Lead-ins found by reading the pilot's card sample: what they introduce is not in the unit.
    "Pay attention to the following signs and symptoms.", "Follow these simple steps:",
    "HOW TO STAY SAFE IN AN EMERGENCY",
]
FORWARD = {"Read the signs listed below.", "Use the table below.", "Pay attention to the following signs and symptoms.",
           "Follow these simple steps:", "HOW TO STAY SAFE IN AN EMERGENCY"}
# Medical words planted into field-skills documents (medical per unit: the term alone makes a unit medical).
MEDICAL_HEADINGS = ["First aid", "Injuries", "Burns", "Bleeding", "Hypothermia", "Snakebite", "Casualty care",
                    "Frostbite"]
MEDICAL_WARNINGS = ["Do not move a casualty with a neck injury.", "Treat every snakebite as an emergency.",
                    "Watch for hypothermia in wet weather.", "Do not give medication to a person who is unconscious.",
                    "Stop severe bleeding before anything else.", "Check fingers and toes for frostbite every hour."]
FLAGS = ["conflicts-with-newer-source", "medical-sections-outdated", "policy-page-indirect", "rights-unverified",
         "fixture-flag-never-seen-before"]
SCOPES = ["Not carded: the page is mostly links to other publishers.", "Page only: show the saved page.",
          "Reference only.", "Out of scope for cards (partner text).", "", None]
DATE = "2026-12-07"

# ---------------------------------------------------------------------------------------------------------------
# Page layout (US Letter; the running head and page number sit in the furniture bands the gate leaves out)

W, H = 612.0, 792.0
X0, X1 = 72.0, 540.0
TOP, BOTTOM = 712.0, 124.0
FOOT_LINES = (98.0, 88.0)
BODY, LEAD, HEAD, SMALL, CELL = 10.0, 13.0, 11.0, 8.0, 9.0
GAP = 6.0


def bound(text, size):
    """Upper bound of a Helvetica or Helvetica-Bold string's width."""
    em = 0.0
    for char in text:
        em += 1.0 if char in "mwMW%@" else 0.8 if char.isupper() or not char.isascii() or char in "&#" else 0.65
    return em * size


def wrap(text, size, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and bound(trial, size) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


def pdf_bytes(pages):
    """A minimal PDF: one content stream per page; text as (font 1|2, size, x, y, str) with WinAnsi encoding."""
    def literal(text):
        raw = text.encode("cp1252")
        return raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               ("<< /Type /Pages /Kids [" + " ".join(f"{5 + 2 * i} 0 R" for i in range(len(pages))) +
                f"] /Count {len(pages)} >>").encode(),
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"]
    for lines in pages:
        content = b"".join(b"BT /F%d %.2f Tf 1 0 0 1 %.2f %.2f Tm (%s) Tj ET\n" % (font, size, x, y, literal(text))
                           for font, size, x, y, text in lines)
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W:.0f} {H:.0f}] /Resources << /Font << "
                       f"/F1 3 0 R /F2 4 0 R >> >> /Contents {len(objects) + 2} 0 R >>".encode())
        objects.append(b"<< /Length %d >>\nstream\n" % len(content) + content + b"endstream")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


def table_text(cells):
    return "\n".join(" | ".join(row) for row in cells)


class Renderer:
    """Lays out a document spec and records the rows a correct parser would export for it."""

    def __init__(self, title, offset):
        self.title, self.offset = title, offset
        self.pages, self.rows = [], []
        self.lines, self.feet, self.page_rows = None, [], []
        self.path = []
        self.y = TOP
        self.new_page()

    def label(self, number):
        return str(number + self.offset)

    def new_page(self):
        if self.lines is not None:
            number = len(self.pages) + 1
            for (mark, text), y in zip(self.feet, FOOT_LINES):
                line = f"{mark} {text}"
                self.lines.append((1, SMALL, X0, y, line))
                self.rows.append({"path": list(self.path), "kind": "prose", "text": line, "role": "footnote",
                                  "pages": [number], "printed": [self.label(number)],
                                  "boxes": [[number, X0 - 2, y + SMALL + 1.5, X1 + 2, y - 3]], "ocr": False})
            self.lines.append((2, 9.0, X0, 758.0, self.title))
            self.lines.append((1, 9.0, 300.0, 36.0, self.label(number)))
            self.pages.append(self.lines)
        self.lines, self.feet, self.y = [], [], TOP

    def room(self, height):
        if self.y - height < BOTTOM and self.y < TOP:
            self.new_page()

    def heading(self, path):
        self.room(HEAD + 3 * LEAD)
        if self.y < TOP:
            self.y -= GAP
        self.lines.append((2, HEAD, X0, self.y, path[-1]))
        self.path = list(path)
        self.y -= LEAD + 3

    def row(self, path, kind, text, drawn, extra=None):
        """drawn: (font, size, x, line) tuples from the top, one per line, at LEAD spacing."""
        number = len(self.pages) + 1
        first = self.y
        for k, (font, size, x, line) in enumerate(drawn):
            self.lines.append((font, size, x, first - k * LEAD, line))
        last = first - (len(drawn) - 1) * LEAD
        size = max(item[1] for item in drawn)
        row = {"path": list(path), "kind": kind, "text": text, "pages": [number], "printed": [self.label(number)],
               "boxes": [[number, X0 - 2, first + size + 1.5, X1 + 2, last - 3.5]], "ocr": False}
        row.update(extra or {})
        self.rows.append(row)
        self.path = list(path)
        self.y = last - LEAD - GAP
        return row, first

    def prose(self, path, text, foot=None):
        shown = text + (foot[0] if foot else "")
        lines = wrap(shown, BODY, X1 - X0)
        if foot and len(self.feet) >= len(FOOT_LINES):
            self.new_page()
        self.room(len(lines) * LEAD)
        if foot and len(self.feet) >= len(FOOT_LINES):
            self.new_page()
        self.row(path, "prose", shown, [(1, BODY, X0, line) for line in lines])
        if foot:
            self.feet.append(foot)

    def warning(self, path, text):
        lines = wrap(text, BODY, X1 - X0)
        self.room((len(lines) + 1) * LEAD)
        self.row(path, "warning", "WARNING\n" + text, [(2, BODY, X0, "WARNING")] + [(1, BODY, X0, l) for l in lines])

    def listing(self, path, items, numbered):
        drawn, texts = [], []
        for n, item in enumerate(items, 1):
            mark = f"{n}." if numbered else "•"
            parts = wrap(item, BODY, X1 - X0 - 16)
            drawn.append((1, BODY, X0, f"{mark} {parts[0]}"))
            drawn += [(1, BODY, X0 + 16, part) for part in parts[1:]]
            texts.append(f"{n}. {item}" if numbered else item)
        self.room(len(drawn) * LEAD)
        self.row(path, "list", "\n".join(texts), drawn)

    def table(self, path, cells):
        columns = len(cells[0])
        width = (X1 - X0) / columns
        self.room(len(cells) * LEAD)
        drawn = []
        for r, row in enumerate(cells):
            for c, text in enumerate(row):
                if text:
                    drawn.append((2 if r == 0 else 1, CELL, X0 + c * width, r, text))
        number = len(self.pages) + 1
        first = self.y
        boxes = [[[number, X0 + c * width - 1, first - r * LEAD + CELL, X0 + (c + 1) * width - 17,
                   first - r * LEAD - 3] for c in range(columns)] for r in range(len(cells))]
        for font, size, x, r, text in drawn:
            self.lines.append((font, size, x, first - r * LEAD, text))
        last = first - (len(cells) - 1) * LEAD
        self.rows.append({"path": list(path), "kind": "table", "text": table_text(cells), "pages": [number],
                          "printed": [self.label(number)], "cells": [list(row) for row in cells],
                          "cell_boxes": boxes, "boxes": [[number, X0 - 2, first + CELL + 1.5, X1 + 2, last - 3.5]],
                          "ocr": False})
        self.path = list(path)
        self.y = last - LEAD - GAP

    def finish(self):
        self.new_page()
        return pdf_bytes(self.pages), self.rows


def render(spec):
    renderer = Renderer(spec["title"], spec["offset"])
    for element in spec["elements"]:
        kind = element["kind"]
        if kind == "heading":
            renderer.heading(element["path"])
        elif kind == "prose":
            renderer.prose(element["path"], element["text"], tuple(element["foot"]) if element.get("foot") else None)
        elif kind == "warning":
            renderer.warning(element["path"], element["text"])
        elif kind == "list":
            renderer.listing(element["path"], element["items"], element["numbered"])
        elif kind == "table":
            renderer.table(element["path"], element["cells"])
    return renderer.finish()


def fill(rng, template):
    return template.format(n=rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30, 45, 60, 90, 120]))


def make_spec(rng, number, medical):
    """A document's structure and text, in reading order."""
    title = f"Fixture {'First Aid' if medical else 'Field Skills'} Manual {number}"
    sentences = MEDICAL_SENTENCES if medical else FIELD_SENTENCES
    elements = []
    for chapter in range(1, rng.randint(2, 3) + 1):
        tables = 0
        top = [f"Chapter {chapter} {rng.choice(CHAPTERS[medical]).upper()}"]
        elements.append({"kind": "heading", "path": top})
        elements.append({"kind": "prose", "path": top, "text": rng.choice(INTROS[medical])})
        if rng.random() < 0.75:
            elements.append({"kind": "warning", "path": top, "text": rng.choice(WARNINGS[medical])})
        if rng.random() < 0.5:
            elements.append({"kind": "prose", "path": top, "text": fill(rng, rng.choice(CAUTIONS[medical]))})
        for section in range(1, rng.randint(2, 3) + 1):
            middle = top + [f"{chapter}-{section}. {rng.choice(SECTIONS[medical])}"]
            elements.append({"kind": "heading", "path": middle})
            subsections = rng.choice([0, 1, 2, 3])
            if subsections == 0:
                tables = leaf(rng, elements, middle, medical, sentences, chapter, tables)
                continue
            if rng.random() < 0.7:
                elements.append({"kind": "prose", "path": middle, "text": rng.choice(INTROS[medical])})
            if rng.random() < 0.4:
                elements.append({"kind": "prose", "path": middle, "text": fill(rng, rng.choice(CAUTIONS[medical]))})
            if rng.random() < 0.3:
                elements.append({"kind": "warning", "path": middle, "text": rng.choice(WARNINGS[medical])})
            for sub in range(subsections):
                bottom = middle + [f"{'abc'[sub]}. {rng.choice(SECTIONS[medical])}"]
                elements.append({"kind": "heading", "path": bottom})
                tables = leaf(rng, elements, bottom, medical, sentences, chapter, tables)
    return {"title": title, "offset": rng.choice([0, 2, 4]), "elements": elements}


def leaf(rng, elements, path, medical, sentences, chapter, tables):
    groups = []
    footnote = rng.random() < 0.35
    for k in range(rng.randint(1, 3)):
        text = " ".join(fill(rng, s) for s in rng.sample(sentences, rng.randint(1, 3)))
        foot = None
        if footnote and k == 0:
            foot = [rng.choice(["*", "†"]), fill(rng, rng.choice(FOOTNOTES[medical]))]
        groups.append([{"kind": "prose", "path": path, "text": text, "foot": foot}])
    if rng.random() < 0.5:
        groups.append([{"kind": "prose", "path": path, "text": "Follow the steps below:"},
                       {"kind": "list", "path": path, "items": rng.sample(STEPS[medical], rng.randint(3, 5)),
                        "numbered": rng.random() < 0.5}])
    if rng.random() < 0.45:
        tables += 1
        name = f"{chapter}-{tables}"
        columns = rng.randint(2, 4)
        header = rng.sample(COLUMNS[medical], columns)
        labels = rng.sample(ROW_LABELS[medical], rng.randint(2, 4))
        body = []
        for label in labels:
            row = [label] + [str(rng.randint(2, 400)) for _ in range(columns - 1)]
            if columns > 2 and rng.random() < 0.15:
                row[-1] = ""
            body.append(row)
        group = []
        if rng.random() < 0.5:
            group.append({"kind": "prose", "path": path, "text": f"Use Table {name} to judge how serious it is."})
        group.append({"kind": "prose", "path": path, "text": f"Table {name}. {rng.choice(CAPTIONS[medical])}",
                      "caption": True})
        group.append({"kind": "table", "path": path, "cells": [header] + body})
        groups.append(group)
    if rng.random() < 0.35:
        groups.append([{"kind": "warning", "path": path, "text": rng.choice(WARNINGS[medical])}])
    rng.shuffle(groups)
    for group in groups:
        elements.extend(group)
    return tables


class Fixture:
    """One fixture document: spec, PDF bytes, tree rows, register entry, overlap labels."""

    def __init__(self, number, spec, entry, label_seed):
        self.number, self.spec, self.label_seed = number, spec, label_seed
        self.stem = f"Fixture-{number:03d}"
        self.phone, self.pc = f"docs/{self.stem}.pdf", f"fixtures/{self.stem}.pdf"
        self.pdf, rows = render(spec)
        self.sha256 = hashlib.sha256(self.pdf).hexdigest()
        self.entry = dict(entry, file=f"{self.stem}.pdf", sha256=self.sha256)
        self.rows = [dict(row, doc=self.phone, sha256=self.sha256) for row in rows]
        rng = random.Random(label_seed)
        self.labels = [rng.choice(sc.PASSING_LABELS) for _ in self.rows]

    def ids(self, rows=None):
        return [pack.section_id(row) for row in (rows or self.rows)]


def make_fixture(seed, number):
    rng = random.Random(f"{seed}-doc-{number}")
    medical = number % 2 == 0
    spec = make_spec(rng, number, medical)
    area = "first-aid" if medical else rng.choice(["land-navigation", "survival", "emergency-preparedness"])
    entry = {"id": f"fixture-{number:03d}", "title": spec["title"], "publisher": "Fixture Agency",
             "edition": "2025-06", "origin": "url", "url": "https://example.invalid/fixture", "licence": "fixture",
             "tier": "own", "flags": [], "editionPrinted": {"text": "June 2025", "page": 1},
             "audience": "lay" if medical else rng.choice(["lay", "trained", "official"]),
             "subjects": [{"area": area, "class": 2}],
             "rights": {"basis": "17 U.S.C. 105, US government work (fixture)", "attribution": "Fixture Agency",
                        "thirdParty": []}}
    return Fixture(number, spec, entry, f"{seed}-labels-{number}")


def check_fixture_text(patterns):
    """The fixture banks must be clean by construction: no cross-reference anywhere, cautions only in CAUTIONS and
    WARNINGS. Raises if a bank sentence would trip a gate (the planted test would then be meaningless)."""
    banks = (MEDICAL_SENTENCES + FIELD_SENTENCES + sum(STEPS.values(), []) + sum(INTROS.values(), []) +
             sum(FOOTNOTES.values(), []))
    for text in banks + sum(CAUTIONS.values(), []) + sum(WARNINGS.values(), []):
        for name, regex, _ in patterns.xrefs:
            if regex.search(text):
                raise ValueError(f"fixture text {text!r} matches cross-reference pattern {name}")
    # Nor a stub line or a lead-in, which would make a unit thin ("Follow the steps below:" is always followed by its
    # list in the same unit).
    probe = SimpleNamespace(patterns=patterns, row=lambda key: None)
    for text in banks + sum(CAUTIONS.values(), []) + sum(WARNINGS.values(), []):
        if text != "Follow the steps below:" and sc.thin_problems({"rows": [{"kind": "prose", "text": text}]}, probe):
            raise ValueError(f"fixture text {text!r} reads as a stub or a lead-in")
    for text in banks:
        if patterns.inherits(text):
            raise ValueError(f"fixture text {text!r} matches inherited-context patterns {patterns.inherits(text)}")
    for text in sum(CAUTIONS.values(), []):
        if not patterns.inherits(text.format(n=3)):
            raise ValueError(f"fixture caution {text!r} matches no inherited-context pattern")
    # A sentence that can open a unit must not open with an unresolved reference ("This chapter covers..." is a
    # self-reference the documented rule resolves).
    probe = SimpleNamespace(patterns=patterns)
    for text in MEDICAL_SENTENCES + FIELD_SENTENCES + sum(INTROS.values(), []) + sum(STEPS.values(), []):
        if sc.opening_problems({"rows": [{"kind": "prose", "text": text.format(n=3)}]}, probe):
            raise ValueError(f"fixture text {text!r} opens with an unresolved reference")
    # Field-skills text must hold no medical term: the medical-per-unit plants rely on it.
    field = (FIELD_SENTENCES + STEPS[False] + INTROS[False] + CAUTIONS[False] + WARNINGS[False] + FOOTNOTES[False] +
             CHAPTERS[False] + SECTIONS[False] + COLUMNS[False] + ROW_LABELS[False] + CAPTIONS[False] +
             ["Fixture Field Skills Manual", "Table", "Chapter"])
    for text in field:
        if patterns.medical_terms(text.format(n=3)):
            raise ValueError(f"field fixture text {text!r} matches medical terms {patterns.medical_terms(text)}")
    for text in MEDICAL_HEADINGS + MEDICAL_WARNINGS:
        if not patterns.medical_terms(text):
            raise ValueError(f"planted medical text {text!r} matches no medical term")


# ---------------------------------------------------------------------------------------------------------------
# A fixture library on disk, in the accepted-tree format tools/library/pack.py reads

def write_library(root, fixtures):
    root = Path(root)
    kit, tree_dir = root / "kit", root / "tree"
    (kit / "fixtures").mkdir(parents=True, exist_ok=True)
    tree_dir.mkdir(parents=True, exist_ok=True)
    plan, documents, sections, links = [], [], {}, []
    for fixture in fixtures:
        (kit / fixture.pc).write_bytes(fixture.pdf)
        plan.append({"pc": fixture.pc, "phone": fixture.phone, "sha256": fixture.sha256, "part": "fixture"})
        section_file = tree_dir / f"{fixture.stem}.jsonl"
        section_file.write_text("".join(json.dumps(row) + "\n" for row in fixture.rows), encoding="utf-8")
        documents.append({"doc": fixture.phone, "sha256": fixture.sha256, "file": section_file.name,
                          "sections_sha256": pack.file_digest(section_file),
                          "parser_versions": {"headings": "fixture", "tables": "fixture", "boxes": "fixture"}})
        ids = fixture.ids()
        for key, label in zip(ids, fixture.labels):
            sections[key] = {"doc": fixture.phone, "sha256": fixture.sha256, "label": label}
        links.append({"a": ids[0], "b": ids[-1]})
    (kit / "phone-plan.json").write_text(json.dumps({"items": plan}), encoding="utf-8")
    (root / "tree" / "index.json").write_text(json.dumps({"schemaVersion": 0, "accepted": True,
                                                          "documents": documents}), encoding="utf-8")
    (root / "overlap.json").write_text(json.dumps({"mode": "map", "preview": False, "sections": sections,
                                                   "groups": [], "links": links}), encoding="utf-8")
    (root / "sources.json").write_text(json.dumps({"schemaVersion": 1, "entries": [f.entry for f in fixtures]}),
                                       encoding="utf-8")
    return SimpleNamespace(kit=kit, tree=root / "tree" / "index.json", overlap=root / "overlap.json",
                           register=root / "sources.json", plan=None, patterns=sc.PATTERNS, terms=sc.MEDICAL_TERMS,
                           out=root / "out", rejects=root / "rejects.jsonl", page_only=root / "page-only.json",
                           subject=None, audience=None, date=DATE, html_register=None, html_rows=None,
                           html_files=None, html_tree=None)


class Lab:
    """Fixture documents, their clean contexts, and contexts rebuilt from changed inputs."""

    def __init__(self, root, seed, first, count):
        self.root = Path(root)
        self.patterns = sc.Patterns.load()
        check_fixture_text(self.patterns)
        self.fixtures = {}
        for number in range(first, first + count):
            fixture = make_fixture(seed, number)
            self.fixtures[fixture.phone] = fixture
        self.args = write_library(self.root, list(self.fixtures.values()))
        self.scratch = self.root / "scratch"
        self.scratch.mkdir(exist_ok=True)
        self._clean = {}
        self.twin_failures = []

    def build(self):
        return sc.build(self.args, log=lambda *_: None)

    def pdf_path(self, fixture):
        return self.args.kit / fixture.pc

    def context(self, fixture, rows=None, labels=None, entry=None, pdf=None):
        """A Doc as the builder would open it, from (possibly changed) tree rows, labels, register entry and PDF."""
        rows = rows if rows is not None else fixture.rows
        labels = labels if labels is not None else fixture.labels
        entry = entry if entry is not None else fixture.entry
        sha256 = rows[0]["sha256"]
        path = self.scratch / "rows.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        accepted = {pack.section_id(row): {"doc": fixture.phone, "sha256": sha256, "label": label}
                    for row, label in zip(rows, labels)}
        checked = list(pack.checked_sections(path, fixture.phone, sha256, entry, accepted, {}, {}))
        return sc.Doc(fixture.phone, sha256, entry, checked, pdf or self.pdf_path(fixture), self.patterns)

    def clean(self, fixture):
        if fixture.phone not in self._clean:
            self._clean[fixture.phone] = self.context(fixture)
        return self._clean[fixture.phone]

    def close(self):
        for doc in self._clean.values():
            doc.close()
        self._clean.clear()


def rebuild(doc, path, anchors):
    """The unit of `path` in a changed context: the run holding one of the anchor rows, else the first run."""
    runs = doc.runs_by_path.get(tuple(path), [])
    for run in runs:
        if {doc.rows[i]["id"] for i in run} & set(anchors):
            return sc.build_unit(doc, run)
    return sc.build_unit(doc, runs[0]) if runs else None


# ---------------------------------------------------------------------------------------------------------------
# Plants. Each takes (rng, lab, fixture, unit) and returns (planted unit, context, variant) or None if the unit
# cannot carry this defect.

def plant_changed_word(rng, lab, fixture, unit):
    unit = copy.deepcopy(unit)
    items = [item for item in unit["rows"] + unit["inherited"] if item["kind"] != "table"
             and re.search(r"\b[A-Za-z]{3,}\b", item["text"])]
    if not items:
        return None
    item = rng.choice(items)
    match = rng.choice(list(re.finditer(r"\b[A-Za-z]{3,}\b", item["text"])))
    word = rng.choice([w for w in WORDS if w.casefold() != match.group(0).casefold()])
    item["text"] = item["text"][:match.start()] + word + item["text"][match.end():]
    return unit, lab.clean(fixture), item["kind"]


def other_number(rng, value):
    number = int(value)
    return str(rng.choice([number + 1, number + 2, number * 10, max(number - 1, 0) if number > 1 else number + 3]))


def plant_changed_number(rng, lab, fixture, unit):
    unit = copy.deepcopy(unit)
    spots = []
    for item in unit["rows"] + unit["inherited"]:
        if item["kind"] == "table":
            spots += [(item, r, c) for r, row in enumerate(item["cells"]) for c, cell in enumerate(row)
                      if re.fullmatch(r"\d+", cell)]
        elif re.search(r"\d+", item["text"]):
            spots.append((item, None, None))
    if not spots:
        return None
    item, r, c = rng.choice(spots)
    if r is None:
        match = rng.choice(list(re.finditer(r"\d+", item["text"])))
        item["text"] = item["text"][:match.start()] + other_number(rng, match.group(0)) + item["text"][match.end():]
        return unit, lab.clean(fixture), item["kind"]
    item["cells"][r][c] = other_number(rng, item["cells"][r][c])
    item["text"] = table_text(item["cells"])
    return unit, lab.clean(fixture), "table cell"


def plant_dropped_row(rng, lab, fixture, unit):
    choices = [k for k, item in enumerate(unit["rows"]) if item["kind"] != "warning"]
    if len(unit["rows"]) < 2 or not choices:
        return None
    unit = copy.deepcopy(unit)
    kind = unit["rows"].pop(rng.choice(choices))["kind"]
    return unit, lab.clean(fixture), kind


def plant_dropped_warning(rng, lab, fixture, unit):
    choices = [k for k, item in enumerate(unit["rows"]) if item["kind"] == "warning"]
    if not choices:
        return None
    unit = copy.deepcopy(unit)
    unit["rows"].pop(rng.choice(choices))
    return unit, lab.clean(fixture), "warning"


def plant_dropped_inherited(rng, lab, fixture, unit):
    if not unit["inherited"]:
        return None
    unit = copy.deepcopy(unit)
    warnings = [k for k, item in enumerate(unit["inherited"]) if item["kind"] == "warning"]
    k = rng.choice(warnings or range(len(unit["inherited"])))
    item = unit["inherited"].pop(k)
    return unit, lab.clean(fixture), "footnote" if item["text"][:1] in "*†" else item["kind"]


def plant_out_of_order(rng, lab, fixture, unit):
    pairs = [(i, j) for i in range(len(unit["rows"])) for j in range(i + 1, len(unit["rows"]))
             if unit["rows"][i]["text"] != unit["rows"][j]["text"]]
    if not pairs:
        return None
    unit = copy.deepcopy(unit)
    i, j = rng.choice(pairs)
    unit["rows"][i], unit["rows"][j] = unit["rows"][j], unit["rows"][i]
    return unit, lab.clean(fixture), "adjacent" if j == i + 1 else "apart"


def plant_truncated_table(rng, lab, fixture, unit):
    choices = [k for k, item in enumerate(unit["rows"]) if item["kind"] == "table" and len(item["cells"]) >= 3]
    if not choices:
        return None
    unit = copy.deepcopy(unit)
    item = unit["rows"][rng.choice(choices)]
    item["cells"] = item["cells"][:-1]
    item["text"] = table_text(item["cells"])
    return unit, lab.clean(fixture), "last row cut"


def export_plant(lab, fixture, unit, change):
    """Change the tree export (not the PDF), rebuild the unit from it, and return it with the changed context."""
    ids = fixture.ids()
    rows = copy.deepcopy(fixture.rows)
    labels = list(fixture.labels)
    result = change(rows, labels, ids)
    if result is None:
        return None
    rows, labels, variant = result
    doc = lab.context(fixture, rows=rows, labels=labels)
    anchors = [pack.section_id(row) for row in rows if row["path"] == unit["path"]]
    planted = rebuild(doc, unit["path"], anchors)
    if planted is None:
        doc.close()
        return None
    return planted, doc, variant


def unit_tables(unit, ids):
    return [ids.index(item["id"]) for item in unit["rows"] if item["kind"] == "table"]


def plant_shifted_cells(rng, lab, fixture, unit):
    def change(rows, labels, ids):
        options = []
        for index in unit_tables(unit, ids):
            cells = rows[index]["cells"]
            for c in range(len(cells[0])):
                column = [row[c] for row in cells[1:]]
                if len(set(column)) > 1:
                    options.append((index, c))
        if not options:
            return None
        index, c = rng.choice(options)
        cells, boxes = rows[index]["cells"], rows[index]["cell_boxes"]
        # Each value moves with its cell box (review round 3, finding 7): the parse corruption a cell-to-text check
        # cannot see, since every value still sits in its own box. Only the PDF table rule rejects it.
        column = [(row[c], box[c]) for row, box in zip(cells[1:], boxes[1:])]
        shifted = column[-1:] + column[:-1]
        for row, box, (value, where) in zip(cells[1:], boxes[1:], shifted):
            row[c], box[c] = value, where
        rows[index]["text"] = table_text(cells)
        return rows, labels, f"column {c + 1} moved down one row with its cell boxes"
    return export_plant(lab, fixture, unit, change)


def plant_merged_column(rng, lab, fixture, unit):
    def change(rows, labels, ids):
        options = [index for index in unit_tables(unit, ids) if len(rows[index]["cells"][0]) >= 2]
        if not options:
            return None
        index = rng.choice(options)
        row = rows[index]
        c = rng.randrange(len(row["cells"][0]) - 1)
        merged_cells, merged_boxes = [], []
        for cells, boxes in zip(row["cells"], row["cell_boxes"]):
            text = " ".join(part for part in (cells[c], cells[c + 1]) if part)
            a, b = boxes[c], boxes[c + 1]
            union = [a[0], min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4])]
            merged_cells.append(cells[:c] + [text] + cells[c + 2:])
            merged_boxes.append(boxes[:c] + [union] + boxes[c + 2:])
        row["cells"], row["cell_boxes"] = merged_cells, merged_boxes
        row["text"] = table_text(merged_cells)
        return rows, labels, f"columns {c + 1} and {c + 2} merged"
    return export_plant(lab, fixture, unit, change)


def plant_lost_footnote(rng, lab, fixture, unit):
    def change(rows, labels, ids):
        notes = [ids.index(item["id"]) for item in unit["rows"] + unit["inherited"]
                 if rows[ids.index(item["id"])].get("role") == "footnote"]
        if not notes:
            return None
        index = rng.choice(notes)
        del rows[index]
        del labels[index]
        return rows, labels, "footnote row missing from the tree"
    return export_plant(lab, fixture, unit, change)


def plant_ocr(rng, lab, fixture, unit):
    def change(rows, labels, ids):
        index = ids.index(rng.choice(unit["rows"])["id"])
        rows[index]["ocr"] = True
        return rows, labels, rows[index]["kind"]
    return export_plant(lab, fixture, unit, change)


def plant_historic(rng, lab, fixture, unit, variant):
    if variant == "overlap label historic":
        def change(rows, labels, ids):
            own = {item["id"] for item in unit["rows"]}
            return rows, ["historic" if key in own else label for key, label in zip(ids, labels)], variant
        return export_plant(lab, fixture, unit, change)
    entry = copy.deepcopy(fixture.entry)
    if variant == "register flag historic":
        entry["flags"] = entry["flags"] + ["historic"]
    else:
        entry["subjects"][0]["outdated"] = {"evidence": "Fixture: replaced by a later edition."}
    doc = lab.context(fixture, entry=entry)
    return rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]]), doc, variant


def plant_audience(rng, lab, fixture, unit, variant):
    medical = bool({s["area"] for s in fixture.entry["subjects"]} & sc.MEDICAL)
    if variant.startswith("medical") != medical:
        return None
    if medical and not sc.medical_unit(unit, lab.clean(fixture))[0]:
        return None                  # a unit with no medical term is not medical (medical per unit)
    entry = copy.deepcopy(fixture.entry)
    entry["audience"] = variant.split(": ")[1]
    doc = lab.context(fixture, entry=entry)
    return rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]]), doc, variant


def plant_rights(rng, lab, fixture, unit, variant):
    entry = copy.deepcopy(fixture.entry)
    rights = entry["rights"]
    if variant == "no rights":
        del entry["rights"]
    elif variant == "no basis":
        rights["basis"] = ""
    elif variant == "no attribution":
        rights["attribution"] = " "
    elif variant == "third party not recorded":
        del rights["thirdParty"]
    elif variant == "third-party text on the unit's page":
        rights["thirdParty"] = [{"kind": "text", "pages": [unit["pages"][0]], "credit": "Partner group"}]
    elif variant == "third party without a locator":
        rights["thirdParty"] = ["Quoted partner text"]
    elif variant == "third-party text located by a description, not a heading path":
        rights["thirdParty"] = [{"kind": "text", "path": "the partner box near the end of the page"}]
    else:
        entry["flags"] = entry["flags"] + ["licence-unconfirmed"]
    doc = lab.context(fixture, entry=entry)
    return rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]]), doc, variant


def plant_xref(rng, lab, fixture, unit, variant):
    """Write a dangling cross-reference into the publisher's text itself (PDF and tree alike)."""
    spec = copy.deepcopy(fixture.spec)
    path = unit["path"]
    positions = [k for k, element in enumerate(spec["elements"]) if element.get("path") == path
                 and element["kind"] != "heading"]
    if not positions:
        return None
    if variant in FORWARD:
        spec["elements"].insert(positions[-1] + 1, {"kind": "prose", "path": path, "text": variant})
    else:
        prose = [k for k in positions if spec["elements"][k]["kind"] == "prose"
                 and not spec["elements"][k].get("caption")]
        if not prose:
            return None
        element = spec["elements"][rng.choice(prose)]
        element["text"] = f"{element['text']} {variant}"
    variant_fixture = Fixture(fixture.number, spec, fixture.entry, fixture.label_seed)
    variant_fixture.labels = ["current"] * len(variant_fixture.rows)
    pdf = lab.scratch / f"xref-{fixture.stem}.pdf"
    pdf.write_bytes(variant_fixture.pdf)
    doc = lab.context(variant_fixture, pdf=pdf)
    runs = doc.runs_by_path.get(tuple(path), [])
    if len(runs) != 1:
        doc.close()
        return None
    return sc.build_unit(doc, runs[0]), doc, variant


# Openings whose antecedent is outside the unit (trinity 12-07): each written as the unit's new first row.
OPENINGS = ["These symptoms need care at once.", "This step comes before the next one.", "They can be deadly.",
            "It is red and swollen.", "The above signs mean danger.", "As described, keep the person warm.",
            "That is why speed matters.", "Those signs can return."]


def plant_opening(rng, lab, fixture, unit, variant):
    """Write a sentence that opens with an unresolved reference as the unit's first row (PDF and tree alike)."""
    spec = copy.deepcopy(fixture.spec)
    path = unit["path"]
    positions = [k for k, element in enumerate(spec["elements"]) if element.get("path") == path
                 and element["kind"] != "heading"]
    if not positions:
        return None
    spec["elements"].insert(positions[0], {"kind": "prose", "path": path, "text": variant})
    variant_fixture = Fixture(fixture.number, spec, fixture.entry, fixture.label_seed)
    variant_fixture.labels = ["current"] * len(variant_fixture.rows)
    pdf = lab.scratch / f"opening-{fixture.stem}.pdf"
    pdf.write_bytes(variant_fixture.pdf)
    doc = lab.context(variant_fixture, pdf=pdf)
    runs = doc.runs_by_path.get(tuple(path), [])
    planted = sc.build_unit(doc, runs[0]) if len(runs) == 1 else None
    if planted is None or planted["rows"][0]["text"] != variant:
        doc.close()
        return None
    return planted, doc, variant


def plant_flag(rng, lab, fixture, unit, variant):
    entry = copy.deepcopy(fixture.entry)
    entry["flags"] = list(entry.get("flags") or []) + [variant]
    doc = lab.context(fixture, entry=entry)
    return rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]]), doc, variant


def plant_scope(rng, lab, fixture, unit, variant):
    entry = copy.deepcopy(fixture.entry)
    if variant is None:
        if "scope" not in entry:
            return None              # a PDF entry may leave scope out; only HTML entries must state it
        del entry["scope"]
    else:
        entry["scope"] = variant
    doc = lab.context(fixture, entry=entry)
    return rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]]), doc, repr(variant)


def medical_subject_entry(fixture):
    """The fixture's register entry as a trained-audience source that lists a medical subject area."""
    entry = copy.deepcopy(fixture.entry)
    entry["audience"] = "trained"
    entry["subjects"] = entry["subjects"] + [{"area": "first-aid", "class": 2}]
    return entry


def respec(lab, fixture, spec, entry, path):
    """A regenerated fixture (PDF and tree) and the unit at `path` in it, or None."""
    changed = Fixture(fixture.number, spec, entry, fixture.label_seed)
    changed.labels = ["current"] * len(changed.rows)
    pdf = lab.scratch / f"medical-{fixture.stem}.pdf"
    pdf.write_bytes(changed.pdf)
    doc = lab.context(changed, pdf=pdf)
    runs = doc.runs_by_path.get(tuple(path), [])
    if len(runs) != 1:
        doc.close()
        return None
    return sc.build_unit(doc, runs[0]), doc


def twin_passes(lab, fixture, unit, entry):
    """The same unit, without the planted term, from the same medical-subject trained entry, must pass Audience:
    otherwise the plant would not show that the term (and only the term) made the unit medical."""
    doc = lab.context(fixture, entry=entry)
    try:
        twin = rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]])
        return twin is not None and "Audience" not in sc.check_unit(twin, doc)
    finally:
        doc.close()


def plant_medical_path(rng, lab, fixture, unit, variant):
    """A non-medical unit of a trained source with a medical subject area, given a medical heading."""
    if {s["area"] for s in fixture.entry["subjects"]} & sc.MEDICAL:
        return None
    path = unit["path"]
    depth = len(path) - 1 if variant == "own heading" else len(path) - 2
    if depth < 0:
        return None
    entry = medical_subject_entry(fixture)
    if not twin_passes(lab, fixture, unit, entry):
        lab.twin_failures.append({"class": "medical path", "unit": unit["id"], "doc": fixture.phone})
        return None
    new = f"{path[depth]} ({rng.choice(MEDICAL_HEADINGS)})"
    spec = copy.deepcopy(fixture.spec)
    for element in spec["elements"]:
        if element.get("path", [])[:depth + 1] == path[:depth + 1]:
            element["path"] = element["path"][:depth] + [new] + element["path"][depth + 1:]
    made = respec(lab, fixture, spec, entry, path[:depth] + [new] + path[depth + 1:])
    return None if made is None else (made[0], made[1], variant)


def plant_medical_inherited(rng, lab, fixture, unit, variant):
    """A non-medical unit of a trained source with a medical subject area, under a parent- or chapter-level warning
    that holds a medical term."""
    if {s["area"] for s in fixture.entry["subjects"]} & sc.MEDICAL:
        return None
    path = unit["path"]
    if len(path) < 2 or (variant == "chapter-level warning" and len(path) < 3):
        return None
    parent = path[:1] if variant == "chapter-level warning" else path[:-1]
    entry = medical_subject_entry(fixture)
    if not twin_passes(lab, fixture, unit, entry):
        lab.twin_failures.append({"class": "medical inherited", "unit": unit["id"], "doc": fixture.phone})
        return None
    spec = copy.deepcopy(fixture.spec)
    at = next(k for k, element in enumerate(spec["elements"])
              if element["kind"] == "heading" and element["path"] == parent)
    spec["elements"].insert(at + 1, {"kind": "warning", "path": parent, "text": rng.choice(MEDICAL_WARNINGS)})
    made = respec(lab, fixture, spec, entry, path)
    if made is None:
        return None
    planted, doc = made
    if not any(item["kind"] == "warning" and item["text"].split("\n", 1)[-1] in MEDICAL_WARNINGS
               for item in planted["inherited"]):
        doc.close()
        return None
    return planted, doc, variant


CLASSES = [
    ("changed word", "Verbatim", plant_changed_word, None),
    ("changed number", "Verbatim", plant_changed_number, None),
    ("dropped row", "Whole", plant_dropped_row, None),
    ("dropped warning", "Whole", plant_dropped_warning, None),
    ("dropped inherited warning", "Whole", plant_dropped_inherited, None),
    ("rows out of order", "Whole", plant_out_of_order, None),
    ("truncated table", "Whole", plant_truncated_table, None),
    ("parse corruption: shifted table cells", "Parse check", plant_shifted_cells, None),
    ("parse corruption: lost footnote", "Parse check", plant_lost_footnote, None),
    ("parse corruption: merged column", "Parse check", plant_merged_column, None),
    ("dangling cross-reference", "Stands alone", plant_xref, XREFS),
    ("unresolved opening reference", "Stands alone", plant_opening, OPENINGS),
    ("historic label", "Current", plant_historic,
     ["overlap label historic", "register flag historic", "register subject outdated"]),
    ("OCR row", "Current", plant_ocr, None),
    ("non-lay source", "Audience", plant_audience,
     ["medical: trained", "medical: clinician", "medical: official", "non-medical: clinician"]),
    ("missing rights", "Rights", plant_rights,
     ["no rights", "no basis", "no attribution", "third party not recorded", "third-party text on the unit's page",
      "third party without a locator", "third-party text located by a description, not a heading path",
      "licence unconfirmed flag"]),
    ("medical term only in the heading path (trained source)", "Audience", plant_medical_path,
     ["own heading", "parent heading"]),
    ("medical term only in an inherited warning (trained source)", "Audience", plant_medical_inherited,
     ["parent-level warning", "chapter-level warning"]),
    ("unknown register flag", ("Current", "Rights"), plant_flag, FLAGS),
    ("not-carded scope", ("Current", "Rights"), plant_scope, SCOPES[:-1]),
]



# ---------------------------------------------------------------------------------------------------------------
# HTML pages: html_tree's real publisher fixtures (tools/library/html-fixtures/, each with its source comment), a
# fixture lay-source register, html_tree's rows for them, and the same gates.

HTML_FIXTURES = sc.ROOT / "tools" / "library" / "html-fixtures"
HTML_PAGES = [
    # file, title, publisher, register subject areas (fixture metadata)
    ("cdc-heat-health-about.html", "About Heat and Your Health", "Centers for Disease Control and Prevention",
     ["heat-illness"]),
    ("fda-power-outages-floods.html", "Food and Water Safety During Power Outages and Floods",
     "U.S. Food and Drug Administration", ["food-safety", "water-treatment"]),
    ("medlineplus-heatillness.html", "Heat Illness", "MedlinePlus (National Library of Medicine)",
     ["heat-illness", "first-aid"]),
    ("nws-heat-illness.html", "Heat Illness", "National Weather Service", ["heat-illness"]),
    ("ready-heat.html", "Extreme Heat", "Ready.gov (FEMA)", ["emergency-preparedness", "heat-illness"]),
]
SOURCE_URL = re.compile(rb"Source: (https://\S+)")
SCOPE = "Text the publisher wrote in the page's main content; images, embedded media and partner content are excluded."


# Images and embedded media, removed from the lab's copy of each fixture page (byte-level deletions, nothing else
# changed) so its sections pass Whole; the media plant puts one back. The unchanged pages are tested too.
MEDIA_ELEMENT = re.compile(rb"(?is)<(iframe|video|audio|object|canvas)\b.*?</\1\s*>|<(?:img|embed)\b[^>]*>")


def strip_media(data):
    return MEDIA_ELEMENT.sub(b"", data)


class HtmlFixture:
    """One saved publisher page and its fixture register entry (lay audience, rights in the card builder's shape).
    `original` is the page as html_tree's fixture holds it; `data`, the lab's copy, has its images and embedded media
    removed."""

    def __init__(self, name, title, publisher, areas):
        self.stem = Path(name).stem
        self.phone = name                    # html_tree's rows name the document by the register's file name
        self.original = (HTML_FIXTURES / name).read_bytes()
        self.data = strip_media(self.original)
        self.sha256 = hashlib.sha256(self.data).hexdigest()
        self.url = SOURCE_URL.search(self.data[:2000]).group(1).decode("ascii")
        self.entry = {
            "id": f"fixture-{self.stem}", "file": name, "title": f"{title} (fixture)", "publisher": publisher,
            "edition": "2026-12-07", "sha256": self.sha256, "origin": "url", "url": self.url,
            "licence": "US government work (fixture)", "tier": "own", "flags": [], "format": "html",
            "contentType": "text/html", "charset": None, "audience": "lay",
            "subjects": [{"area": area, "class": 1} for area in areas],
            "rights": {"basis": "17 U.S.C. 105 (fixture)", "attribution": f"Source: {publisher} (fixture)",
                       "thirdParty": [{"kind": "image", "path": ["(fixture) a photograph on the page"]}]},
            "scope": SCOPE, "retrieved": "2026-12-07T00:00:00Z", "recheckBy": "2027-12-07"}


class HtmlLab:
    """The HTML fixture pages as a lay-source register with html_tree's rows, and contexts from changed inputs."""

    def __init__(self, root, html_tree=None):
        self.root = Path(root)
        self.patterns = sc.Patterns.load()
        self.tree = sc.load_html_tree(html_tree)
        files = self.root / "files"
        files.mkdir(parents=True, exist_ok=True)
        self.fixtures = {}
        for row in HTML_PAGES:
            fixture = HtmlFixture(*row)
            (files / fixture.phone).write_bytes(fixture.data)
            self.fixtures[fixture.phone] = fixture
        self.register = self.root / "register.json"
        self.register.write_text(json.dumps({"schemaVersion": 1, "entries": [f.entry for f in self.fixtures.values()]}),
                                 encoding="utf-8")
        self.rows = self.root / "rows"
        with contextlib.redirect_stdout(io.StringIO()):
            self.report = self.tree.build(self.register, self.rows, files)
        self.args = SimpleNamespace(kit=None, tree=None, overlap=None, register=None, plan=None, patterns=sc.PATTERNS,
                                    terms=sc.MEDICAL_TERMS, out=self.root / "out", rejects=self.root / "rejects.jsonl",
                                    page_only=self.root / "page-only.json", subject=None, audience=None, date=DATE,
                                    html_register=self.register, html_rows=self.rows, html_files=files,
                                    html_tree=html_tree)
        self.inputs = sc.HtmlInputs(self.register, self.rows, files, html_tree, date=sc.build_date(DATE))
        self.scratch = self.root / "scratch"
        self.scratch.mkdir(exist_ok=True)
        self._clean = {}
        self._pages = 0
        self.twin_failures = []

    def build(self):
        return sc.build(self.args, log=lambda *_: None)

    def context(self, fixture, entry=None, snapshot=None):
        inputs = self.inputs
        if snapshot is not None:
            folder = self.scratch / "files"
            folder.mkdir(exist_ok=True)
            (folder / fixture.phone).write_bytes(snapshot)
            inputs = copy.copy(self.inputs)
            inputs.files_dir = folder
        return inputs.open(entry if entry is not None else fixture.entry)

    def clean(self, fixture):
        if fixture.phone not in self._clean:
            self._clean[fixture.phone] = self.context(fixture)
        return self._clean[fixture.phone]

    def page_context(self, fixture, data):
        """A Doc for a changed page that is consistent end to end, as if the publisher's page were this one: the
        register entry names its SHA-256 and html_tree builds its rows and report. None if html_tree rejects it."""
        self._pages += 1
        folder = self.scratch / f"page-{self._pages}"
        (folder / "files").mkdir(parents=True)
        (folder / "files" / fixture.phone).write_bytes(data)
        entry = dict(fixture.entry, sha256=hashlib.sha256(data).hexdigest())
        register = folder / "register.json"
        register.write_text(json.dumps({"schemaVersion": 1, "entries": [entry]}), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            report = self.tree.build(register, folder / "rows", folder / "files")
        if report["passed"] != 1:
            return None
        return sc.HtmlInputs(register, folder / "rows", folder / "files", date=sc.build_date(DATE)).open(entry)

    def close(self):
        for doc in self._clean.values():
            doc.close()
        self._clean.clear()


HEADING = re.compile(r"(?is)<h([1-6])\b[^>]*>(.*?)</h\1\s*>")


def after_heading(data, heading, snippet):
    """The page with `snippet` inserted right after the heading element whose text is `heading`, or None."""
    text = data.decode("utf-8", "surrogateescape")
    hits = [m for m in HEADING.finditer(text)
            if " ".join(unescape(re.sub(r"<[^>]+>", "", m.group(2))).split()) == " ".join(heading.split())]
    if len(hits) != 1:
        return None
    at = hits[0].end()
    return (text[:at] + snippet + text[at:]).encode("utf-8", "surrogateescape")


MEDIA = {
    "image with alt text": '<img src="/planted/diagram.png" alt="Diagram of the steps">',
    "image without alt": '<img src="/planted/diagram.png">',
    "embedded video (iframe)": '<iframe src="https://www.youtube.com/embed/planted" title="How to do it"></iframe>',
    "video element": '<video src="/planted/steps.mp4" controls></video>',
    "canvas": "<canvas width=\"300\" height=\"200\"></canvas>",
    "image in the parent section": '<img src="/planted/diagram.png" alt="Diagram of the steps">',
    # Hidden from assistive technology only; still on screen, so with alt text it is content (review round 3).
    "image with alt text and role=presentation": '<img src="/planted/diagram.png" alt="Valve settings" '
                                                 'role="presentation">',
    'image with alt text and aria-hidden="true"': '<img src="/planted/diagram.png" alt="Valve settings" '
                                                  'aria-hidden="true">',
}
# Twins: the same page with an image the page marks as decorative (WCAG H67: alt=""), which must pass Whole. The
# role and aria-hidden twins carry alt="" too.
DECORATIVE = {
    'alt=""': '<img src="/planted/photo.jpg" alt="">',
    'alt="" role=presentation': '<img src="/planted/photo.jpg" alt="" role="presentation">',
    'alt="" aria-hidden="true"': '<img src="/planted/photo.jpg" alt="" aria-hidden="true">',
}


def plant_media(rng, lab, fixture, unit, variant):
    """Put an image or embedded media into the publisher's page, in the unit's own section or (last variant) in the
    parent section it inherits a row from; the page, register entry and html_tree rows stay consistent. The same
    page with a decorative image instead (alt="", role=presentation or aria-hidden="true") must pass Whole: the twin."""
    path = unit["path"]
    if variant == "image in the parent section":
        parents = {tuple(item["path"]) for item in unit["inherited"] if len(item["path"]) < len(path)}
        if not parents:
            return None
        section = list(max(parents, key=len))
    else:
        section = path
    planted = after_heading(fixture.data, section[-1], MEDIA[variant])
    twin = after_heading(fixture.data, section[-1], DECORATIVE[rng.choice(sorted(DECORATIVE))])
    if planted is None or twin is None:
        return None
    twin_doc = lab.page_context(fixture, twin)
    if twin_doc is None:
        return None
    try:
        twin_unit = rebuild(twin_doc, path, [])
        if twin_unit is None or "Whole" in sc.check_unit(twin_unit, twin_doc):
            lab.twin_failures.append({"class": "media", "unit": unit["id"], "doc": fixture.phone, "variant": variant})
            return None
    finally:
        twin_doc.close()
    doc = lab.page_context(fixture, planted)
    if doc is None:
        return None
    # Valid only if the media landed in the main content html_tree reads, in the section meant (e.g. an image after
    # a page title that sits above the content block is not in the page's content at all).
    result, _ = doc.html.fresh(doc.entry)
    if not any(note.get("path") == list(section) and sc.MEDIA_NOTE.match(note.get("note", ""))
               for note in result.get("notes") or []):
        doc.close()
        return None
    return rebuild(doc, path, []), doc, variant


def before_next_heading(data, heading, snippet):
    """(the page with `snippet` inserted just before the first heading after the one whose text is `heading`, or before
    </main> when none follows; that heading's level), or None."""
    text = data.decode("utf-8", "surrogateescape")
    hits = [m for m in HEADING.finditer(text)
            if " ".join(unescape(re.sub(r"<[^>]+>", "", m.group(2))).split()) == " ".join(heading.split())]
    if len(hits) != 1:
        return None
    after = HEADING.search(text, hits[0].end())
    at = after.start() if after else text.find("</main>", hits[0].end())
    if at < 0:
        return None
    return (text[:at] + snippet + text[at:]).encode("utf-8", "surrogateescape"), int(hits[0].group(1))


LINKS_ONLY = {
    "list of links": '<ul><li><a href="/planted/a.html">Winter weather safety</a></li>'
                     '<li><a href="https://www.example.gov/b.pdf">Cold stress fact sheet</a></li></ul>',
    "links as paragraphs": '<p><a href="/planted/a.html">Fact sheet: winter weather</a></p>'
                           '<p><a href="/planted/b.html">Fact sheet: cold stress</a></p>',
    "one link": '<p><a href="https://www.example.gov/c">More about cold weather</a></p>',
    # Review round 3, thin cards: links and fewer than 8 other words, no list, table or safety word.
    "links and a few words": '<p>Read more: <a href="/planted/a.html">Cold stress fact sheet</a></p>'
                             '<p><a href="/planted/b.html">Report it now</a> online.</p>',
}
LINKS_TITLE = "Learn more"
GUIDANCE = "<p>Wear warm layers and keep them dry while you are outside.</p>"


def plant_links_only(rng, lab, fixture, unit, variant):
    """A subsection of the unit's section that holds only link titles, or links and a few words (page, register and
    html_tree rows consistent). The twin, the same links with a sentence of guidance (8 words or more), must pass
    Stands alone."""
    made = before_next_heading(fixture.data, unit["path"][-1], "")
    if made is None or made[1] >= 6 or LINKS_TITLE.encode() in fixture.data:
        return None
    level = made[1] + 1
    head = f"<h{level}>{LINKS_TITLE}</h{level}>{LINKS_ONLY[variant]}"
    path = list(unit["path"]) + [LINKS_TITLE]
    twin_doc = lab.page_context(fixture, before_next_heading(fixture.data, unit["path"][-1], head + GUIDANCE)[0])
    if twin_doc is None:
        return None
    try:
        twin_unit = rebuild(twin_doc, path, [])
        if twin_unit is None:
            return None
        if "Stands alone" in sc.check_unit(twin_unit, twin_doc):
            lab.twin_failures.append({"class": "links only", "unit": unit["id"], "doc": fixture.phone,
                                      "variant": variant})
            return None
    finally:
        twin_doc.close()
    doc = lab.page_context(fixture, before_next_heading(fixture.data, unit["path"][-1], head)[0])
    if doc is None:
        return None
    planted = rebuild(doc, path, [])
    if planted is None:
        doc.close()
        return None
    return planted, doc, variant


FOOTNOTE_MARKS = {"superscript number": "<sup>7</sup>", "in-page note link": '<a href="#fn7">7</a>',
                  "linked superscript": '<sup><a href="#note2">2</a></sup>', "superscript symbol": "<sup>*</sup>"}


# The label of each mark's footnote, put on the page outside the unit as a reference list (the builder does not read
# list rows as footnote rows, so the card cannot carry it): a bare <sup> is a footnote mark only when its label stands
# on the page; without one it is an exponent ("m\u00b2", review round 3).
FOOTNOTE_LABELS = {"superscript number": "7", "in-page note link": "7", "linked superscript": "2",
                   "superscript symbol": "*"}


def other_section_with(data, path, snippet):
    """The page with `snippet` right after the first heading that is not on this heading path, or None."""
    text = data.decode("utf-8", "surrogateescape")
    on_path = {" ".join(title.split()) for title in path}
    for match in HEADING.finditer(text):
        title = " ".join(unescape(re.sub(r"<[^>]+>", "", match.group(2))).split())
        if title and title not in on_path:
            page = after_heading(data, title, snippet)
            if page is not None:
                return page
    return None


def mark_notes(doc, path):
    """html_tree's footnote-mark and superscript notes in the section at this heading path."""
    result, _ = doc.html.fresh(doc.entry)
    return [note["note"] for note in result.get("notes") or []
            if note.get("path") == list(path) and note.get("note") in ("footnote mark", "superscript")]


def plant_footnote_mark(rng, lab, fixture, unit, variant):
    """A footnote mark after a word of the unit's own text, with its footnote in a reference list on the page but no
    footnote in the card. Twins that must pass Stands alone: the same word followed by a superscript that is not a
    mark ("TM"); and, for a bare <sup> mark, the same mark with no label on the page (an exponent)."""
    words = sorted({w for item in unit["rows"] for w in re.findall(r"\b[A-Za-z]{5,}\b", item["text"])
                    if fixture.data.count(w.encode("ascii")) == 1})
    if not words:
        return None
    word = rng.choice(words).encode("ascii")
    mark = FOOTNOTE_MARKS[variant].encode("ascii")
    label = f"<ul><li>{FOOTNOTE_LABELS[variant]} Planted note text.</li></ul>"
    labelled = other_section_with(fixture.data, unit["path"], label)
    if labelled is None or labelled.count(word) != 1:
        return None
    twins = [("TM", fixture.data.replace(word, word + b"<sup>TM</sup>", 1))]
    if b"<a" not in mark:
        twins.append(("exponent", fixture.data.replace(word, word + mark, 1)))
    for name, page in twins:
        twin_doc = lab.page_context(fixture, page)
        if twin_doc is None:
            return None
        try:
            twin_unit = rebuild(twin_doc, unit["path"], [])
            if twin_unit is None or (name == "exponent" and mark_notes(twin_doc, unit["path"]) != ["superscript"]):
                return None              # e.g. a numbered list on the page already labels this mark: no exponent twin
            if "Stands alone" in sc.check_unit(twin_unit, twin_doc):
                lab.twin_failures.append({"class": "footnote mark", "unit": unit["id"], "doc": fixture.phone,
                                          "variant": variant, "twin": name})
                return None
        finally:
            twin_doc.close()
    doc = lab.page_context(fixture, labelled.replace(word, word + mark, 1))
    if doc is None:
        return None
    planted = rebuild(doc, unit["path"], [])
    if planted is None or mark_notes(doc, unit["path"]) != ["footnote mark"] or not any(
            ch in "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079*"
            for item in planted["rows"] for ch in item["text"]):
        doc.close()
        return None
    return planted, doc, variant


def plant_bare_title(rng, lab, fixture, unit):
    """The card titled with its last heading alone ("Don't:"), not its whole heading path."""
    if len(unit["path"]) < 2:
        return None
    unit = copy.deepcopy(unit)
    unit["title"] = unit["path"][-1]
    return unit, lab.clean(fixture), "last heading only"


def plant_html_opening(rng, lab, fixture, unit, variant):
    """The publisher's page with a paragraph that opens with an unresolved reference as the section's first row
    (page, register and html_tree rows consistent; valid only where it becomes the unit's first row)."""
    page = after_heading(fixture.data, unit["path"][-1], f"<p>{variant}</p>")
    doc = lab.page_context(fixture, page) if page is not None else None
    if doc is None:
        return None
    planted = rebuild(doc, unit["path"], [])
    if planted is None or not planted["rows"] or planted["rows"][0]["text"] != variant:
        doc.close()
        return None
    return planted, doc, variant


def plant_dropped_any_warning(rng, lab, fixture, unit):
    """Drop a warning row the card shows: its own or an inherited one."""
    spots = [("rows", k) for k, item in enumerate(unit["rows"]) if item["kind"] == "warning"]
    spots += [("inherited", k) for k, item in enumerate(unit["inherited"]) if item["kind"] == "warning"]
    if not spots or (len(unit["rows"]) < 2 and all(where == "rows" for where, _ in spots)):
        return None
    where, k = rng.choice(spots)
    unit = copy.deepcopy(unit)
    unit[where].pop(k)
    return unit, lab.clean(fixture), f"{'own' if where == 'rows' else 'inherited'} warning"


def plant_snapshot(rng, lab, fixture, unit, variant):
    data = fixture.data
    if variant == "a byte added at the end":
        changed = data + b"\n"
    elif variant == "a word changed in the page":
        words_in = [w for item in unit["rows"] for w in re.findall(r"\b[A-Za-z]{5,}\b", item["text"])
                    if w.encode("ascii") in data]
        if not words_in:
            return None
        word = rng.choice(words_in).encode("ascii")
        changed = data.replace(word, word[::-1] if word[::-1] != word else word + b"s", 1)
    else:
        other = [f for f in lab.fixtures.values() if f is not fixture]
        changed = rng.choice(other).data
    doc = lab.context(fixture, snapshot=changed)
    return rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]]), doc, variant


RECHECK = {"the day before the build date": "2026-12-06", "the build date itself": DATE,
           "a year before the build date": "2025-12-07", "missing": None, "not a date": "next spring"}


def plant_recheck(rng, lab, fixture, unit, variant):
    entry = copy.deepcopy(fixture.entry)
    if RECHECK[variant] is None:
        del entry["recheckBy"]
    else:
        entry["recheckBy"] = RECHECK[variant]
    doc = lab.context(fixture, entry=entry)
    return rebuild(doc, unit["path"], [item["id"] for item in unit["rows"]]), doc, variant


HTML_CLASSES = [
    ("HTML: changed word", "Verbatim", plant_changed_word, None),
    ("HTML: dropped row", "Whole", plant_dropped_row, None),
    ("HTML: dropped warning", "Whole", plant_dropped_any_warning, None),
    ("HTML: rows out of order", "Whole", plant_out_of_order, None),
    ("HTML: snapshot hash mismatch", "Verbatim", plant_snapshot,
     ["a byte added at the end", "a word changed in the page", "another page's snapshot under this name"]),
    ("HTML: recheckBy passed", "Current", plant_recheck, list(RECHECK)),
    ("HTML: unknown register flag", ("Current", "Rights"), plant_flag, FLAGS),
    ("HTML: not-carded scope", ("Current", "Rights"), plant_scope, SCOPES),
    ("HTML: skipped image or media", "Whole", plant_media, list(MEDIA)),
    ("HTML: unresolved opening reference", "Stands alone", plant_html_opening, OPENINGS),
    ("HTML: links-only section", "Stands alone", plant_links_only, list(LINKS_ONLY)),
    ("HTML: footnote mark without its footnote", "Stands alone", plant_footnote_mark, list(FOOTNOTE_MARKS)),
    ("HTML: title without its heading path", "Verbatim", plant_bare_title, None),
]


# ---------------------------------------------------------------------------------------------------------------
# Running the classes

# PDF classes that need a table: their pool adds the clean units the PDF table rule alone rejects (Parse check).
TABLE_CLASSES = frozenset({"changed number", "truncated table", "parse corruption: shifted table cells",
                           "parse corruption: merged column"})


def plant_run(lab, pool, classes, per_class, seed, log, tables=()):
    results = []
    for name, gate, plant, variants in classes:
        gates = (gate,) if isinstance(gate, str) else tuple(gate)
        units = list(pool) + (list(tables) if name in TABLE_CLASSES else [])
        rng = random.Random(f"{seed}-plant-{name}")
        order = list(range(len(units)))
        rng.shuffle(order)
        planted, caught, others, bases, kinds, misses = 0, 0, Counter(), set(), Counter(), []
        attempts = 0
        twins_before = len(lab.twin_failures)
        while units and planted < per_class and attempts < 20 * len(units):
            fixture, unit = units[order[attempts % len(order)]]
            variant = variants[planted % len(variants)] if variants else None
            attempts += 1
            made = plant(rng, lab, fixture, unit, variant) if variants else plant(rng, lab, fixture, unit)
            if made is None:
                continue
            defect, doc, kind = made
            try:
                if defect is None:
                    continue
                failed = sc.check_unit(json.loads(json.dumps(defect)), doc)
            finally:
                if doc is not lab.clean(fixture):
                    doc.close()
            planted += 1
            bases.add(unit["id"])
            kinds[kind] += 1
            if all(g in failed for g in gates):
                caught += 1
            else:
                misses.append({"unit": unit["id"], "doc": fixture.phone, "variant": kind, "failed": failed})
            others.update(g for g in failed if g not in gates)
        # A twin that failed is a failure of the class, even when later plants filled the quota (review round 3).
        twins = len(lab.twin_failures) - twins_before
        results.append({"class": name, "gate": " + ".join(gates), "planted": planted, "caught": caught,
                        "base_units": len(bases), "variants": dict(kinds), "also_fired": dict(others),
                        "twin_failures": twins, "misses": misses[:5]})
        log(f"{name}: {caught}/{planted} caught by {' + '.join(gates)}"
            + (f"; {twins} twin(s) FAILED" if twins else ""))
    return results


def run_html(root, seed, per_class, html_tree, log):
    try:
        lab = HtmlLab(root, html_tree)
    except ImportError as error:
        log(f"HTML plants skipped: {error}")
        return {"skipped": str(error)}
    try:
        summary = lab.build()
        passed = set(summary["cards"])
        if not passed:
            reasons = [page.get("reason") for page in lab.report.get("pages", [])]
            log(f"HTML plants skipped: no HTML fixture unit passed ({reasons[:2]})")
            return {"skipped": f"no HTML fixture unit passed; html_tree: {reasons[:2]}"}
        pool = []
        for fixture in lab.fixtures.values():
            doc = lab.clean(fixture)
            pool += [(fixture, unit) for unit in (sc.build_unit(doc, r) for r in doc.runs) if unit["id"] in passed]
        log(f"HTML fixtures: {len(lab.fixtures)} pages, {summary['units']} units, {len(passed)} cards; rejected by "
            f"gate: {summary['rejected_units_by_gate']}. html_tree parsers: {summary['html_parsers']}.")
        results = plant_run(lab, pool, HTML_CLASSES, per_class, seed, log)
        rejects = [json.loads(line) for line in Path(lab.args.rejects).read_text(encoding="utf-8").splitlines()]
        return {"pages": len(lab.fixtures), "units": summary["units"], "cards": len(passed),
                "rejected_units_by_gate": summary["rejected_units_by_gate"], "rejects": rejects,
                "parsers": summary["html_parsers"], "classes": results, "twin_failures": list(lab.twin_failures)}
    finally:
        lab.close()


def has_table(unit):
    return any(item["kind"] == "table" for item in unit["rows"] + unit["inherited"])


def table_rule_only(failed):
    """True when the PDF table rule (Parse check) is the only reason a unit fails."""
    return set(failed) == {"Parse check"} and all(sc.PDF_TABLE in reason for reason in failed["Parse check"])


def run(seed=SEED, per_class=60, docs=36, control_docs=12, controls=100, work=None, log=print, html_tree=None):
    with tempfile.TemporaryDirectory(dir=work) as temporary:
        root = Path(temporary)
        lab = Lab(root / "base", seed, 1, docs)
        summary = lab.build()
        pool, tables, rejected_clean = [], [], []
        for fixture in lab.fixtures.values():
            doc = lab.clean(fixture)
            for unit in (sc.build_unit(doc, r) for r in doc.runs):
                failed = sc.check_unit(unit, doc)
                if not failed:
                    pool.append((fixture, unit))
                elif has_table(unit) and table_rule_only(failed):
                    tables.append((fixture, unit))
                else:
                    rejected_clean.append({"unit": unit["id"], "doc": fixture.phone, "failed": failed})
        if rejected_clean or len(summary["cards"]) != len(pool):
            raise AssertionError(f"clean fixture units were rejected: {rejected_clean[:3]}")
        log(f"Fixture library: {docs} documents, {summary['units']} units, {len(summary['cards'])} cards; the "
            f"other {len(tables)} clean units show a table and the PDF table rule alone rejects them. Parse engine: "
            f"{summary['parse_engine']}.")
        results = plant_run(lab, pool, CLASSES, per_class, seed, log, tables)
        twins = list(lab.twin_failures)
        lab.close()
        control = Lab(root / "controls", seed + 1, 1001, control_docs)
        units, table_units = [], []
        for fixture in control.fixtures.values():
            doc = control.clean(fixture)
            for unit in (sc.build_unit(doc, r) for r in doc.runs):
                (table_units if has_table(unit) else units).append((fixture, unit))
        rng = random.Random(f"{seed}-controls")
        sample = rng.sample(units, min(controls, len(units)))
        rejected = []
        for fixture, unit in sample:
            failed = sc.check_unit(json.loads(json.dumps(unit)), control.clean(fixture))
            if failed:
                rejected.append({"unit": unit["id"], "doc": fixture.phone, "failed": failed})
        # Clean units that show a table are controls for the table rule: each must fail it, and nothing else.
        table_other = []
        for fixture, unit in table_units:
            failed = sc.check_unit(json.loads(json.dumps(unit)), control.clean(fixture))
            if not table_rule_only(failed):
                table_other.append({"unit": unit["id"], "doc": fixture.phone, "failed": failed})
        control.close()
        log(f"Clean controls: {len(sample)} units from {control_docs} other documents, {len(rejected)} rejected; "
            f"{len(table_units)} clean units with a table, {len(table_units) - len(table_other)} rejected by the "
            f"table rule alone")
        html = run_html(root / "html", seed, per_class, html_tree, log)
        return {"seed": seed, "per_class": per_class, "fixture_documents": docs, "fixture_units": summary["units"],
                "table_units": len(tables), "parse_engine": summary["parse_engine"], "classes": results,
                "twin_failures": twins,
                "controls": {"units": len(sample), "rejected": len(rejected), "details": rejected[:5],
                             "table_units": len(table_units), "table_units_not_by_the_rule_alone": len(table_other),
                             "table_details": table_other[:5]},
                "html": html}


def passed(result, per_class, controls):
    """The run passes only if every class planted its quota and the gate meant for it caught every copy, no twin
    failed anywhere (PDF or HTML), every clean control passed, every clean table control failed the table rule alone,
    and the HTML part ran."""
    html = result["html"]
    rows = result["classes"] + html.get("classes", [])
    return (all(row["planted"] >= per_class and row["caught"] == row["planted"] and not row.get("twin_failures")
                for row in rows)
            and result["controls"]["rejected"] == 0 and result["controls"]["units"] >= controls
            and result["controls"]["table_units_not_by_the_rule_alone"] == 0
            and not result["twin_failures"] and not html.get("twin_failures") and "skipped" not in html)


def table(result):
    lines = ["| Class | Gate meant for it | Planted | Base units | Caught | Twin failures | Also fired |",
             "|---|---|---:|---:|---:|---:|---|"]
    rows = result["classes"] + (result.get("html") or {}).get("classes", [])
    for row in rows:
        also = ", ".join(f"{gate} {n}" for gate, n in sorted(row["also_fired"].items())) or "none"
        lines.append(f"| {row['class']} | {row['gate']} | {row['planted']} | {row['base_units']} | "
                     f"{row['caught']} ({100 * row['caught'] / max(row['planted'], 1):.0f}%) | "
                     f"{row.get('twin_failures', 0)} | {also} |")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--per-class", type=int, default=60)
    parser.add_argument("--controls", type=int, default=100)
    parser.add_argument("--json", type=Path, help="write the full result here")
    args = parser.parse_args(argv)
    result = run(args.seed, args.per_class, controls=args.controls)
    print(table(result))
    controls = result["controls"]
    print(f"\nClean controls: {controls['units']} units, {controls['rejected']} rejected. Clean units with a table: "
          f"{controls['table_units']}, {controls['table_units_not_by_the_rule_alone']} not rejected by the PDF table "
          f"rule alone.")
    html = result["html"]
    print(f"Twin failures: PDF {len(result['twin_failures'])}, HTML {len(html.get('twin_failures') or [])}.")
    if args.json:
        args.json.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    ok = passed(result, args.per_class, args.controls)
    if "skipped" in html:
        print(f"HTML classes not run: {html['skipped']}")
    print("PASS: every planted defect caught by the gate meant for it." if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
