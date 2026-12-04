"""Fixture tests for the v0 library pack."""
from argparse import Namespace
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from pack import build, file_digest, section_id


class PackTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.args = Namespace(kit=root/"kit",plan=None,tree=root/"tree.json",overlap=root/"overlap.json",
                              register=root/"sources.json",out=root/"pack")
        self.args.kit.mkdir()
        planned = []
        documents = []
        sources = []
        labels = {}
        self.sections = []
        for n, kind in enumerate(("prose","table","warning"),1):
            name = f"Fixture {n}.pdf"
            source = self.args.kit / name
            source.write_bytes(b"%PDF-1.7 fixture " + bytes([n]))
            digest = file_digest(source)
            phone = "docs/" + name
            planned.append({"pc":name,"phone":phone,"sha256":digest})
            entry = {"doc":phone,"sha256":digest,"path":["Chapter 1",f"Topic {n}"],
                     "kind":kind,"text":f"Fixture {n} text","pages":[2],"printed":["i"],
                     "boxes":[[2,-2,20,30,4]],"ocr":False}
            if kind == "table":
                entry["cells"] = [["A","B"],["1","2"]]
            self.sections.append(entry)
            section_file = root / (str(n)+".jsonl")
            section_file.write_text(json.dumps(entry)+"\n",encoding="utf-8")
            documents.append(dict(doc=phone,sha256=digest,file=section_file.name,
                                  sections_sha256=file_digest(section_file),
                                  parser_versions={"headings":"h1","tables":"t1","boxes":"b1"}))
            sources.append({"file":name,"title":f"Title {n}","sha256":digest,
                            "editionPrinted":{"text":"2025 edition","page":1},"audience":"lay"})
            label = ("see-also","current","historic")[n-1]
            labels[section_id(entry)] = {"doc":phone,"sha256":digest,"label":label}
        self.jsonify(self.args.kit/"phone-plan.json",{"items":planned})
        self.jsonify(self.args.tree,{"schemaVersion":0,"accepted":True,"documents":documents})
        ids = [section_id(r) for r in self.sections]
        self.jsonify(self.args.overlap,{"mode":"map","preview":False,"sections":labels,
                                      "groups":[{"id":"group-example","sections":ids[:2]}],
                                      "links":[{"a":ids[0],"b":ids[1]}]})
        self.jsonify(self.args.register,{"entries":sources})

    @staticmethod
    def jsonify(path, data):
        path.write_text(json.dumps(data),encoding="utf-8")

    def run_pack(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            manifest = build(self.args)
        return manifest,stdout.getvalue()

    def test_roundtrip_three_documents(self):
        manifest, stdout = self.run_pack()
        self.assertEqual(stdout.count("OK "),3)
        self.assertEqual(manifest["section_count"],3)
        for record, source in zip(manifest["documents"],self.sections,strict=True):
            payload = self.args.out / record["path"]
            self.assertEqual(payload.stem,record["sha256"])
            self.assertEqual(file_digest(payload),record["pack_sha256"])
            section = json.loads(payload.read_text(encoding="utf-8"))
            self.assertEqual(section["boxes"],source["boxes"])
            self.assertEqual(section["pages"],[2])
            self.assertIn("2025 edition",section["header"])
            self.assertEqual(section["kind"],source["kind"])
        self.assertEqual(json.loads((self.args.out/manifest["documents"][0]["path"]).read_text())["overlap_group"],
                         "group-example")

    def test_resume_skip_and_repair_corrupt_file(self):
        manifest, _ = self.run_pack()
        reused, log = self.run_pack()
        self.assertEqual(reused,manifest)
        self.assertEqual(log.count("SKIP "),3)
        target = self.args.out / manifest["documents"][1]["path"]
        target.write_text("incomplete",encoding="utf-8")
        recovered, log = self.run_pack()
        self.assertEqual(recovered,manifest)
        self.assertEqual(log.count("OK "),1)
        self.assertEqual(log.count("SKIP "),2)

    def test_reject_preview_and_leave_published_manifest(self):
        manifest, _ = self.run_pack()
        overlap = json.loads(self.args.overlap.read_text(encoding="utf-8"))
        overlap["preview"] = True
        self.jsonify(self.args.overlap,overlap)
        with self.assertRaisesRegex(ValueError,"full overlap"):
            self.run_pack()
        self.assertEqual(json.loads((self.args.out/"manifest.json").read_text()),manifest)

    def test_reject_source_identity_change_on_resume(self):
        self.run_pack()
        (self.args.kit/"Fixture 2.pdf").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError,"source PDF hash"):
            self.run_pack()


if __name__ == "__main__":
    unittest.main()
