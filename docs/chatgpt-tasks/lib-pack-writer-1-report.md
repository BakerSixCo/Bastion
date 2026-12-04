# lib-pack-writer-1

`tools/library/pack.py` writes one UTF-8 JSONL file per PDF under the build generation, keyed by the PDF SHA-256. It preserves v0 page labels, boxes and section order. Each section gets its title, printed edition, heading path, assigned overlap label and link IDs. The manifest records document name, PDF SHA-256, pack SHA-256, section count, bytes and the parser versions used for headings, tables and boxes.

The writer resumes by document and verifies checkpoint file hashes. It publishes the manifest atomically after all documents finish. A new set of inputs uses a separate generation. The writer rejects a preview overlap map, an unaccepted section tree, a changed PDF or a mismatched section file.

## Handoff

The `--tree` index is JSON with `schemaVersion: 0`, `accepted: true` and a `documents` array. Each entry has `doc`, `sha256`, `file` relative to the index, `sections_sha256` and `parser_versions` with `headings`, `tables` and `boxes`. The input JSONL records must match the v0 positions and identity that the production overlap map used. Use the phone plan matching that complete tree and map.

`queue: python -I -B tools/library/pack.py --kit tools/kit --tree tools/library/out/accepted-tree/manifest.json --overlap tools/library/out/overlap.json --register tools/kit/sources.json --out tools/library/out/pack`

Four tests passed on three fixture PDFs covering prose, a table and a warning. They check round-trip fields, resume, corrupt-output repair, preview rejection, and changed PDF bytes. The production tree still misses the heading gate, and the production overlap map is pending. The current phone plan listed 1,879 distinct PDFs at this checkpoint. The full size and passage count remain unmeasured. Nothing was sent to a phone.
