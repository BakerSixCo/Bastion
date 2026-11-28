# Monitor log (Claude's cycle, `MONITOR.md`)

Newest first. Three lines per cycle: health, actions, needs owner.

## 2026-11-28 14:55 (loops set up)
- Health: NPU running `extract-quotes` (~71 h approved work queued). GPU running `zim-enrich-appropedia` (~48 h queued).
  Worktrees: S1 `cap-fix-1` (working), S2 `retrieval-traps-1`, S3 `md-noise-audit-1`, S4 `historic-only-topics-1`
  (S2-S4 sitting on finished tasks: probably idle), S5 `sensor-traffic-1` (off-order: the kit program comes first).
- Actions: runner hourly idle poll, `tools/chatgpt/idle_wait.py`, loop order in every lane file, this cycle.
- Needs owner: paste the loop prompt into Sessions 1-5 (they cannot be woken by Claude).
