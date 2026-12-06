# Monitor log (Claude's cycle, `MONITOR.md`)

Newest first. Three lines per cycle: health, actions, needs owner.

## 2026-11-29 20:15 (handoff update for Fable)
- G3 = Claude: review **blind** both round 1 (`chatgpt/card-mutation-1`, 175) and round 2 (`tools/knowledge/pipeline/mutants-r2/` from Lane C, 300+, key with Lane C), plus the current drafts. Round 2 is the real test. Card matching must reach 0 wrong cards (C `card-match-eval-1`, 7 wrong now).

## 2026-11-29 18:00 (handoff to Fable, ~03:00 11-30)
- **Decision: card-first** (QUEUE.md 18:00). Owner never approves cards: pipeline only (CLAUDE.md). 107 card drafts.
- **Fable, first:** (1) **G3 = Claude hostile review** of all 175 sealed copies (`chatgpt/card-mutation-1:tools/knowledge/
  pipeline/mutants/`) and of the current drafts (`chatgpt/card-redraft-2`, `chatgpt/card-new-1`), results into
  `tools/knowledge/pipeline/results/G3/<id>.json` in Lane D's format; then ask Lane D for the combined planted-error
  score. Write "Card pipeline vN passed the planted-error test" in QUEUE.md only at 100% on fresh mutants.
  (2) **Bless the app chain** Lane A needs (`claude/identify-ask-guard-1`, `chatgpt/read-these-1`,
  `chatgpt/passage-pages-1`, then `card-first-app-1`) after reading their device reports. (3) The 400+ other branches:
  docs/tools first, kit acceptance after Lane D audits. Claude stopped monitoring to save the owner's weekly limit.

## 2026-11-29 11:10 (status)
- Blind review: baseline 51/31 wrong, quote-first X 71/42 wrong. Root cause is retrieval relevance. Checker test blocked
  (no PyTorch): Claude building `checkers/.venv`. A alive on a long emulator run. C, E idle -> refilled.
- Queued B `kit3-zero-1`, `rerank-1`, `rerank-answers-1`, `read-these-rank-2`; E `page-hygiene-N`; D `answer-review-3`.

## 2026-11-29 10:25 (status)
- A on a long emulator run (`combined-retrieval-1`, app process up); B `read-these-rank-1`; **C idle again** -> `checker-eval-1`;
  D -> `answer-review-2` first; E replacement sources. RAM 3.0 GB. 361 `chatgpt/*` branches unmerged.
- Decisions: strict scope dropped (ranking only), ICU structured splitter adopted, X is the main answer arm.

## 2026-11-29 07:50 (status)
- **All five lanes stopped at ~03:50** (heartbeats 4 h stale; NPU/GPU runners still up). 132 unmerged branches.
- Results: 5k control 16 wrong of 42 (cap is not the cause); Gemma-as-checker catches 20% of bad claims; parity 92/155.
  Dropped the parity gate (PC ranks, emulator confirms). Checker downloads (~6.7 GB, PC only) await owner approval.

## 2026-11-29 00:30 (owner: S-tier answers)
- Queued `grounded-answer-1` (B, priority, stage 1 before `pc-parity-2`), `mesh-link-1` + `chunk-scope-carry-1` first in C,
  `claim-labels-1` in D after `kit-audit-10`. Published methods only; app code untouched.

## 2026-11-29 00:10 (status + refill)
- Health: NPU and GPU queues running, Lane B's llama-server up; RAM 0.4 GB. A, D, E working; **B idle (parity blocker),
  C idle (backlog done)**. 24 unmerged `chatgpt/*` branches.
- Actions: refilled B (`pc-parity-2`), C (`heading-recall-1`, `kit-text-staged-1`, `chunk-scope-carry-1`), open-ended loops
  for B, C, D, E. No blessing (weekly limit).

