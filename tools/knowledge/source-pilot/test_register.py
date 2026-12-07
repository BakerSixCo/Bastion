"""Checks for the source-card pilot register (lay-sources-1, docs/source-cards-design.md P1).

Run: python -I tools/knowledge/source-pilot/test_register.py

The register (register.json) lists public-facing US federal pages and the evidence pages behind their rights and
audience. Snapshots live in files/ (gitignored, managed content), each named by its SHA-256. Without the files/
folder the schema checks still run and the snapshot checks are skipped; with it, every snapshot must be present and
match its hash, and every quoted date, audience and rights statement must appear in the snapshot it cites.
"""
import calendar
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import unittest
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGISTER = HERE / "register.json"
FILES = HERE / "files"
CARDS = ROOT / "tools/knowledge/cards"
KIT_SCHEMA = ROOT / "tools/kit/sources.schema.json"

# The pilot is US federal only (lay-sources-1). Publisher name -> the hosts its pages may come from.
FEDERAL = {
    "Centers for Disease Control and Prevention": ("cdc.gov",),
    "Federal Emergency Management Agency": ("ready.gov", "fema.gov"),
    "National Oceanic and Atmospheric Administration": ("weather.gov", "noaa.gov"),
    "National Park Service": ("nps.gov",),
    "U.S. Forest Service": ("fs.usda.gov",),
    "U.S. Environmental Protection Agency": ("epa.gov",),
    "U.S. Food and Drug Administration": ("fda.gov",),
    "National Library of Medicine": ("medlineplus.gov",),
}
AUDIENCES = ("lay", "trained", "clinician", "official")
EVIDENCE_KINDS = ("label", "page", "site")
DATE_KINDS = ("reviewed", "updated", "published", "created")
FORMATS = {"html": ".html", "pdf": ".pdf"}
SHA = re.compile(r"^[0-9a-f]{64}$")
ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ISO_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISO_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
# Medical card topics need lay sources (source-cards design, Audience gate). Same areas as tools/kit/test_kit.py.
MEDICAL_AREAS = {
    "first-aid", "trauma-care", "burns", "wound-care", "eye-injury", "cold-injury", "heat-illness",
    "altitude-illness", "envenomation", "drowning", "infection", "medicines", "obstetrics", "cbrn-medical",
    "triage", "caregiving", "clinical-medicine", "military-medicine", "mental-health", "chronic-disease",
    "pediatrics", "reproductive-health", "rehabilitation", "surgery", "dermatology", "eye-care", "substance-use",
    "poisoning", "prehospital-care", "public-health", "aerospace-medicine", "diving-medicine", "maritime-medicine",
    "casualty-evacuation",
}
# The 31 medical card topics of the pilot (by card id; titles come from the cards).
MEDICAL_CARDS = {
    "altitude-illness-treatment", "altitude-sickness-recognition", "anaphylaxis-recognition-treatment",
    "animal-bite-first-aid", "bleeding-severe-limb", "burn-first-aid", "carbon-monoxide-poisoning", "choking-adult",
    "cpr-adult", "dehydration-signs", "diarrhea-field-care", "drowning-rescue-care", "eye-injury-first-aid",
    "fracture-splinting", "frostbite-treatment", "head-injury-warning-signs", "heat-exhaustion-treatment",
    "heat-stroke-signs-treatment", "hypothermia-signs", "hypothermia-treatment", "insect-sting-bite-care",
    "oral-rehydration-solution", "potassium-iodide-radiation", "shock-recognition-treatment", "snakebite-do-not",
    "snakebite-first-aid", "spider-scorpion-bite-care", "sprain-strain-care", "sucking-chest-wound",
    "wound-cleaning", "wound-infection-signs",
}


# Flags: any flag stops the card builder (source-cards-1), which fails closed on a flag it does not know.
FLAGS = {
    "rights-unverified": "the text is not yet shown to be the publisher's own work",
    "conflicts-with-newer-source": "its advice conflicts with a newer source; the currency step decides first",
    "medical-sections-outdated": "its medical sections give outdated advice; only the sections named in scope may "
                                 "be carded",
}
NOT_CARDED = "Not carded:"


def not_carded(entry):
    """A source the card builder must skip: any flag, or a scope that starts with 'Not carded:'."""
    return bool(entry.get("flags")) or str(entry.get("scope") or "").startswith(NOT_CARDED)


