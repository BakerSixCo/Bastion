# Lane board

Generated from `docs/chatgpt-tasks/tasks/` by `python -I tools/chatgpt/tasks.py board`: do not edit. Each lane runs its
open tasks top to bottom; `checkin.py` prints the lane's list with live progress and its NEXT task.

**Now:** **Redirect (owner 2026-12-06): BASTION stops writing its own cards.** Cards become source cards: whole, unchanged sections of current official publications (`docs/source-cards-design.md`, build-sheet decision 17). The written-card gate work (reviewer trials, checklists, hazard registers) is parked, and round three stays sealed. Lane D builds `source-cards-1`; Lane A finishes `page-view-1`, the original-page view every source card opens. **Owner 12-06 "Proceed":** the prep list in `docs/kb-research/source-cards-trinity/consensus.md` is queued. From Monday 12-07, Lane B runs `lay-sources-1` then `source-questions-1`, Lane C runs `html-tree-1`, and Lane A runs `source-list-phone-1` after `page-view-1`. **Budget reset (owner 12-07: "Claude has reset").** Lanes A to D run their lists; Lane E stays decommissioned. ChatGPT's week runs until Thu 12-10 00:38. Needed first: anything that can put a wrong card, a security hole or a privacy leak on the phone, then the source-card pilot. Work in order, nothing outside your list, the tests each task needs and no extra exploration. If the limit stops you mid-task, commit what you have as WIP with a one-line report.

## Lane A

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [page-view-1: open the original PDF page with the passage highlighted (library method P4, Claude 12-04)](tasks/page-view-1.md) | ready | `chatgpt/page-view-1` |
| 2 | [source-list-phone-1: Ask shows a list of source cards and the user picks (owner 12-06, trinity 2/3)](tasks/source-list-phone-1.md) | ready | `chatgpt/source-list-phone-1` |

- Parked: [gps-off-1](tasks/gps-off-1.md)
- Parked: [harden-1](tasks/harden-1.md)
- Parked: [one-message-1](tasks/one-message-1.md)
- Parked: [wipe-2](tasks/wipe-2.md)

## Lane B

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [lay-sources-1: public-facing official sources for the source-card pilot (owner 12-06: "Proceed")](tasks/lay-sources-1.md) | ready | `chatgpt/lay-sources-1` |
| 2 | [source-questions-1: question sets the publishers wrote, plus questions that must get no card (owner 12-06)](tasks/source-questions-1.md) | ready | `chatgpt/source-questions-1` |

- Parked: [lib-overlap-5](tasks/lib-overlap-5.md)
- Parked: [library-coverage-map-1](tasks/library-coverage-map-1.md)

## Lane C

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [html-tree-1: publisher HTML into section rows, checked by a second parser (owner 12-06: "Proceed")](tasks/html-tree-1.md) | ready | `chatgpt/html-tree-1` |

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
