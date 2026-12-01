"""Tests for bmap_to_mbtiles (run: python -I -m unittest discover -s tools/map-convert). Synthetic packs only."""

import json
import os
import sqlite3
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmap_to_mbtiles as conv  # noqa: E402


def make_pack(path, entries, meta=None):
    meta = meta or {"format": 2, "name": "test-pack", "bbox": [-115.1, 44.06, -114.85, 44.24], "built": "2026-12-01",
                    "credits": "Map: USGS.", "elev": {"zoom": 13, "ext": "png", "encoding": "terrarium"}}
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("pack.json", json.dumps(meta))
        for name, data in entries.items():
            z.writestr(name, data)


class ConvertTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self, path, sql):
        db = sqlite3.connect(path)
        try:
            return db.execute(sql).fetchall()
        finally:
            db.close()

    def test_tiles_flip_to_tms_rows_and_keep_their_bytes(self):
        pack = os.path.join(self.dir, "p.bmap")
        make_pack(pack, {
            "topo\\10\\184\\371.jpg": b"jpeg-a",        # Windows separators, as packs built on the PC are
            "topo/11/368/742.jpg": b"jpeg-b",
            "elev\\13\\1476\\2971.png": b"png-e",
            "layers/roads/9/1.bin": b"not a tile",
        })
        out = conv.convert(pack, os.path.join(self.dir, "out"))
        self.assertEqual(["topo", "elev"], [r["kind"] for r in out])
        topo = out[0]["file"]
        got = dict(((z, x, row), bytes(d)) for z, x, row, d in
                   self.rows(topo, "SELECT zoom_level, tile_column, tile_row, tile_data FROM tiles"))
        self.assertEqual(b"jpeg-a", got[(10, 184, (1 << 10) - 1 - 371)])
        self.assertEqual(b"jpeg-b", got[(11, 368, (1 << 11) - 1 - 742)])
        meta = dict(self.rows(topo, "SELECT name, value FROM metadata"))
        self.assertEqual("jpg", meta["format"])
        self.assertEqual("10", meta["minzoom"])
        self.assertEqual("11", meta["maxzoom"])
        self.assertEqual("-115.1,44.06,-114.85,44.24", meta["bounds"])
        self.assertEqual("baselayer", meta["type"])
        self.assertEqual("Map: USGS.", meta["attribution"])
        elev = dict(self.rows(out[1]["file"], "SELECT name, value FROM metadata"))
        self.assertEqual("terrarium", elev["encoding"])
        self.assertEqual("overlay", elev["type"])
        self.assertEqual(1, out[1]["tiles"])

    def test_refuses_to_overwrite_and_leaves_no_partial_file(self):
        pack = os.path.join(self.dir, "p.bmap")
        make_pack(pack, {"land/9/92/185.png": b"x"})
        out_dir = os.path.join(self.dir, "out")
        conv.convert(pack, out_dir)
        with self.assertRaises(conv.PackError):
            conv.convert(pack, out_dir)
        conv.convert(pack, out_dir, overwrite=True)
        self.assertEqual(["test-pack.land.mbtiles"], sorted(os.listdir(out_dir)))

    def test_bad_packs_fail_plainly(self):
        no_json = os.path.join(self.dir, "a.bmap")
        with zipfile.ZipFile(no_json, "w") as z:
            z.writestr("topo/9/1/1.jpg", b"x")
        with self.assertRaises(conv.PackError):
            conv.convert(no_json, self.dir)
        off_grid = os.path.join(self.dir, "b.bmap")
        make_pack(off_grid, {"topo/2/9/0.jpg": b"x"})  # x = 9 does not exist at zoom 2
        with self.assertRaises(conv.PackError):
            conv.convert(off_grid, os.path.join(self.dir, "b"))
        mixed = os.path.join(self.dir, "c.bmap")
        make_pack(mixed, {"topo/9/1/1.jpg": b"x", "topo/9/1/2.png": b"y"})
        with self.assertRaises(conv.PackError):
            conv.convert(mixed, os.path.join(self.dir, "c"))
        empty = os.path.join(self.dir, "d.bmap")
        make_pack(empty, {})
        with self.assertRaises(conv.PackError):
            conv.convert(empty, os.path.join(self.dir, "d"))


if __name__ == "__main__":
    unittest.main()