def norm(text):
    """One line, single spaces, no space before closing punctuation or after an opening bracket."""
    text = " ".join(text.replace("­", "").split())
    text = re.sub(r" ([,.;:!?)\]])", r"\1", text)
    return re.sub(r"([(\[]) ", r"\1", text)


def html_text(raw):
    """Visible text of an HTML snapshot: scripts, styles and comments dropped, tags become spaces."""
    page = raw.decode("utf-8", errors="replace")
    page = re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1\s*>", " ", page)
    page = re.sub(r"(?s)<!--.*?-->", " ", page)
    page = re.sub(r"(?s)<[^>]*>", " ", page)
    return norm(html.unescape(page))


def pdf_text(path):
    """Text layer of a PDF snapshot by pdftotext, or None when pdftotext is not installed."""
    tool = shutil.which("pdftotext")
    if not tool:
        return None
    out = subprocess.run([tool, "-q", "-enc", "UTF-8", str(path), "-"], capture_output=True, check=True).stdout
    return norm(out.decode("utf-8", errors="replace").replace("\f", " "))


def snapshot_text(path, fmt):
    return html_text(path.read_bytes()) if fmt == "html" else pdf_text(path)


def add_months(day, months):
    month = day.month - 1 + months
    year, month = day.year + month // 12, month % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def host_ok(url, publisher):
    host = urlsplit(url).hostname or ""
    return any(host == h or host.endswith("." + h) for h in FEDERAL.get(publisher, ()))


def card_titles():
    titles = {}
    for path in sorted(CARDS.glob("*.json")):
        card = json.loads(path.read_text(encoding="utf-8"))
        titles[card["title"]] = path.stem
    return titles


def subject_areas():
    schema = json.loads(KIT_SCHEMA.read_text(encoding="utf-8"))
    return set(schema["$defs"]["subject"]["properties"]["area"]["enum"])


def header_charset(content_type):
    """The charset parameter of a Content-Type header, verbatim, or None when the header gives none."""
    found = re.search(r"(?i)charset=\"?([^;\s\"]+)", content_type or "")
    return found.group(1) if found else None


def check_content_type(item, problems, where):
    """contentType is the HTTP response header verbatim; charset is its charset parameter (null when absent).
    html_tree.py (html-tree-1) reads both: some hosts declare the charset only in the header."""
    kind = str(item.get("contentType") or "")
    wanted = {"html": "text/html", "pdf": "application/pdf"}.get(item.get("format"))
    if not wanted or not kind.lower().startswith(wanted):
        problems.append(f"{where}: contentType {kind!r} does not match format {item.get('format')!r}")
    if item.get("charset") != header_charset(kind):
        problems.append(f"{where}: charset must be the Content-Type header's charset ({header_charset(kind)!r})")


def check_evidence(item, problems, where):
    """An evidence page: a publisher's own rights or audience statement, snapshotted and quoted."""
    for field in ("id", "publisher", "url", "file", "sha256", "format", "contentType", "charset", "retrieved",
                  "quotes"):
        if field not in item:
            problems.append(f"{where}: no {field}")
    if problems:
        return
    if not ID.match(item["id"]):
        problems.append(f"{where}: bad id")
    if item["publisher"] not in FEDERAL or not host_ok(item["url"], item["publisher"]):
        problems.append(f"{where}: not a federal publisher page")
    if not SHA.match(item["sha256"]) or item["file"] != item["sha256"] + FORMATS.get(item["format"], "?"):
        problems.append(f"{where}: file must be named by its SHA-256")
    if not ISO_TIME.match(item["retrieved"]):
        problems.append(f"{where}: retrieved is not an ISO UTC time")
    check_content_type(item, problems, where)
    if not item["quotes"] or not all(isinstance(q, str) and len(q) >= 10 for q in item["quotes"]):
        problems.append(f"{where}: needs quotes")


