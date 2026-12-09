# Snowball English stemmer (vendored, unchanged)

The official Java output of the Snowball project, used by the Guides topic filter (`guide/GuideFilter.kt`) so the
phone stems words exactly as the PC measurement did (`tools/knowledge/source-pilot/guide_v2.py`, Python
`snowballstemmer` 3.0.1, generated from the same Snowball 3.0.1 source).

- Source: https://snowballstem.org/dist/libstemmer_java-3.0.1.tar.gz
- SHA-256 of the tarball: `05b8fbc83835a2b3d023d83107100da04acf942d00ff2cbb72beedfd87bc1862` (downloaded 2026-12-08)
- Files copied without edits: `java/org/tartarus/snowball/{Among,SnowballProgram,SnowballStemmer}.java` and
  `java/org/tartarus/snowball/ext/englishStemmer.java`.
- Licence: BSD 3-clause (`COPYING`), compatible with BASTION's GPL-3.0.

Do not edit these files; to update, replace them from a newer release and regenerate the PC golden file.
