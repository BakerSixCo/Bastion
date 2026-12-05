"""Offline fixtures for python -I tools/kit/test_kit.py."""

import hashlib
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("kit", HERE / "kit.py")
kit = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(kit)


def validate_schema(value, schema, root, at="$"):
    """Evaluate the JSON Schema keywords used by the kit's schema using stdlib only."""
    supported = {
        "$id", "$schema", "$defs", "$ref", "title", "description", "type", "required",
        "properties", "additionalProperties", "items", "minItems", "minLength",
        "minimum", "pattern", "enum", "const", "uniqueItems", "allOf", "if", "then", "else",
    }
    assert schema.keys() <= supported, f"{at}: unsupported schema keywords {schema.keys() - supported}"
    if "$ref" in schema:
        reference = schema["$ref"]
        assert reference.startswith("#/"), f"{at}: expected a local $ref"
        target = root
        for key in reference[2:].split("/"):
            target = target[key.replace("~1", "/").replace("~0", "~")]
        validate_schema(value, target, root, at)
    if "type" in schema:
        json_types = {
            "object": dict, "array": list, "string": str, "integer": int, "null": type(None),
        }
        kinds = schema["type"]
        kinds = [kinds] if isinstance(kinds, str) else kinds
        assert any(type(value) is json_types[kind] for kind in kinds), f"{at}: expected {kinds}"
    if "const" in schema:
        assert value == schema["const"], f"{at}: expected constant {schema['const']!r}"
    if "enum" in schema:
        assert value in schema["enum"], f"{at}: not in {schema['enum']!r}"
    if isinstance(value, str):
        assert len(value) >= schema.get("minLength", 0), f"{at}: string too short"
        if "pattern" in schema:
            assert re.search(schema["pattern"], value), f"{at}: does not match {schema['pattern']}"
    if type(value) is int and "minimum" in schema:
        assert value >= schema["minimum"], f"{at}: below minimum"
    if isinstance(value, list):
        assert len(value) >= schema.get("minItems", 0), f"{at}: too few items"
        if schema.get("uniqueItems"):
            assert len({json.dumps(v, sort_keys=True) for v in value}) == len(value), f"{at}: duplicate items"
        if "items" in schema:
            for i, child in enumerate(value):
                validate_schema(child, schema["items"], root, f"{at}[{i}]")
    if isinstance(value, dict):
        required = set(schema.get("required", []))
        assert required <= value.keys(), f"{at}: missing properties {required - value.keys()}"
        properties = schema.get("properties", {})
        extra = value.keys() - properties.keys()
        if schema.get("additionalProperties") is False:
            assert not extra, f"{at}: unexpected properties {extra}"
        for key, child in properties.items():
            if key in value:
                validate_schema(value[key], child, root, f"{at}.{key}")
    for subschema in schema.get("allOf", []):
        validate_schema(value, subschema, root, at)
    if "if" in schema:
        try:
            validate_schema(value, schema["if"], root, at)
        except AssertionError:
            branch = "else"
        else:
            branch = "then"
        if branch in schema:
            validate_schema(value, schema[branch], root, at)


class ManifestTest(unittest.TestCase):
    def test_manifest_validates_against_schema(self):
        manifest = json.loads(kit.DEFAULT_MANIFEST.read_text(encoding="utf-8"))
        schema = json.loads((HERE / "sources.schema.json").read_text(encoding="utf-8"))
        validate_schema(manifest, schema, schema)
        entries = kit.load_manifest()
        self.assertEqual(len(manifest["entries"]), len(entries))

    def test_historic_asset_matches_manifest(self):
        entries = kit.load_manifest()
        expected = sorted({
            name.rsplit("/", 1)[-1]
            for entry in entries.values()
            if "historic" in entry["flags"]
            for name in [entry["file"], (entry.get("trim") or {}).get("output")]
            if name
        })
        # The trimmed CISA AUXFOG ships under its trim name; it must stay historic on the phone.
        self.assertIn("CISA-AUXFOG-v1.1-kit-trim.pdf", expected)
        asset = HERE.parents[1] / "android/app/src/main/assets/library/historic.json"
        self.assertEqual(expected, json.loads(asset.read_text(encoding="utf-8")))


