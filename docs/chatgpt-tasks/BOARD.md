# Lane board

Generated from `docs/chatgpt-tasks/tasks/` by `python -I tools/chatgpt/tasks.py board`: do not edit. Each lane runs its
open tasks top to bottom; `checkin.py` prints the lane's list with live progress and its NEXT task.

**Now:** Needed first (owner 12-04): anything that can put a wrong card, a security hole or a privacy leak on the phone; then what lets cards ship (current sources); then the library rebuild's critical path. Budget (owner's usage screen 12-05 10:36 on the owner's clock): the 5-hour window is empty until about 3 hours later and 32% of the week is left until Thu 12-10 00:38. This morning's run used 16% in about two hours, so about two full windows remain. After the reset Lanes A, C and D run one window; Lane B stays off (Claude does Lane B's fixes). Work your list in order without pausing between tasks, nothing outside it, the tests each task needs and no extra exploration. If the limit stops you mid-task, commit what you have as WIP with a one-line report.

## Lane A

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [mesh-auth-1-fix-2: actions only for PKI direct messages, and the honest limit back (Claude's second review, 12-05)](tasks/mesh-auth-1-fix-2.md) | fix | `chatgpt/mesh-auth-1` |
| 2 | [radio-model-eval-1: measure the radio fix in model mode (Claude review 12-04 23:00)](tasks/radio-model-eval-1.md) | ready | `chatgpt/radio-model-eval-1` |
| 3 | [ask-route-check-1: the same wrong-card path in Ask (Claude review 12-04 23:00)](tasks/ask-route-check-1.md) | ready | `chatgpt/ask-route-check-1` |
| 4 | [page-view-1: open the original PDF page with the passage highlighted (library method P4, Claude 12-04)](tasks/page-view-1.md) | ready | `chatgpt/page-view-1` |
| 5 | [one-message-1: enforce one whole message per radio answer in code (Claude 11-30)](tasks/one-message-1.md) | ready | `chatgpt/one-message-1` |
| 6 | [gps-off-1: say plainly when Location is off (found on the Galaxy S24+, Claude 11-30)](tasks/gps-off-1.md) | ready | `chatgpt/gps-off-1` |
| 7 | [wipe-2: a wipe that really erases (owner decision 11-30)](tasks/wipe-2.md) | ready | `chatgpt/wipe-2` |
| 8 | [harden-1: phone hardening that needs no owner decision (design audit items 6, 15, Claude 11-30)](tasks/harden-1.md) | ready | `chatgpt/harden-1` |

## Lane B

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [lib-overlap-4: printed dates that are not edition dates (Claude review of `lib-overlap-3`, 12-05)](tasks/lib-overlap-4.md) | ready | `chatgpt/lib-overlap-4` |

## Lane C

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [lib-headings-3-fix: the fixes from Claude's review of `lib-headings-3` (12-05)](tasks/lib-headings-3-fix.md) | fix | `chatgpt/lib-headings-3` |
| 2 | [lib-headings-4: wrong ancestors and false headings (Claude 12-05, after `lib-headings-3-fix`)](tasks/lib-headings-4.md) | ready | `chatgpt/lib-headings-4` |

- Parked: [redbook-extract-1](tasks/redbook-extract-1.md)

## Lane D

| # | Task | Status | Branch |
|---|---|---|---|
| 1 | [currency-eval-1-fix-2: two blocking problems left (Claude's second review, 12-05)](tasks/currency-eval-1-fix-2.md) | fix | `chatgpt/currency-eval-1` |

- Blocked: [checklist-v2-1](tasks/checklist-v2-1.md): needs the GPU queue (paused) for the v2 calibration; the draft is committed
- Blocked: [lib-medical-labels-1](tasks/lib-medical-labels-1.md): needs converted sections and overlap labels on them (the Docling run, about 56 h left)

Done: 5 task files (status `done`).
