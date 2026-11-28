# Monitor log (Claude's cycle, `MONITOR.md`)

Newest first. Three lines per cycle: health, actions, needs owner.

## 2026-11-28 15:25 (cycle 1)
- Health: NPU `extract-quotes`, GPU `zim-enrich-appropedia`, both >24 h queued. S1 on `cap-fix-1`; S2, S3, S4 idle since 13:57-14:18
  (they ended their turns before the loop order existed); S5 on `sensor-traffic-1`, kit program next.
- Actions: reviewed and blessed 11 chain heads (2 app changes: `normalize-fix-1`, `historic-fallback-1`). Fixed: trimmed CISA
  AUXFOG keeps HISTORIC; FAS `ships.pdf` (retired 15:2 CPR, OFFICIAL tier) excluded. Queued `release-package-1` (A),
  `bundle-dup-scan-1` + `md-noise-mirror-1` (B); ORDER NOW refreshed on all lanes.
- Needs owner: paste the loop prompt into Sessions 1-5 (S2-S4 are idle now).

## 2026-11-28 14:55 (loops set up)
- Health: NPU running `extract-quotes` (~71 h approved work queued). GPU running `zim-enrich-appropedia` (~48 h queued).
  Worktrees: S1 `cap-fix-1` (working), S2 `retrieval-traps-1`, S3 `md-noise-audit-1`, S4 `historic-only-topics-1`
  (S2-S4 sitting on finished tasks: probably idle), S5 `sensor-traffic-1` (off-order: the kit program comes first).
- Actions: runner hourly idle poll, `tools/chatgpt/idle_wait.py`, loop order in every lane file, this cycle.
- Needs owner: paste the loop prompt into Sessions 1-5 (they cannot be woken by Claude).