MEDICAL = {
    "first-aid", "trauma-care", "burns", "wound-care", "eye-injury", "cold-injury", "heat-illness",
    "altitude-illness", "envenomation", "drowning", "infection", "medicines", "obstetrics",
    "cbrn-medical", "triage", "caregiving",
    # added 12-04 with the new library's register (tools/kb-research/register_read.py NEW_MEDICAL)
    "clinical-medicine", "military-medicine", "mental-health", "chronic-disease", "pediatrics", "reproductive-health",
    "rehabilitation", "surgery", "dermatology", "eye-care", "substance-use", "poisoning", "prehospital-care",
    "public-health", "aerospace-medicine", "diving-medicine", "maritime-medicine", "casualty-evacuation",
}


def squash(text):
    """Whitespace and dash differences do not count when looking for a publication number."""
    return re.sub(r"\s", "", text).replace("\u2013", "-").replace("\u2014", "-").casefold()


def edition_matches(edition, printed):
    """The register's edition year is in the printed text, as 2025 or as in '7-1-25 Edition'."""
    return edition[:4] in printed or re.search(r"[\u2013/-]" + edition[2:4] + r"\b", printed) is not None


class RegisterTest(unittest.TestCase):
    """The source register of docs/library-method.md: what each document says about itself."""

    def setUp(self):
        self.entries = list(kit.load_manifest().values())
        self.own = [entry for entry in self.entries if entry["tier"] == "own"]

    def test_every_own_document_is_classified(self):
        cards = HERE.parents[1] / "tools/knowledge/cards"
        for entry in self.own:
            with self.subTest(file=entry["file"]):
                subjects = entry.get("subjects")
                self.assertTrue(subjects, "an own-tier document needs subjects with an authority class")
                areas = [subject["area"] for subject in subjects]
                self.assertEqual(len(areas), len(set(areas)), "a subject is listed once")
                if MEDICAL & set(areas) and entry["id"] != "fake-entry":
                    self.assertIn("audience", entry, "a document with a medical subject states its audience")
                if "historic" in entry["flags"]:
                    self.assertTrue(all("outdated" in subject for subject in subjects),
                                    "a historic document is outdated for every subject")
                for subject in subjects:
                    for card in subject.get("outdated", {}).get("cards", []):
                        self.assertTrue((cards / f"{card}.json").is_file(), f"no card {card}")

    def test_printed_edition_agrees_with_edition_or_is_flagged(self):
        for entry in self.entries:
            printed = entry.get("editionPrinted")
            if not printed or not entry["edition"]:
                self.assertNotIn("edition-printed-differs", entry["flags"], entry["file"])
                continue
            with self.subTest(file=entry["file"]):
                differs = not edition_matches(entry["edition"], printed["text"])
                self.assertEqual(differs, "edition-printed-differs" in entry["flags"],
                                 f"edition {entry['edition']} against printed {printed['text']!r}")

    def test_quotes_are_in_the_documents(self):
        docs = HERE / "docs"
        pdftotext = shutil.which("pdftotext")
        checked = 0
        # New library documents live in library/files/ on the PC; the phone plan maps their phone names there.
        plan = HERE / "phone-plan.json"
        library = {item["phone"][len("docs/"):]: HERE / item["pc"]
                   for item in json.loads(plan.read_text(encoding="utf-8"))["items"]
                   if item["phone"].startswith("docs/")} if plan.is_file() else {}
        for entry in self.entries:
            printed = entry.get("editionPrinted")
            supersedes = entry.get("supersedes", [])
            number = entry.get("pubNumber")
            source = docs / entry["file"]
            if not source.is_file() and entry["file"] in library:
                source = library[entry["file"]]
            if not (printed or supersedes or number) or not source.is_file():
                continue
            needed = max([10] + [item["page"] for item in supersedes] + ([printed["page"]] if printed else []))
            if source.suffix == ".pdf":
                if not pdftotext:
                    continue
                text = subprocess.run(
                    [pdftotext, "-q", "-enc", "UTF-8", "-f", "1", "-l", str(needed), str(source), "-"],
                    capture_output=True, check=True).stdout.decode("utf-8", errors="replace")
                pages = [" ".join(page.split()) for page in text.split("\f")]
            else:
                pages = [" ".join(source.read_text(encoding="utf-8", errors="replace").split())]
            checked += 1
            with self.subTest(file=entry["file"]):
                for label, quote, page in (
                        [("editionPrinted", printed["text"], printed["page"])] if printed else []) + [
                        ("supersedes", item["quote"], item["page"]) for item in supersedes]:
                    self.assertLessEqual(page, len(pages), f"{label}: no page {page}")
                    self.assertIn(quote, pages[page - 1], f"{label}: not on page {page}")
                if number:
                    self.assertIn(squash(number), squash(" ".join(pages[:10])),
                                  "pubNumber is not printed in the first 10 pages")
        if not checked:
            self.skipTest("kit documents or pdftotext are not on this machine; quotes not checked")

    def test_schema_rejects_bad_register_fields(self):
        schema = json.loads((HERE / "sources.schema.json").read_text(encoding="utf-8"))
        good = KitTest.entry("manual.txt", b"data")
        good.update({
            "pubNumber": "TB FAKE 1",
            "editionPrinted": {"text": "1 January 2026", "page": 1},
            "supersedes": [{"quote": "This bulletin supersedes TB FAKE 1, dated 1 January 2000.", "page": 1}],
            "audience": "lay",
            "subjects": [{"area": "first-aid", "class": 2,
                          "outdated": {"evidence": "Fictitious evidence for the test only.", "cards": ["fake-card"]}}],
        })
        validate_schema(good, schema["$defs"]["entry"], schema)
        for field, bad in [
                ("subjects", [{"area": "first-aid", "class": 4}]),
                ("subjects", [{"area": "not-a-subject", "class": 1}]),
                ("subjects", [{"area": "first-aid", "class": 1, "outdated": {}}]),
                ("subjects", []),
                ("supersedes", [{"quote": "An earlier edition exists.", "page": 1}]),
                ("editionPrinted", {"text": "1 January 2026"}),
                ("audience", "everyone"),
        ]:
            with self.subTest(field=field, bad=bad):
                with self.assertRaises(AssertionError):
                    validate_schema(dict(good, **{field: bad}), schema["$defs"]["entry"], schema)