def check_entry(entry, evidence, titles, areas, problems):
    """Schema and rules for one source. Appends a message per problem; an empty list means the entry passes."""
    where = entry.get("id", "?")
    required = ("id", "file", "title", "publisher", "edition", "sha256", "origin", "url", "licence", "tier",
                "flags", "format", "contentType", "charset", "audience", "audienceStated", "audienceEvidence",
                "subjects", "rights", "rightsPolicy", "scope", "thirdPartyChecked", "retrieved", "lastReviewed",
                "recheckBy", "topics")
    for field in required:
        if field not in entry:
            problems.append(f"{where}: no {field}")
    if any(p.startswith(where + ": no ") for p in problems):
        return
    if not ID.match(entry["id"]):
        problems.append(f"{where}: bad id")
    if entry["publisher"] not in FEDERAL:
        problems.append(f"{where}: publisher {entry['publisher']!r} is not a federal publisher of the pilot")
    elif not entry["url"].startswith("https://") or not host_ok(entry["url"], entry["publisher"]):
        problems.append(f"{where}: URL is not on the publisher's own host")
    if "/ency/" in entry["url"]:
        problems.append(f"{where}: MedlinePlus encyclopedia pages are A.D.A.M. copyright, never a source")
    if entry["format"] not in FORMATS:
        problems.append(f"{where}: format must be html or pdf")
    check_content_type(entry, problems, where)
    if not SHA.match(entry["sha256"] or "") or entry["file"] != f"{entry['sha256']}{FORMATS.get(entry['format'], '?')}":
        problems.append(f"{where}: file must be <sha256>.<format>")
    if entry["origin"] != "url" or entry["tier"] != "own" or not entry["licence"]:
        problems.append(f"{where}: origin url, tier own and a licence are required")
    rights = entry["rights"]
    if not isinstance(rights, dict) or not str(rights.get("basis") or "").strip():
        problems.append(f"{where}: no rights.basis")
    else:
        # The card builder (source-cards-1) reads rights as exactly {basis, attribution, thirdParty}.
        if set(rights) != {"basis", "attribution", "thirdParty"}:
            problems.append(f"{where}: rights must hold exactly basis, attribution and thirdParty")
        if not str(rights.get("attribution") or "").strip():
            problems.append(f"{where}: no rights.attribution")
        if not isinstance(rights.get("thirdParty"), list):
            problems.append(f"{where}: rights.thirdParty must be a list (empty when none)")
        for item in rights.get("thirdParty") or []:
            located = [k for k in ("path", "text") if isinstance(item, dict) and str(item.get(k) or "").strip()]
            if not (isinstance(item, dict) and item.get("kind") and len(located) == 1 and set(item) == {"kind", *located}):
                problems.append(f"{where}: a third-party element is {{kind, path}} or {{kind, text}}")
    if entry.get("rightsPolicy") not in evidence:
        problems.append(f"{where}: rightsPolicy names no evidence page")
    elif evidence[entry["rightsPolicy"]]["publisher"] != entry["publisher"]:
        problems.append(f"{where}: rights policy belongs to another publisher")
    for field in ("scope", "thirdPartyChecked"):
        if not str(entry.get(field) or "").strip():
            problems.append(f"{where}: no {field}")
    if entry["audience"] not in AUDIENCES:
        problems.append(f"{where}: audience must be one of {AUDIENCES}")
    proof = entry["audienceEvidence"]
    if not (isinstance(proof, dict) and str(proof.get("quote") or "").strip() and proof.get("kind") in EVIDENCE_KINDS
            and (proof.get("source") == "page" or proof.get("source") in evidence)):
        problems.append(f"{where}: no audience evidence (quote, kind, source)")
    if not str(entry["audienceStated"] or "").strip():
        problems.append(f"{where}: no audienceStated")
    if not ISO_TIME.match(entry["retrieved"] or ""):
        problems.append(f"{where}: retrieved is not an ISO UTC time")
        return
    printed = entry["lastReviewed"]
    if printed is not None:
        if not (isinstance(printed, dict) and printed.get("text") and ISO_DAY.match(printed.get("date") or "")
                and printed.get("kind") in DATE_KINDS):
            problems.append(f"{where}: lastReviewed needs text, date and kind")
            return
        if entry["edition"] != printed["date"]:
            problems.append(f"{where}: edition must be the printed date")
    elif entry["edition"] is not None:
        problems.append(f"{where}: no printed date, so edition is null")
    # Recheck 12 months after retrieval: on that day the publisher served the page as current (coordinator 12-07).
    # The printed date stays in lastReviewed and is shown beside it.
    base = datetime.strptime(entry["retrieved"], "%Y-%m-%dT%H:%M:%SZ").date()
    if entry["recheckBy"] != add_months(base, 12).isoformat():
        problems.append(f"{where}: recheckBy must be {add_months(base, 12)} (12 months after retrieval)")
    for flag in entry["flags"]:
        if flag not in FLAGS:
            problems.append(f"{where}: unknown flag {flag!r} (add it to FLAGS with its meaning)")
    if "rights-unverified" in entry["flags"] and not str(entry["scope"]).startswith(NOT_CARDED):
        problems.append(f"{where}: a rights-unverified source must have a scope that says it is not carded")
    subjects = entry["subjects"]
    if not subjects or any(s.get("area") not in areas or s.get("class") not in (1, 2, 3) for s in subjects):
        problems.append(f"{where}: subjects need kit areas and a class 1-3")
    if not entry["topics"]:
        problems.append(f"{where}: covers no topic")
    for topic in entry["topics"]:
        if topic not in titles:
            problems.append(f"{where}: {topic!r} is not a card title")
        elif titles[topic] in MEDICAL_CARDS and entry["audience"] != "lay":
            problems.append(f"{where}: medical topic {topic!r} needs a lay source")
    for topic in entry.get("partial", {}):
        if topic not in entry["topics"]:
            problems.append(f"{where}: partial topic {topic!r} is not in topics")
    faq = entry.get("faq")
    if faq is not None:
        # lay-sources-2: publisher question items counted by code (html_tree rows), kept as test-question coverage.
        if not (isinstance(faq, dict) and set(faq) == {"items", "onTopic", "method"} and isinstance(faq["items"], int)
                and isinstance(faq["onTopic"], int) and 1 <= faq["items"] and 0 <= faq["onTopic"] <= faq["items"]
                and str(faq["method"]).strip()):
            problems.append(f"{where}: faq must be {{items >= 1, onTopic <= items, method}}")


