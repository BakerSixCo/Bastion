"""Write a resumable v0 offline library pack from accepted section files."""
from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import closing
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import sqlite3
import sys
import tempfile


KINDS = {"prose", "table", "list", "warning"}
LABELS = {"see-also", "current", "older-guidance", "only-source", "historic"}
ROLES = {"headings", "tables", "boxes"}
SHA = re.compile(r"[0-9a-f]{64}\Z")


def file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def json_bytes(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("ascii")


def section_id(section):
    # Same identity as overlap.py. Header and display labels are added after lookup.
    fields = ("doc", "sha256", "pages", "path", "kind", "text", "boxes")
    return hashlib.sha256(json_bytes({name: section[name] for name in fields})).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def contained(parent, name):
    relative = PurePosixPath(name)
    if (relative.is_absolute() or not relative.parts or relative.as_posix() != name
            or ":" in name or "\\" in name or ".." in relative.parts):
        raise ValueError(f"unsafe relative file path: {name!r}")
    return (parent / relative).resolve().relative_to(parent.resolve())


def replace_file(path, write):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            write(tmp)
        except BaseException:
            tmp.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def checked_sections(path, doc, digest, entry, labels, groups, related):
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            where = f"{doc} section {number}"
            if row["doc"] != doc or row["sha256"] != digest or row["kind"] not in KINDS:
                raise ValueError(f"{where}: wrong source identity or kind")
            pages = row["pages"]
            if (not pages or pages != sorted(set(pages)) or
                    any(type(n) is not int or n < 1 for n in pages)):
                raise ValueError(f"{where}: invalid file pages")
            if (len(row["printed"]) != len(pages) or
                    any(label is not None and not isinstance(label,str) for label in row["printed"])):
                raise ValueError(f"{where}: invalid printed page labels")
            if type(row["ocr"]) is not bool or not row["text"].strip():
                raise ValueError(f"{where}: missing text or OCR provenance")
            if any(not isinstance(title,str) or not title.strip() for title in row["path"]):
                raise ValueError(f"{where}: invalid heading path")
            for box in row["boxes"]:
                if (len(box) != 5 or box[0] not in pages or
                        any(type(n) not in (int,float) or not math.isfinite(n) for n in box) or
                        not (box[1] < box[3] and box[4] < box[2])):
                    raise ValueError(f"{where}: invalid bottom-left PDF coordinates")
            if row["kind"] == "table":
                cells = row.get("cells",[])
                if (not cells or not cells[0] or not all(len(r) == len(cells[0]) for r in cells)
                        or any(not isinstance(c,str) for r in cells for c in r)):
                    raise ValueError(f"{where}: missing rectangular table cells")
            key = section_id(row)
            status = labels.get(key, {})
            if (status.get("doc") != doc or status.get("sha256") != digest
                    or status.get("label") not in LABELS):
                raise ValueError(f"{where}: no matching accepted overlap label")
            edition = entry.get("editionPrinted", {}).get("text") or entry.get("edition") or ""
            header = "\n".join([part for part in (entry["title"], edition, " / ".join(row["path"])) if part])
            yield dict(row, id=key, header=header, label=status["label"],
                       title=entry["title"], edition=edition, audience=entry.get("audience"),
                       overlap_group=groups.get(key), see_also=sorted(related.get(key, ())))


def by_digest(register):
    entries = defaultdict(list)
    for entry in register["entries"]:
        entries[entry["sha256"]].append(entry)
    return entries


def source_entry(entries, name, sha256):
    matching = entries[sha256]
    same_name = [row for row in matching if Path(row["file"]).name == Path(name).name]
    candidates = same_name or matching
    if len(candidates) != 1 or not candidates[0].get("title"):
        raise ValueError(f"{name}: source register has no unique entry for {sha256}")
    return candidates[0]


def accepted_inputs(tree, labels):
    """Reject anything but an accepted v0 section tree and a full (not preview) overlap map."""
    if tree.get("accepted") is not True or tree.get("schemaVersion") != 0:
        raise ValueError("section tree must be an accepted v0 export")
    if labels.get("mode") != "map" or labels.get("preview") is not False:
        raise ValueError("expected a full overlap map")


def overlap_relations(labels):
    """Overlap group per section id, and the see-also neighbours of each section id."""
    groups = {key:group["id"] for group in labels["groups"] for key in group["sections"]}
    related = defaultdict(set)
    for edge in labels["links"]:
        related[edge["a"]].add(edge["b"])
        related[edge["b"]].add(edge["a"])
    return groups, related


def section_file(tree_file, data):
    """The accepted per-PDF section file of one tree entry, checked against its recorded digest."""
    versions = data["parser_versions"]
    if not ROLES <= versions.keys() or not all(isinstance(v,str) and v.strip() for v in versions.values()):
        raise ValueError(f"{data['doc']}: missing headings, tables or boxes parser versions")
    tree_path = tree_file.parent / contained(tree_file.parent,data["file"])
    if file_digest(tree_path) != data["sections_sha256"]:
        raise ValueError(f"{data['doc']}: accepted section file digest mismatch")
    return tree_path, versions


def build(args):
    plan_file = args.plan or args.kit / "phone-plan.json"
    plan = read_json(plan_file)
    tree = read_json(args.tree)
    labels = read_json(args.overlap)
    accepted_inputs(tree, labels)
    sources = by_digest(read_json(args.register))
    groups, related = overlap_relations(labels)
    chosen = [r for r in plan["items"] if r["phone"].startswith("docs/")
              and r["phone"].lower().endswith(".pdf")]
    if not chosen or len({row["sha256"] for row in chosen}) != len(chosen):
        raise ValueError("expected one unique PDF digest per phone document")
    if any(not SHA.fullmatch(row["sha256"]) for row in chosen):
        raise ValueError("invalid phone plan digest")
    identities = {(row["phone"],row["sha256"]) for row in chosen}
    input_index = {(row["doc"],row["sha256"]):row for row in tree["documents"]}
    if set(input_index) != identities or len(input_index) != len(tree["documents"]):
        raise ValueError("accepted tree does not match the phone-plan PDF identities")

    fingerprints = {name:file_digest(path) for name,path in
                    (("plan",plan_file),("tree",args.tree),("overlap",args.overlap),
                     ("register",args.register))}
    generation = hashlib.sha256(json_bytes({"format":0,"writer":1,**fingerprints})).hexdigest()
    out = args.out / "generations" / generation
    out.mkdir(parents=True, exist_ok=True)
    records = []
    with closing(sqlite3.connect(out / ".resume.sqlite3")) as checkpoint:
        checkpoint.execute("CREATE TABLE IF NOT EXISTS completed "
                           "(sha256 TEXT PRIMARY KEY, row_json TEXT NOT NULL)")
        for item in sorted(chosen, key=lambda row:row["phone"]):
            name, sha256 = item["phone"],item["sha256"]
            source = args.kit / contained(args.kit,item["pc"])
            if file_digest(source) != sha256:
                raise ValueError(f"{name}: source PDF hash differs from the phone plan")
            data = input_index[name,sha256]
            tree_path, versions = section_file(args.tree, data)
            target = out / (sha256 + ".jsonl")
            found = checkpoint.execute("SELECT row_json FROM completed WHERE sha256=?", (sha256,)).fetchone()
            if found and target.is_file():
                row = json.loads(found[0])
                if file_digest(target) == row["pack_sha256"]:
                    records.append(row)
                    print(f"SKIP {name}",flush=True)
                    continue
            entry = source_entry(sources,name,sha256)
            count = 0

            def write(stream):
                nonlocal count
                for row in checked_sections(tree_path,name,sha256,entry,labels["sections"],groups,related):
                    stream.write(json_bytes(row)+b"\n")
                    count += 1

            replace_file(target,write)
            row = {
                "doc":name, "sha256":sha256, "path":target.relative_to(args.out).as_posix(),
                "section_count":count, "bytes":target.stat().st_size, "pack_sha256":file_digest(target),
                "parser_versions":versions,
            }
            checkpoint.execute("INSERT OR REPLACE INTO completed VALUES (?,?)", (sha256,json.dumps(row)))
            checkpoint.commit()
            records.append(row)
            print(f"OK {name} ({count} sections)",flush=True)

    manifest = {"schemaVersion":0,"generation":generation,"inputs":fingerprints,"documents":records,
                "section_count":sum(x["section_count"] for x in records),
                "bytes":sum(x["bytes"] for x in records)}
    replace_file(args.out/"manifest.json",lambda stream:stream.write(json_bytes(manifest)+b"\n"))
    print(f"{len(records)} PDF files, {manifest['section_count']} sections, {manifest['bytes']} bytes.")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit",type=Path,required=True)
    parser.add_argument("--plan",type=Path)
    parser.add_argument("--tree",type=Path,required=True,help="index of the accepted per-PDF section JSONL files")
    parser.add_argument("--overlap",type=Path,required=True)
    parser.add_argument("--register",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    try:
        build(args)
    except (OSError,TypeError,ValueError,KeyError,sqlite3.Error) as error:
        print(f"Library pack: {error}",file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
