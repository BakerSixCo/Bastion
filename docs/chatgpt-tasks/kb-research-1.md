# kb-research-1: what BASTION's knowledge base should hold, and the latest free government source for each

Owner 2026-12-02: wipe the knowledge base and start fresh from the latest free government sources, encyclopedia-type
first; research what BASTION needs from a backpacking trip to rebuilding after nuclear war or an extinction-level
event; "toss it at ChatGPT too and compare results". Another frontier model is doing the same research
independently; Claude compares and merges.

**The full brief is `docs/kb-research/BRIEF.md`. Read it first; it is the spec.**

- Branch `chatgpt/kb-research-1` from `origin/claude/hello-e9r4rq`.
- Write `docs/kb-research/chatgpt/knowledge-map.md` and `docs/kb-research/chatgpt/sources.json`, and the usual
  report `docs/chatgpt-tasks/kb-research-1-report.md` (what you did, counts, what you could not verify).
- **Network exception for this task only:** read-only web lookups on government and issuer sites to verify the
  latest editions and URLs. Download nothing larger than 5 MB, install nothing. If you cannot browse, still do the
  work, mark every source `verified: false`, and say so in the report.
- Do not read anything under `docs/kb-research/` except `BRIEF.md` and your own folder: the comparison must stay
  independent.
- Python only for any checking script; never Gradle, `adb` or the emulator; no app code; nothing under `tools/kit/`.
- Commit on your branch; never push or merge (as always, Claude reviews).