def load():
    return json.loads(REGISTER.read_text(encoding="utf-8"))


class RegisterTest(unittest.TestCase):
    def setUp(self):
        self.register = load()
        self.entries = self.register["entries"]
        self.evidence = {item["id"]: item for item in self.register["evidence"]}
        self.titles = card_titles()
        self.areas = subject_areas()

    def test_schema_and_rules(self):
        problems = []
        for i, item in enumerate(self.register["evidence"]):
            check_evidence(item, problems, f"evidence[{i}]")
        for entry in self.entries:
            check_entry(entry, self.evidence, self.titles, self.areas, problems)
        self.assertEqual([], problems)

    def test_sources_withheld_from_cards(self):
        """Coordinator decisions 12-07: these must never reach the card builder as cardable."""
        by_id = {e["id"]: e for e in self.entries}
        for source in ("epa-emergency-disinfection", "ready-burns", "nps-yose-rattlesnakes",
                       "usfs-sequoia-brave-the-elements"):
            with self.subTest(source=source):
                self.assertTrue(not_carded(by_id[source]))
        self.assertTrue(by_id["epa-emergency-disinfection"]["scope"].startswith(NOT_CARDED))
        self.assertIn("rights-unverified", by_id["ready-burns"]["flags"])

    def test_size_and_unique(self):
        # lay-sources-1 took 20 to 50; lay-sources-2 adds up to 60 FAQ pages (110 in all).
        self.assertTrue(20 <= len(self.entries) <= 110, f"{len(self.entries)} sources; the pilot takes 20 to 110")
        ids = [e["id"] for e in self.entries] + list(self.evidence)
        self.assertEqual(len(ids), len(set(ids)), "ids are unique")
        urls = [e["url"] for e in self.entries]
        self.assertEqual(len(urls), len(set(urls)), "a page is registered once")

    def test_every_medical_topic_is_listed(self):
        """The report counts what is covered; here every medical topic with a source must use lay sources only."""
        medical = {t for t, card in self.titles.items() if card in MEDICAL_CARDS}
        self.assertEqual(31, len(medical), "the pilot has 31 medical card topics")
        for entry in self.entries:
            if medical & set(entry["topics"]):
                self.assertEqual("lay", entry["audience"], entry["id"])

    def test_snapshots_match_hashes_and_quotes(self):
        if not FILES.is_dir():
            self.skipTest("files/ is not on this machine (snapshots are gitignored); hashes and quotes not checked")
        checked = 0
        texts = {}
        for item in list(self.register["evidence"]) + list(self.entries):
            path = FILES / item["file"]
            with self.subTest(file=item["file"]):
                self.assertTrue(path.is_file(), f"missing snapshot {item['file']} for {item['id']}")
                self.assertEqual(item["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
                texts[item["id"]] = snapshot_text(path, item["format"])
        for item in self.register["evidence"]:
            text = texts.get(item["id"])
            if text is None:
                continue
            for quote in item["quotes"]:
                with self.subTest(evidence=item["id"], quote=quote[:40]):
                    self.assertIn(norm(quote), text)
                    checked += 1
        for entry in self.entries:
            text = texts.get(entry["id"])
            if text is None:
                continue
            with self.subTest(entry=entry["id"]):
                if entry["lastReviewed"]:
                    self.assertIn(norm(entry["lastReviewed"]["text"]), text, "printed date not in the page")
                proof = entry["audienceEvidence"]
                source = text if proof["source"] == "page" else texts.get(proof["source"])
                if source is not None:
                    self.assertIn(norm(proof["quote"]), source, "audience quote not in its source")
                checked += 1
        self.assertGreater(checked, 0)


class RulesRejectTest(unittest.TestCase):
    """Each rule the task names fails on a planted bad entry."""

    def setUp(self):
        register = load()
        self.evidence = {item["id"]: item for item in register["evidence"]}
        self.good = json.loads(json.dumps(register["entries"][0]))
        self.titles = card_titles()
        self.areas = subject_areas()

    def problems(self, entry):
        found = []
        check_entry(entry, self.evidence, self.titles, self.areas, found)
        return found

    def test_good_entry_passes(self):
        self.assertEqual([], self.problems(self.good))

    def test_rejects(self):
        def planted(change):
            entry = json.loads(json.dumps(self.good))
            change(entry)
            return entry

        cases = {
            "no rights.basis": planted(lambda e: e["rights"].update(basis="")),
            "no rights at all": planted(lambda e: e.update(rights=None)),
            "no audience evidence": planted(lambda e: e.update(audienceEvidence={})),
            "audience quote empty": planted(lambda e: e["audienceEvidence"].update(quote=" ")),
            "non-federal publisher": planted(lambda e: e.update(publisher="American Red Cross",
                                                                url="https://www.redcross.org/take-a-class")),
            "federal name, foreign host": planted(lambda e: e.update(url="https://example.org/copy.html")),
            "A.D.A.M. encyclopedia": planted(lambda e: e.update(publisher="National Library of Medicine",
                                                                url="https://medlineplus.gov/ency/article/000057.htm")),
            "file not named by hash": planted(lambda e: e.update(file="page.html")),
            "unknown topic": planted(lambda e: e.update(topics=["Not a card"])),
            "wrong recheck date": planted(lambda e: e.update(recheckBy="2099-01-01")),
            "charset not the header's": planted(lambda e: e.update(charset="windows-1252")),
            "third-party element without path or text": planted(
                lambda e: e["rights"]["thirdParty"].append({"kind": "image"})),
            "third-party element by page number": planted(
                lambda e: e["rights"]["thirdParty"].append({"kind": "image", "pages": [2]})),
            "extra key in rights": planted(lambda e: e["rights"].update(policy="cdc-agency-materials")),
            "no third-party check recorded": planted(lambda e: e.update(thirdPartyChecked="")),
            "faq on-topic above items": planted(lambda e: e.update(faq={"items": 3, "onTopic": 5, "method": "x"})),
            "unknown flag": planted(lambda e: e.update(flags=["looks-fine"])),
            "rights unverified but carded": planted(lambda e: e.update(flags=["rights-unverified"])),
            "content type not the format's": planted(lambda e: e.update(contentType="application/pdf")),
            "clinician source on a medical topic": planted(
                lambda e: e.update(audience="clinician", topics=["CPR for an adult"])),
        }
        for name, entry in cases.items():
            with self.subTest(case=name):
                self.assertTrue(self.problems(entry), f"{name} was not rejected")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main(verbosity=2)