class KitTest(unittest.TestCase):
    def setUp(self):
        scratch = (HERE / "out").resolve()
        self.assertTrue(scratch.is_relative_to(HERE))
        scratch.mkdir(exist_ok=True)
        temporary = tempfile.TemporaryDirectory(prefix="kit-test-", dir=scratch)
        self.addCleanup(temporary.cleanup)
        self.stage = Path(temporary.name)

    @staticmethod
    def entry(file, content, origin="owner-download"):
        return {
            "id": "fake-entry",
            "file": file,
            "title": "Fictitious test document",
            "publisher": "Fictitious test publisher",
            "edition": "2026-01-01",
            "origin": origin,
            "url": "https://docs.example.test/fake" if origin == "url" else None,
            "sha256": hashlib.sha256(content).hexdigest(),
            "licence": "Fake licence for test only",
            "tier": "reference" if file.startswith("reference/") else "own",
            "flags": [],
        }

    def test_verify_checks_hashes_and_reports_every_file_class(self):
        tree = self.stage / "input"
        (tree / "reference").mkdir(parents=True)
        (tree / "reference" / "changed.txt").write_bytes(b"document!")
        (tree / "known.txt").write_bytes(b"known")
        (tree / "unknown.txt").write_bytes(b"new")
        (tree / "unverified.txt").write_bytes(b"without expected hash")
        entries = {
            "changed": self.entry("reference/changed.txt", b"document?"),
            "missing": self.entry("missing.txt", b"gone"),
            "known": self.entry("known.txt", b"known"),
            "unverified": dict(self.entry("unverified.txt", b""), sha256=None),
        }
        log = io.StringIO()
        with redirect_stdout(log):
            self.assertEqual(kit.verify(entries, tree), 1)
        self.assertIn("MISSING missing.txt", log.getvalue())
        self.assertIn("MISMATCH reference/changed.txt", log.getvalue())
        self.assertIn("UNKNOWN unknown.txt", log.getvalue())
        self.assertIn("UNVERIFIED unverified.txt", log.getvalue())
        self.assertIn("1 verified, 1 mismatched", log.getvalue())
        (tree / "reference" / "changed.txt").write_bytes(b"document?")
        (tree / "missing.txt").write_bytes(b"gone")
        (tree / "unknown.txt").unlink()
        (tree / "unverified.txt").unlink()
        del entries["unverified"]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(kit.verify(entries, tree), 0)

    def test_fetch_refuses_non_url_and_occupied_output_without_network(self):
        out = self.stage / "fetch"
        non_url = self.entry("manual.txt", b"data")
        url_entry = self.entry("manual.txt", b"data", origin="url")
        with patch.object(kit, "build_opener", side_effect=AssertionError("unexpected network use")):
            with self.assertRaisesRegex(kit.KitError, "origin: url"):
                kit.fetch([non_url], out)
            self.assertFalse(out.exists())
            out.mkdir()
            original = out / "manual.txt"
            original.write_bytes(b"keep this file")
            with self.assertRaisesRegex(kit.KitError, "new or empty"):
                kit.fetch([url_entry], out)
            self.assertEqual(original.read_bytes(), b"keep this file")

    def test_fetch_verifies_before_output_and_reports_unpinned_hash(self):
        class Response(io.BytesIO):
            def geturl(self):
                return "https://docs.example.test/fake"

        entry = self.entry("reference/manual.txt", b"correct", origin="url")
        out = self.stage / "fetch"
        with patch.object(kit, "build_opener") as opening:
            opener = opening.return_value
            opener.open.return_value = Response(b"wrong")
            with self.assertRaisesRegex(kit.KitError, "SHA-256 mismatch"):
                kit.fetch([entry], out)
            self.assertFalse((out / "reference" / "manual.txt").exists())
            other = self.stage / "verified"
            opener.open.return_value = Response(b"correct")
            log = io.StringIO()
            with redirect_stdout(log):
                kit.fetch([entry], other)
            self.assertIn("(verified)", log.getvalue())
            self.assertEqual((other / "reference" / "manual.txt").read_bytes(), b"correct")
            opener.open.return_value = Response(b"new data")
            other = self.stage / "unpinned"
            log = io.StringIO()
            with redirect_stdout(log):
                kit.fetch([dict(entry, sha256=None)], other)
            self.assertIn(hashlib.sha256(b"new data").hexdigest(), log.getvalue())
            self.assertIn("no expected SHA-256", log.getvalue())

    def test_redirect_handler_refuses_other_hosts_without_network(self):
        redirect = kit.SameHostRedirect()
        original = Request("https://docs.example.test/source")
        request = redirect.redirect_request(original, None, 302, "found", {}, "https://docs.example.test/asset")
        self.assertEqual(request.full_url, "https://docs.example.test/asset")
        for destination in ["https://elsewhere.example.test/asset", "http://docs.example.test/asset",
                            "https://docs.example.test:8443/asset"]:
            with self.subTest(destination=destination):
                with self.assertRaises(kit.KitError):
                    redirect.redirect_request(original, None, 302, "found", {}, destination)

    def test_trim_keeps_exact_requested_pages_and_writes_provenance(self):
        pypdf = kit.pypdf_module()
        root = self.stage / "kit"
        root.mkdir()
        source = root / "manual.pdf"
        writer = pypdf.PdfWriter()
        for width in [101, 102, 103, 104, 105, 106]:
            writer.add_blank_page(width=width, height=200)
        with source.open("wb") as handle:
            writer.write(handle)
        original = source.read_bytes()
        entry = self.entry("manual.pdf", original)
        entry["trim"] = {
            "output": "manual-trimmed.pdf",
            "ranges": [
                {"pdfStart": 2, "pdfEnd": 3, "printed": "ii–iii"},
                {"pdfStart": 6, "pdfEnd": 6, "printed": "5"},
            ],
        }
        out = self.stage / "trim"
        with redirect_stdout(io.StringIO()):
            kit.trim(entry, root, out)
        with (out / "manual-trimmed.pdf").open("rb") as handle:
            reader = pypdf.PdfReader(handle)
            self.assertEqual([page.mediabox.width for page in reader.pages], [102, 103, 106])
        self.assertEqual(source.read_bytes(), original)
        provenance = (out / "manual-trimmed.provenance.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(provenance, [
            f"PDF pages 2–3 of manual.pdf (printed ii–iii), SHA-256 {entry['sha256']}",
            f"PDF pages 6–6 of manual.pdf (printed 5), SHA-256 {entry['sha256']}",
        ])
        with self.assertRaisesRegex(kit.KitError, "already exists"):
            kit.trim(entry, root, out)
        with self.assertRaisesRegex(kit.KitError, "original SHA-256 mismatch"):
            kit.trim(dict(entry, sha256="0" * 64), root, self.stage / "bad-trim")
        self.assertFalse((self.stage / "bad-trim").exists())


if __name__ == "__main__":
    unittest.main()