## 2026-11-28 23:58 (handoff: Claude near its weekly limit)
- State: all five lanes working with 48-hour rolling backlogs; NPU ~59 h queued; GPU paused for Lane B's PC answer gate
  (Lane B restarts the GPU queue). Kit 301 verified. Answer gate failed (18 wrong of 43 at 20,000); identify rule blessed.
- Paused: Claude's hourly cycle, blessing and kit acceptance. Next monitor (Fable ~2026-11-30 03:00) starts with: review
  `chatgpt/*` branches newer than this entry, accept staged kit batches after Lane D audits, restart GPU if still stopped.

## 2026-11-28 22:55 (cycle 14)
- Health: NPU running; **GPU queue stopped by Claude at 22:50** (window for Lane B's PC answer gate; RAM 0.5 -> 10 GB free).
  S1 on `identify-rule-1` (device), S3, S4 working; S2 and S5 idle -> refilled.
- Actions: merged kit-accept-1 (122 files, verify 267/0), `pc-answer-eval-1`, `section-scope-1`, `pdf-heading-paths-1`,
  `wrong-answer-sources-1`, `answer-block-list-1`, `kit-audit-3`. Queued B qualifier/scope checks, C `kit-text-1`, E kit-28/29.

## 2026-11-28 22:20 (cycle 13)
- Health: NPU, GPU running; RAM 1.1 GB. **All five sessions checked in** (S1 21:49 on `identify-rule-1`, S2 22:07, S3 21:46);
  S4 and S5 idle again after finishing their queues.
- Actions: blessed `checked-answer-eval-1` (18 wrong of 43 shown: gate failed), Lane B to `bundle-historic-1`, Lane D to
  `historic-bundles-list-1`. Refilled A (`combined-retrieval-1`), B, D, E. Started the kit acceptance helper.

## 2026-11-28 21:45 (cycle 12)
- Health: NPU, GPU running; RAM 0.6 GB. **S4 and S5 emptied their queues and are in `idle_wait`** (the loop works). S1, S2, S3
  still no check-in after the owner's re-paste prompt at ~21:20.
- Actions: read `staged-kit-audit-1`, `bundle-safety-sweep-1`, kit-17..19. Refilled D (`kit-audit-2`, `misprint-scan-1`,
  `historic-bundles-list-1`) and E (`kit-22`, `kit-23`, `kit-24`). Kit acceptance waits for `kit-audit-2`.

## 2026-11-28 21:15 (cycle 11)
- Health: NPU, GPU running; RAM 0.6 GB, C: 215 GB. S4 on `bundle-safety-sweep-1`, S5 on `kit-17` (kit-13..16 staged, kit-11b
  declined -> Claude helper). **S1, S2, S3: no check-in or commit for ~2 h** (Lane A device gates blocked).
- Actions: merged kit-7 (helper; 145 verified, 0 unknown), `dosing-audit-2`, `historic-content-2`. Owner: USAMRIID kept + ATP 4-02.84;
  article block list approved; Claude extended it to printed dose errors (JTS ceftriaxone 2 mg). Asked owner: Ranger/TC 21-3 cuts.

## 2026-11-28 20:42 (cycle 10)
- Health: NPU, GPU running; RAM 0.5 GB. S4 and S5 checked in and finishing a task every 5-10 min (S5: kit-8..11 staged,
  firearms/trapping/fieldcraft partly declined -> 3 Claude helpers). **S1, S2, S3: no check-in, no commit since ~19:00.**
- Actions: blessed `gated-docs-safety-1`, `zim-safety-values-1`. Queued A `bundle-historic-tier-1` (Navy Corpsman 2000 CPR in an
  OFFICIAL bundle); D `bundle-safety-sweep-1`, `staged-kit-audit-1`. Kit batches 8-12 wait for Claude's acceptance.

## 2026-11-28 20:28 (check-ins)
- S4 and S5 checked in (20:13, 20:15). S4 finished `trap-identification-1` (20:18), now `gated-docs-safety-1`; S5 finished
  `kit-21` (20:20: 7 free replacements staged, incl. PFA Field Operations Guide and CVM's animal-doctor book), now `kit-8`.
- Claude: stopped its duplicate D helper; tightened the identification rule from S4's traps; Lane A runs the 24 too. kit-21
  merge waits for Claude to accept its staged files into the kit (with kit-7's helper result).

## 2026-11-28 19:37 (cycle 9)
- Health: NPU `extract-quotes`; GPU finished Appropedia notes (9,974), now MedlinePlus. RAM 0.4 GB (llama-server 11.5 GB).
  **All five ChatGPT sessions quiet since ~19:00** (S1 stopped at 141/155; S2, S3 not fetching; S4, S5 never started). Told the owner.
- Actions: Lane B `enrichment-zim-notes-1` marked unblocked. Nothing to review.

## 2026-11-28 19:15 (cycle 8)
- Health: NPU, GPU running; RAM 0.8 GB. S1 141/155 into `checked-answer-eval-1`; S2 idle-bound (notes dependency),
  S3 on `zim-text-audit-1`; S4, S5 still no fetch since 13:57/14:56.
- Actions: blessed Lane B to `zim-articles-1`, Lane C to `low-text-pages-1`. Queued A `subject-floor-1`; B `conflict-in-top5-1`,
  `combined-config-1`, `bundle-historic-1`; C `section-scope-1`, `pdf-heading-paths-1`, `md-structure-1`.

## 2026-11-28 18:45 (cycle 7)
- Health: NPU, GPU running; RAM 1.1 GB. S1 115/155 into `checked-answer-eval-1`; S2 on `negatives-floor-1`, S3 on
  `table-row-evidence-1`; S4 no activity yet; S5 not started.
- **Preliminary (S1 working files, not its report): of 40 shown answers at 20,000, its review marks 17 wrong, 7 weak, 16
  supported** (dropped qualifiers, neighbouring answers). Queued `checked-answer-eval-5k` control. Stream-order apply cut to 4 files.

## 2026-11-28 18:31 (cycle 6b, refill)
- S2 and S3 nearly empty (S3 ran idle_wait at 18:22). S4 no activity in its folder yet; S5 still not started.
- Blessed `normalize2-mirror-1` (B) and `trim-text-check-1` (C). 9 more traps exposed at 20,000 -> Lane A trap gate
  now all 38. Queued B: `negatives-floor-1`, `heading-terms-1`, `zim-articles-1`; C: `table-row-evidence-1`,
  `low-text-pages-1`, `zim-text-audit-1`. Demoted `normalize-fix-2` (no retrieval change).

## 2026-11-28 18:12 (cycle 6)
- Health: NPU, GPU running; RAM 1.6 GB free. S1 on `checked-answer-eval-1`; **S2 and S3 running fast** (8 tasks since
  17:26); S4, S5 still not started after the owner's re-paste (watching).
- Actions: blessed Lane B to `bundle-dup-scan-1` and Lane C to `normalize-fix-2-prototype`. Queued A: `eval-trim-alias-1`,
  `cap-reserve-1`, `normalize-fix-2`, `stream-order-apply-1`; B: `trap-exposure-20k-1`, 2 mirror checks; C: `dose-table-map-1`,
  `trim-text-check-1`. Low-priority Claude item: FAS `sfhandbook.pdf` is a 4.5 KB HTML page indexed as a PDF (exclude later).

## 2026-11-28 17:05 (cycle 5, quiet)
- Health: NPU, GPU running; RAM 0.7 GB free. S1 running `checked-answer-eval-1` (156 questions, ~1.5 h). S2-S5 idle.
- Actions: none (nothing new to review). Needs owner: loop prompt into S2-S5.

## 2026-11-28 16:55 (owner decision)
- Owner approved the identification rule. Claude wrote `CheckedAnswer.isSpecimenEdibility` (+ JVM tests, Ask reason,
  CLAUDE.md) on `claude/identify-rule-1`; PC regex simulation: refuses only `o05` of the 156 questions-v2 cases.
- Queued `identify-rule-1` and `release-package-2` (A). Packaging stays blocked until both answer gates show 0 wrong.

## 2026-11-28 16:36 (cycle 4)
- Health: NPU and GPU running; RAM 0.6 GB free. S1 active (`checked-answer-eval-1` on the 20,000 head). S2-S5 idle, clean worktrees.
- Actions: merged `trap-answer-test-1-cap20k` report: **gate failed**, trap `o05` (wild mushroom edibility) shown at 20,000.
  Integration head marked not packageable; fix proposal to the owner; `trap-identification-1` queued first in D.
- Needs owner: approve the identification no-answer rule (CheckedAnswer/QueryPlan are owner-gated); paste the loop prompt into S2-S5.

## 2026-11-28 16:03 (cycle 3)
- Health: NPU and GPU jobs running; RAM 1.2 GB free. S1 active (`trap-answer-test-1-cap20k`). S2, S3, S4, S5 still idle
  (no commits, clean worktrees): they need the owner's loop prompt.
- Actions: blessed `trap-answer-test-1` (20/20 traps → NO_ANSWER at 5,000; 0 shown answers). Queues unchanged: A has 6 tasks.
- Needs owner: paste the loop prompt into Sessions 2-5.

## 2026-11-28 15:38 (cycle 2)
- Health: NPU `extract-quotes`, GPU `zim-enrich-appropedia` running; RAM 0.6 GB free, C: 217 GB. S1 active (`trap-answer-test-1`).
  S2, S3, S4 still idle (no new commits); S5 idle since `sensor-traffic-1` at 14:55 (kit-7 not started).
- Actions: blessed `cap-fix-1` (device kit-3 5->24/44, tuning 31->51/56, 0 regressions), `release-package-1` (first R&D
  release candidate, recorded in status.md), `sensor-traffic-1`. Queued `checked-answer-eval-1`, `kit-coverage-holdout-2`,
  `release-smoke-fix-1` (A); redirected `cap-tuning-1` (B) to the remaining misses. No package until 0 wrong answers on 20k.
- Needs owner: paste the loop prompt into Sessions 2-5.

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

## 11-30 20:25
- Health: ChatGPT at its 5-hour limit, so no lane responds; STATUS lines will be read when it resets (A, B active; C, D, E retired). NPU: Energypedia enrichment. GPU: Wikipedia-Medicine enrichment.
- Actions: queued Lane D's local-reviewer-2 round-two calibration on the GPU (Gemma E4B, 11 of 25 left; then Qwen2.5-14B, 25); the 14 existing receipts match the current runner and prompt.
- Next: review the calibration, freeze the runner, queue round three locally.

## 11-30 22:58
- Health: NPU drained 22:48 (Energypedia and post-disaster done). GPU was on Wikipedia-Medicine enrichment with the reviewer calibration waiting.
- Actions: moved the rest of Wikipedia-Medicine to the NPU (resumes the same file); the GPU now runs local-reviewer-2 calibration (round-three critical path). S24+ on-device evals recorded in status.md; phone-apps fix installed and verified.
- Next: when the lanes send them, queue their GPU/NPU jobs (context-rerank-1 scoring); after calibration, freeze the runner and queue round three locally.

## 12-01 06:25
- Health: ChatGPT reset; A and B checked in and work (B committed context-rerank-1, now on card-hostile-gpt-2). C, D, E checked in, got the RETIRED stop and made no changes; their heartbeats said "working" because checkin.py wrote the heartbeat before reading STATUS (fixed: a retired lane now records "retired"). GPU had been idle since 23:04: the Gemma calibration wrote 24 of 25 valid reviews, exited 1 for the one timeout, and that blocked the Qwen job.
- Actions: blessed context-rerank-1 (fixed its import under python -I); new tools/gpu/with_llama_server.py (local server for endpoint jobs, smoke-tested); GPU runs Qwen calibration, then 7,361 draft relevance labels; NPU scoring jobs queued unapproved: they need `tokenizers` installed (owner OK).
- Next: review the Qwen calibration, freeze the runner, queue round three locally; audit 50 draft labels when they finish.

## 12-02 10:20
- Health: NPU on Wikipedia-Medicine (9,500+ articles); GPU on iFixit enrichment (owner "Yes" 12-02); Lanes A and B quiet since 12-01 22:00; Meshtastic TAKPacket-SDK PR 262 waits on a maintainer.
- Calibration read (round two, released key, first 25 fixtures, runner 0c1dc2ce…, prompt fefd1b97…): Gemma 4 E4B 22/25 valid, flags 83% of all lines, 3 of 3 controls flagged (it flags nearly everything, so its 15/19 planted-line hits are not evidence); Qwen2.5-14B 23/25 valid, planted line hit 6 of 19, 8 mutants silent, 2 of 4 controls flagged. Neither is a usable hostile reviewer, so round three's local reviews were NOT run (a sealed round is not spent on a configuration that already fails on tuning data). Owner chose "cards first" on the GPU; iFixit keeps running until a usable reviewer exists.
- Next: owner decision on stronger local reviewers from other families (bake-off on round two, then freeze, then round three); Lane B runs the 93 remaining GPT reviews in fresh-context sub-agents (owner 12-02).

## 12-02 13:50
- Health: NPU on context-rerank-1 scoring (moved ahead of Wikipedia-Medicine, which resumes after); GPU on the Phi-4 reviewer trial, then iFixit.
- Actions: owner "A" (12-02): downloaded Phi-4 14B, Mistral Small 3.2 24B and Qwen3-30B-A3B (Q4, pinned revisions, SHA-256 verified) and built a 68-fixture trial packet from released round two (`claude/local-reviewer-3` c65c1f1, runner a903ef72…). Phi-4: valid on its smoke card (145 s, full GPU). Mistral: Vulkan "device lost" on load at any GPU layer count on the Arc 140V (CPU-only works, ~3 tok/s: ~14 h trial). Qwen3-30B-A3B: needs ~19 GB private memory and stalls with ~13 GB free. Bowditch 2024 (both volumes) added to the kit from archived NGA links (owner "A").
- Next: Phi-4 trial results (~3 h); a second working local family (owner decision: Qwen3.5-9B suggested); round three stays sealed until two families qualify.

## 12-02 21:00
- Health: GPU on iFixit enrichment (1,150 articles in, 3.9 s each); NPU on Wikipedia-Medicine (1,350, ~20 s each); S24+ connected; PR 262 open, no maintainer review yet.
- Actions: scored the local reviewer trials on released round-two (48 planted errors, 20 clean cards): Phi-4 found the planted line 21/48, flagged 17/20 clean cards, 2 invalid; Qwen3.5-9B 24/48, 14/20 clean flagged, 25 invalid. Neither qualifies. Merged lane B's blind GPT round-three review (115/115 receipts match manifest 3ad3e495…; 114 of 115 carry findings; key still sealed).
- Next: second reviewer family still missing (local 9–14B models flag most clean cards); owner decision on how to fill G4 before round three is scored.

## 12-02 21:30
- Health: GPU runner restarted (bhjpttlex) on iFixit, resumed at 5,663 notes; NPU on Wikipedia-Medicine.
- Actions: owner has no Gemini, so queued the Mistral Small 3.2 24B trial ahead of iFixit. The Arc 140V's Vulkan driver reports 'device lost' loading this model at any layer count (28, 20, 4, 0); Phi-4 loads fine right after. CPU only works at 11 tokens/s prompt, 3 tokens/s output: the trial would take about 1-1.5 days with iFixit paused. Trial dropped in the queue with that note.
- Next: every reviewer, GPT included, flags many clean cards (round two G3 GPT 39/62, G4 Qwen2.5-14B 21/62; trials Phi-4 17/20, Qwen3.5-9B 14/20 valid); owner decision on running Mistral on the CPU vs. examining those clean-card flags first.

## 12-04 17:00
- Health: all four ChatGPT lanes stopped about 13:20 (limit; reset about 18:30); A, B, C hold uncommitted work. Web captures 24 of 25 (cdc.gov running); Docling 23,219 of 157,358 pages (~53 h).
- Actions: owner "only work on what we need first": a PRIORITY line on each queue. A: radio-wrong-s24-1, mesh-auth-1, log-privacy-1, then finish page-view-1. B: lib-overlap-2, lib-headings-2 only. C: Red Book parked, findings-overrides-1 (moved from D). D: currency-review-1, currency-eval-1.
- Next: lanes restart at the reset; card track waits on currency-review-1 (the "clean" card defects are mostly outdated or conflicting sources).

## 12-04 22:10
- Health: lanes idle since 13:15 (ChatGPT 5-hour limit); window full again, weekly 63% left to Thu 12-10 00:38 (94% this morning, so ~2 days at today's pace).
- Actions: BUDGET line in A, B, D (PRIORITY list only, then idle); Lane C off, its redbook.py committed as eb40198f (chatgpt/redbook-extract-1-wip); findings-overrides-1 moved to Claude.
- Next: Claude drafts and fetches findings-overrides-1; review A/B/D commits as they land; if weekly falls below 40% before Tue, move currency-review-1 to Claude.

## 12-04 22:30
- Owner: "Prioritize please" (100% of the 5-hour window left). The window is used, on priority work only.
- A: wrong radio card, mesh auth, log privacy, then page view and hardening. B: lib-overlap-2. C (back on): lib-headings-2, moved from B to run in parallel. D: currency-review-1, then currency-eval-1. Claude: findings-overrides-1.
- Next: review each lane commit as it lands; watch the weekly (63% at 22:00).

## 12-04 23:45
- Blessed: A radio-wrong-s24-1 (6f49440c), B lib-overlap-2 (481a784b). Back for fixes: A mesh-auth-1 (4 blocking), C lib-headings-2 (corrupted dash regex, taxonomy), D currency-eval-1 (7 items). currency-review-1 moved to Claude (13 of 290 verdicts): five Claude readers on all 290 rows.
- findings-overrides-1 done by Claude: 45 entries corrected, 237 files verified (22 via the pane's live read + identical archive copies), 79 stale records retired (files moved to library/dropped/).
- JVM suite 423 tests: only PodLiveSimTest fails (the simulator drops the link; same before the merge).

## 12-04 23:50
- Claude's currency review landed (df693d8a): 290 rows, 675 point verdicts, 20 superseded (tourniquet, choking, chest seal, snakebite band, frostbite, hypothermia, rabies, fridge 40 °F, lost/fire), 1 real tie (heat exhaustion); 1,107 quotes re-checked on their pages, 0 problems. Lane D told to draw its eval cases from it.
- Blessed A log-privacy-1 (2853a54e): search logs counts/timings only in release; JVM suite all green. Follow-up folded into mesh-auth-1-fix item 7: mesh responder logs sender callsigns in release.
- Lanes B, C, D: no heartbeat since 22:41 and no idle_wait running (sessions ended); A last checked in 22:40. Owner asked to restart all four.

## 12-05 06:45
- Owner's usage screen: 5-hour window 100%, week 48% to Thu 12-10 00:38 (last night used 15%): about one window a day. WINDOW lines updated on all four lanes.
- Lanes still stopped (no heartbeat since 12-04 22:41); restart prompts with the owner. C gets `lib-headings-3` after its fix (largest miss: different heading, 81/156). D stops after `currency-eval-1-fix` (checklist-v2 waits for the GPU queue, medical labels for Docling).
- Docling full conversion: 45,953 of 157,358 pages, about 56 h left.

## 12-05 07:45
- Lanes restarted by the owner; commits 06:49-07:08 from all four. Lane tasks moved to one file per task (`tasks/`, generated `BOARD.md`, `checkin.py` prints each lane's NEXT; owner asked for it), pushed d4046eeb.
- Blessed B lib-overlap-3 (8ce8e2a4; independent review reproduced every count). B gets lib-overlap-4 (printed dates that are not edition dates; review window fails closed).
- Reviews running: A mesh-auth-1-fix, C lib-headings-2-fix + lib-headings-3, D currency-eval-1-fix.
- 08:00 Blessed C lib-headings-2 + fix (2ee05fcc; review reproduced every class count). lib-headings-3 back as lib-headings-3-fix (Docling level use, untested offset, uncommitted diagnosis script, 2c number clause); then lib-headings-4 (ancestors 58/156, false headings). Tuning 23/156 exact.
- 08:10 D currency-eval-1-fix back as currency-eval-1-fix-2: questions still name sources (4), split groups by any shared document so the holdout has no medical case; review passed the rest (63/65 quotes on a second reader, all 19 verdict-linked cases agree with the currency review).
- 08:25 A mesh-auth-1-fix back as mesh-auth-1-fix-2: actions accepted non-PKI direct messages (forged from with the channel key; Meshtastic marks PKI DMs with shortcut id 8!node), honest-limit sentence removed. CI red since 12-04 on one lint error (Disclaimer.kt UseKtx): fixed by Claude, lint clean locally.
- 09:40 Owner's usage screen: 5-hour window empty (resets in ~3 h), week 32% (morning run used 16%). Plan: after the reset A, C, D run one window, B off; Claude does fixes from reviews meanwhile (Claude usage free to Monday). Reviews running: radio-model-eval-1, lib-overlap-4, lib-headings-3-fix + lib-headings-4, currency-eval-1-fix-2.
- 09:50 Owner: slow down, Claude at 17% of its week to Monday. Monitor loop stopped. After the ChatGPT reset only A (mesh-auth-1-fix-2, ask-route-check-1) and D run; B, C off; A's page-view/one-message/gps-off/wipe-2/harden-1 parked to Monday. Claude subagents: Sonnet for reviews and fixes, Haiku for mechanical checks, no Fable.
- 10:05 Blessed B lib-overlap-4 (2836a47a) + Claude fix: Wood-Frame null record removed (rule gives 1955-02); tests 15+7 OK. Register label errors and the silent drop of undated class-1 peers parked as lib-overlap-5 for Monday.
- 10:15 D currency-eval-1-fix-2 passed except one holdout question restating its source; back as currency-eval-1-fix-3 with a BM25 baseline the cases must beat (keyword search already got 6/7 holdout), whole-sentence quotes, and a sealed holdout (reviews check it by code only).
- 10:25 C lib-headings-3-fix (23/156) and lib-headings-4 (51/156 tuning exact) both FIX FIRST, small: parked as lib-headings-4-fix for Monday. The 95% gate (149/156) needs scoring on Docling section records with tables: 38 passages are unaligned under the PDFium harness.
- 10:40 Blessed A radio-model-eval-1 (0 wrong cards in model mode, emulator, tuning and holdout, before and after; the fix costs 5 direct answers becoming menus). Fixture hashes added to its report. The S24+ real-model replay is still owed (the emulator never reproduced the wrong pick). A's list now: mesh-auth-1-fix-2, ask-route-check-1.
- 13:45 (Sonnet reviews, Opus decides; Claude budget mode) Blessed A mesh-auth-1-fix-2 (d38137e3): automatic actions need shortcutId "8"+node id from Person.key plus an approved node id; spoof cases fail closed (JVM tests); no message text or keys logged. Claude follow-up: auto-answer status line and ApprovedRadios comment now say @ needs a PKI direct message. The real notification-to-shortcutId path was not run on the emulator (no notification access): owed on a phone.
- 13:45 D currency-eval-1-fix-3 passed items 1-4 and 6, but its report names holdout sub-topics, and a "newest year wins" rule picks the gold in 5/5 holdout and 21/22 tuning cases. Back as currency-eval-1-fix-4: year-only baseline plus cases where authority class beats date, a new holdout of at least 20 cases in at least 4 topics (seed and size committed before the draw), and a report that shows no holdout content.
- 14:02 Blessed A ask-route-check-1 (6216ebed): an Ask model pick is shown only if subjectMatches and supportsChoice pass, else the close-card menu. Claude changed the menu label to say BASTION is not sure which card fits. The measurement on the real cards was not done: new task ask-route-eval-1 (oracle / adversary / abstain pickers on radio-questions tuning + holdout, supportsChoice moved to ai/).
- 14:02 D currency-eval-1-fix-4 back as fix-5: 16 of the 20 new holdout cases were tuning cases reviews had read and 3 were retired-holdout cases (seal broken); newest-year still picks 18/20. Fix: fresh unseen holdout cases with a code overlap check against tuning and retired hashes, authority class and year per source in the data, every kit conflict listed with the kit-wide count.
- 15:17 tasks.py: a task counts as committed only when its report is on the branch (D's required seed commit read as done and D went idle at 14:06; it continues now). A idle since 14:09 with ask-route-eval-1 waiting: owner restart.
- 17:14 Blessed A ask-route-eval-1 (77a9101d): adversary picker 0 wrong of 794 on the new Ask path (old path 13 + 3 wrong); cost 12 + 6 right answers became menus (now asserted). supportsChoice shared in ai/, radio counts unchanged. PodLiveSimTest fails intermittently today with "simulator closed the link" (pod code untouched): the shared simulator, look at it Monday. A has no open tasks until Monday.
- 17:54 Blessed D currency-eval-1 through fix-5 (2ec80df2): fresh holdout (2 cases, 1 topic, reuse check committed and tested with planted duplicates), authority class and year per source, 4/32 tuning cases authority-first (5 kit-wide). A development instrument, not a certification set; it grows after the library rebuild labels current sections. D has no open tasks until Monday (its other two are blocked).

- 12-05 ~22:15 (Claude): GPU job zim-enrich-ifixit PAUSED (resumable; ~2,500 guides this run) because memory was full: 0.7 GB free, commit 51.7/56.8 GB, with llama-server at 7.1 GB, and the Docling conversion slowing (estimate 60 -> 65 h). The NPU job (WikiMed) and the agy Gemini 4 Neon practice trial (14/68) keep running. Resume the GPU after Docling or when 8+ GB are free.

## 12-06 07:55
- Health: Docling (Intel GPU) and the NPU WikiMed job died ~05:12 when the Claude app restarted (children of its shell); restarted 07:47 via WMI (detached). Docling had reached 80,402/199,864 pages. RAM 2.4 GB free (Docling 6.2 GB, NPU 3.9 GB, emulator 2.4 GB); C: 18.9 GB free. GPU iFixit job still paused.
- Actions: scored the agy Gemini 4 Neon (AI Ultra, sandboxed) trial on released round-two: right line 37/48 (Phi-4 21, Qwen3.5-9B 24), something flagged on 48/48, 0 invalid; but 19/20 clean cards flagged (152 missing-condition, 85 unmapped-warning, 70 missing-warning findings). Does not qualify. Codex CLI (bundled with the Codex app, ChatGPT sign-in) tested working for direct Claude-to-ChatGPT calls.
- Next: every reviewer family flags most clean cards, mostly 'missing condition/warning': examine those control flags (checklist wording vs. real card gaps) before any more reviewer trials; round three stays sealed.
