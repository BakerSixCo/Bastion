"""Convert a BASTION map pack (.bmap) into MBTiles files for MapLibre Native (gap plan 2.3, 2026-12-01).

One MBTiles file per raster kind in the pack: topo, sat, land, elev (Terrarium-encoded elevation). Line and area
layers, the road graph and pack.json are not converted (the plan keeps them as they are for the spike).

Standard method: MBTiles 1.3 (https://github.com/mapbox/mbtiles-spec/blob/master/1.3/spec.md), SQLite, rows in TMS
order (tile_row = 2^z - 1 - y). Python standard library only (zipfile + sqlite3), no download, no network.

The pack is read entry by entry, never loaded whole (packs can be larger than memory).

Usage:  python -I tools/map-convert/bmap_to_mbtiles.py <pack.bmap> <output-folder> [--overwrite]
Prints one line per file written: kind, tiles, zoom range, bytes, SHA-256 of the file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import zipfile

KINDS = ("topo", "sat", "land", "elev")
# kind/z/x/y.ext, with either separator (packs built on Windows use backslashes).
ENTRY = re.compile(r"^(topo|sat|land|elev)[\\/](\d{1,2})[\\/](\d+)[\\/](\d+)\.(png|jpg|jpeg|webp)$")
FORMATS = {"jpg": "jpg", "jpeg": "jpg", "png": "png", "webp": "webp"}


class PackError(Exception):
    pass


def read_pack_json(zf: zipfile.ZipFile) -> dict:
    try:
        with zf.open("pack.json") as f:
            meta = json.load(f)
    except KeyError as e:
        raise PackError("pack.json is missing: not a BASTION map pack") from e
    if not isinstance(meta, dict) or "name" not in meta:
        raise PackError("pack.json has no name")
    return meta


def tiles_by_kind(zf: zipfile.ZipFile) -> dict[str, list[tuple[int, int, int, str, zipfile.ZipInfo]]]:
    found: dict[str, list] = {}
    for info in zf.infolist():
        m = ENTRY.match(info.filename)
        if not m:
            continue
        kind, z, x, y, ext = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5).lower()
        n = 1 << z
        if not (0 <= x < n and 0 <= y < n):
            raise PackError(f"{info.filename}: tile outside zoom {z}")
        found.setdefault(kind, []).append((z, x, y, ext, info))
    for kind in found:
        found[kind].sort(key=lambda t: (t[0], t[1], t[2]))
    return found


def metadata_for(kind: str, pack: dict, tiles: list) -> dict[str, str]:
    exts = {FORMATS[t[3]] for t in tiles}
    if len(exts) != 1:
        raise PackError(f"{kind}: mixed tile formats {sorted(exts)}")
    zooms = [t[0] for t in tiles]
    west, south, east, north = (pack.get("bbox") or [None] * 4)[:4]
    meta = {
        "name": f"{pack['name']} {kind}",
        "format": exts.pop(),
        "minzoom": str(min(zooms)),
        "maxzoom": str(max(zooms)),
        "type": "overlay" if kind in ("land", "elev") else "baselayer",
        "version": "1.3",
        "description": f"BASTION pack {pack['name']} ({kind}), built {pack.get('built', 'unknown')}",
        "attribution": str(pack.get("credits", "")),
        "bastion_pack": str(pack["name"]),
        "bastion_kind": kind,
    }
    if None not in (west, south, east, north):
        meta["bounds"] = f"{west},{south},{east},{north}"
        meta["center"] = f"{(west + east) / 2},{(south + north) / 2},{max(zooms)}"
    if kind == "elev":
        # Not part of MBTiles 1.3: MapLibre takes the encoding from the style JSON. Kept so the file says what it is.
        meta["encoding"] = str((pack.get("elev") or {}).get("encoding", "terrarium"))
    return meta


def write_mbtiles(zf: zipfile.ZipFile, path: str, meta: dict[str, str], tiles: list) -> None:
    tmp = path + ".part"
    if os.path.exists(tmp):
        os.remove(tmp)
    db = sqlite3.connect(tmp)
    try:
        db.execute("PRAGMA journal_mode=OFF")
        db.execute("PRAGMA synchronous=OFF")
        db.execute("CREATE TABLE metadata (name TEXT, value TEXT)")
        db.execute("CREATE TABLE tiles (zoom_level INTEGER, tile_column INTEGER, tile_row INTEGER, tile_data BLOB)")
        db.executemany("INSERT INTO metadata VALUES (?, ?)", sorted(meta.items()))
        with db:
            for z, x, y, _ext, info in tiles:
                with zf.open(info) as f:
                    data = f.read()  # one tile at a time
                db.execute("INSERT INTO tiles VALUES (?, ?, ?, ?)", (z, x, (1 << z) - 1 - y, sqlite3.Binary(data)))
        db.execute("CREATE UNIQUE INDEX tile_index ON tiles (zoom_level, tile_column, tile_row)")
        db.commit()
        n = db.execute("SELECT COUNT(*) FROM tiles").fetchone()[0]
        if n != len(tiles):
            raise PackError(f"{path}: wrote {n} tiles, expected {len(tiles)}")
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise PackError(f"{path}: SQLite integrity check failed")
    finally:
        db.close()
    os.replace(tmp, path)


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def convert(bmap: str, out_dir: str, overwrite: bool = False) -> list[dict]:
    os.makedirs(out_dir, exist_ok=True)
    results = []
    with zipfile.ZipFile(bmap) as zf:
        pack = read_pack_json(zf)
        found = tiles_by_kind(zf)
        if not found:
            raise PackError("no raster tiles in this pack")
        base = re.sub(r"[^A-Za-z0-9._-]+", "_", str(pack["name"]))
        for kind in KINDS:
            tiles = found.get(kind)
            if not tiles:
                continue
            path = os.path.join(out_dir, f"{base}.{kind}.mbtiles")
            if os.path.exists(path) and not overwrite:
                raise PackError(f"{path} exists (use --overwrite)")
            meta = metadata_for(kind, pack, tiles)
            write_mbtiles(zf, path, meta, tiles)
            results.append({
                "kind": kind, "file": path, "tiles": len(tiles),
                "minzoom": int(meta["minzoom"]), "maxzoom": int(meta["maxzoom"]),
                "bytes": os.path.getsize(path), "sha256": sha256(path),
            })
    return results


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bmap")
    ap.add_argument("out_dir")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args(argv)
    try:
        for r in convert(a.bmap, a.out_dir, a.overwrite):
            print(f"{r['kind']}\t{r['tiles']} tiles\tz{r['minzoom']}-{r['maxzoom']}\t{r['bytes']} bytes\t{r['sha256']}\t{r['file']}")
    except (PackError, zipfile.BadZipFile) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
