---
id: library-coverage-map-1
lane: B
status: done  # blessed 12-10 (Claude): merged 6fafa540; title/heading evidence only
order: 2
branch: chatgpt/library-coverage-map-1
updated: 2026-12-10 06:10
---

# library-coverage-map-1: what the kit already covers of the library goal (Claude 12-05)

The owner accepted a long-term library goal: `docs/library-goal.md` (40 domains, technology levels 0-8). Before
anything is added, measure what the kit already holds. Python only, read-only on the kit, no network, no downloads.

1. **Inputs:** the domain lists in `docs/library-goal.md`; `tools/kit-manifest.json`; the ZIM files and documents in
   `tools/kit` (names, sizes, metadata; titles or headings where they can be read cheaply); tiers from
   `android/app/src/main/java/com/bastion/terminal/ai/SourceTier.kt`.
2. **Output:** `docs/kb-research/coverage-map/coverage-map-1.json` and a short `.md` summary. For each domain and
   subtopic: the kit items that cover it (with tier), the levels they serve (0-8), and a coverage call (covered /
   thin / missing) with the evidence used. Sizes in GB: what a phone field subset would need and what the full base
   station archive holds.
3. **Gaps:** a list of missing or thin subtopics, ranked by field use (survival, medicine, water, food, power first),
   each with up to two candidate free-to-share sources (publisher, licence as stated, URL) for later review. Download
   nothing.
4. Domain 31: religion is history and reference only; do not list devotional or theology sources as gaps.

Tests: the script reruns to the same JSON (sorted, no timestamps); a unit test for the coverage call on a small fixture.
