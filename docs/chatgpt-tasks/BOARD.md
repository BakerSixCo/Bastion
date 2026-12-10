# Lane board

Generated from `docs/chatgpt-tasks/tasks/` by `python -I tools/chatgpt/tasks.py board`: do not edit. Each lane runs its
open tasks top to bottom; `checkin.py` prints the lane's list with live progress and its NEXT task.

**Now:** **ChatGPT reset Thu 12-10; the lanes are back (owner 12-10: "Chat got should be ready to rock"), run headless by Claude through the Codex CLI (`tools/chatgpt/lane_run.py`; owner: "I want to work through you and you interact with our models").** The source-card pipeline Claude took on 12-07 is built and blessed. Guides (official pages, word for word) replaced Ask and the chat model is out of release builds (owner 12-07); Guides search is Claude's work (guide-challenge-5 runs now), so no lane touches `guide/` or `tools/knowledge/source-pilot/`. Open work, in order: Lane A (phone code) runs `one-message-1`, `gps-off-1`, `harden-1`, `wipe-2`; Lane B (library data) runs `lib-overlap-5`, then `library-coverage-map-1`; Lane C runs `redbook-extract-1-fix` (Docling in place of markdownify). Lane D has no open work: `lib-medical-labels-1` waits on section records, and the written-card gate tasks stay parked (no medical text of ours ships, build-sheet decision 22). Lane E stays decommissioned.

## Lane A

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [one-message-1: enforce one whole message per radio answer in code (Claude 11-30)](tasks/one-message-1.md) | ready | `chatgpt/one-message-1` |
| 2 | [gps-off-1: say plainly when Location is off (found on the Galaxy S24+, Claude 11-30)](tasks/gps-off-1.md) | ready | `chatgpt/gps-off-1` |
| 3 | [harden-1: phone hardening that needs no owner decision (design audit items 6, 15, Claude 11-30)](tasks/harden-1.md) | ready | `chatgpt/harden-1` |
| 4 | [wipe-2: a wipe that really erases (owner decision 11-30)](tasks/wipe-2.md) | ready | `chatgpt/wipe-2` |

## Lane B

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [lib-overlap-5: register labels that misname their files, and undated peers dropped silently (review of `lib-overlap-4`, 12-05)](tasks/lib-overlap-5.md) | ready | `chatgpt/lib-overlap-5` |
| 2 | [library-coverage-map-1: what the kit already covers of the library goal (Claude 12-05)](tasks/library-coverage-map-1.md) | ready | `chatgpt/library-coverage-map-1` |

## Lane C

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [redbook-extract-1-fix: convert with Docling, from the reader tree (review of `redbook-extract-1`, Claude 12-10)](tasks/redbook-extract-1-fix.md) | fix | `chatgpt/redbook-extract-1-wip` |

- Parked: [lib-headings-4-fix](tasks/lib-headings-4-fix.md)

## Lane D

- Blocked: [lib-medical-labels-1](tasks/lib-medical-labels-1.md): needs section records from Docling (the conversion finished; Claude's heading work on claude/lib-headings-5 is at 80 of 156 tuning files) and overlap labels on them
- Parked: [checklist-v3-1](tasks/checklist-v3-1.md)
- Parked: [hazard-register-1](tasks/hazard-register-1.md)
- Parked: [natural-defects-1](tasks/natural-defects-1.md)

Done: 24 task files (status `done`).
