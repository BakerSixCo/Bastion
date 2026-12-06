# Lane board

Generated from `docs/chatgpt-tasks/tasks/` by `python -I tools/chatgpt/tasks.py board`: do not edit. Each lane runs its
open tasks top to bottom; `checkin.py` prints the lane's list with live progress and its NEXT task.

**Now:** **Slow down (owner 12-05: Claude has 17% of its week left until Monday 12-07, and every lane commit needs a Claude review).** After the 5-hour reset only Lanes A and D run: each finishes the open tasks on its list and then runs `idle_wait.py`. Lanes B and C stay off until Monday. A's later tasks (page view, one message, GPS off, wipe, hardening) are parked until then. Needed first (owner 12-04): anything that can put a wrong card, a security hole or a privacy leak on the phone; then what lets cards ship (current sources); then the library rebuild's critical path. ChatGPT has 32% of its week until Thu 12-10 00:38. Work in order, nothing outside your list, the tests each task needs and no extra exploration. If the limit stops you mid-task, commit what you have as WIP with a one-line report.

## Lane A

- Parked: [gps-off-1](tasks/gps-off-1.md)
- Parked: [harden-1](tasks/harden-1.md)
- Parked: [one-message-1](tasks/one-message-1.md)
- Parked: [page-view-1](tasks/page-view-1.md)
- Parked: [wipe-2](tasks/wipe-2.md)

## Lane B

- Parked: [lib-overlap-5](tasks/lib-overlap-5.md)
- Parked: [library-coverage-map-1](tasks/library-coverage-map-1.md)

## Lane C

- Parked: [lib-headings-4-fix](tasks/lib-headings-4-fix.md)
- Parked: [redbook-extract-1](tasks/redbook-extract-1.md)

## Lane D

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [checklist-v3-1: severity-graded checklist, located scoring, blind control labels (owner 12-06: "Yes, do it")](tasks/checklist-v3-1.md) | ready | `chatgpt/checklist-v3-1` |
| 2 | [hazard-register-1: a hazard register for every card (ISO 14971 / FMEA; owner 12-06 "Adopt all")](tasks/hazard-register-1.md) | ready | `chatgpt/hazard-register-1` |
| 3 | [natural-defects-1: measure real draft defects, not only planted ones (owner 12-06 "Adopt all")](tasks/natural-defects-1.md) | ready | `chatgpt/natural-defects-1` |

- Blocked: [lib-medical-labels-1](tasks/lib-medical-labels-1.md): needs converted sections and overlap labels on them (the Docling run, about 56 h left)

Done: 17 task files (status `done`).
