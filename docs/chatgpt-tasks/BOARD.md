# Lane board

Generated from `docs/chatgpt-tasks/tasks/` by `python -I tools/chatgpt/tasks.py board`: do not edit. Each lane runs its
open tasks top to bottom; `checkin.py` prints the lane's list with live progress and its NEXT task.

**Now:** **Redirect (owner 2026-12-06): BASTION stops writing its own cards.** Cards become source cards: whole, unchanged sections of current official publications (`docs/source-cards-design.md`, build-sheet decision 17). The written-card gate work (reviewer trials, checklists, hazard registers) is parked, and round three stays sealed. Lane D builds `source-cards-1`; Lane A finishes `page-view-1`, the original-page view every source card opens. **Owner 12-06 "Proceed":** the prep list in `docs/kb-research/source-cards-trinity/consensus.md` is queued. From Monday 12-07, Lane B runs `lay-sources-1` then `source-questions-1`, Lane C runs `html-tree-1`, and Lane A runs `source-list-phone-1` after `page-view-1`. **ChatGPT has not reset (owner 12-07); its week runs until Thu 12-10 00:38.** Claude has reset. Until Thursday only Lane D (`source-cards-1`) and Lane B (`lay-sources-1`, then `source-questions-1`) run; Lanes A and C are parked and Lane E stays decommissioned. Needed first: anything that can put a wrong card, a security hole or a privacy leak on the phone, then the source-card pilot. Work in order, nothing outside your list, the tests each task needs and no extra exploration. If the limit stops you mid-task, commit what you have as WIP with a one-line report.

## Lane A

- Parked: [gps-off-1](tasks/gps-off-1.md)
- Parked: [harden-1](tasks/harden-1.md)
- Parked: [one-message-1](tasks/one-message-1.md)
- Parked: [page-view-1](tasks/page-view-1.md)
- Parked: [source-list-phone-1](tasks/source-list-phone-1.md)
- Parked: [wipe-2](tasks/wipe-2.md)

## Lane B

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [lay-sources-1: public-facing official sources for the source-card pilot (owner 12-06: "Proceed")](tasks/lay-sources-1.md) | ready | `chatgpt/lay-sources-1` |
| 2 | [source-questions-1: question sets the publishers wrote, plus questions that must get no card (owner 12-06)](tasks/source-questions-1.md) | ready | `chatgpt/source-questions-1` |

- Parked: [lib-overlap-5](tasks/lib-overlap-5.md)
- Parked: [library-coverage-map-1](tasks/library-coverage-map-1.md)

## Lane C

- Parked: [html-tree-1](tasks/html-tree-1.md)
- Parked: [lib-headings-4-fix](tasks/lib-headings-4-fix.md)
- Parked: [redbook-extract-1](tasks/redbook-extract-1.md)

## Lane D

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [source-cards-1: build source cards with code gates, and test the gates on planted defects (owner 12-06)](tasks/source-cards-1.md) | ready | `chatgpt/source-cards-1` |

- Blocked: [lib-medical-labels-1](tasks/lib-medical-labels-1.md): needs converted sections and overlap labels on them (the Docling run, about 56 h left)
- Parked: [checklist-v3-1](tasks/checklist-v3-1.md)
- Parked: [hazard-register-1](tasks/hazard-register-1.md)
- Parked: [natural-defects-1](tasks/natural-defects-1.md)

Done: 17 task files (status `done`).
