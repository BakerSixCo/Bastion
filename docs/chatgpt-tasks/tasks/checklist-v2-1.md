---
id: checklist-v2-1
lane: D
status: blocked
branch: chatgpt/checklist-v2-1
updated: 2026-12-04 09:00
needs: the GPU queue (paused) for the v2 calibration; the draft is committed
---

# checklist-v2-1: a checklist that does not flag clean cards (Claude 12-04, after `clean-flags-1`)

Draft `hostile-checklist-v2.txt` from the (c) findings: each change names the flags it removes and the planted-error
classes it must still catch. Measure it on released round two only (it is tuning data now): catch rate per class and
clean flags, with the frozen v1 beside it. Review runs are "queue:" commands on the GPU for local models; you run none
yourself. v1 stays frozen for round three; v2 applies only to a fresh round, after Claude's review.

(Moved from `lane-d-queue.md` on 2026-12-05; this file is the spec now.)
