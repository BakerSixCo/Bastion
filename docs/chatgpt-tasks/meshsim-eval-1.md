# Task meshsim-eval-1: does a radio card answer survive a real multi-hop mesh? (branch `chatgpt/meshsim-eval-1`)

**Lane E (PC-light), Session 5, worktree `C:\Users\owner\StudioProjects\Bastion-chatgpt5`. Python only: never run
Gradle, `adb` or the emulator.** **Download approved by the owner 2026-11-28 ("Yes"):** the Meshtasticator repo and its
Python requirements, as described in step 1, and nothing else.

```powershell
git fetch origin
git switch -c chatgpt/meshsim-eval-1 origin/claude/hello-e9r4rq
```

Rules: `AGENTS.md`, `CLAUDE.md`. **Do not change app code.** The responder constants are app code; this task produces
the evidence and Claude or the owner decides. Every result is labelled **"simulated radio"** (CLAUDE.md). Stay off the
owner/Claude-only zones.

## Why

The radio card responder is life-safety-adjacent: it answers people who have no BASTION, over Meshtastic. It has only
ever been tested on two simulated nodes in WSL. One answer is up to **4 messages** (`MAX_PARTS`) of at most **200 bytes**
(`MeshBridge.MAX_BYTES`), sent **4 s apart** (`PART_GAP_MS`), with a **20 s** per-sender cooldown
(`SENDER_COOLDOWN_MS`), all in `mesh/MeshAutoResponder.kt:64-68`. A multi-part answer that arrives with part 3 missing
is a partial safety instruction. We do not know how often that happens across hops.

## Do

1. **Setup (owner-approved 2026-11-28):** clone the official Meshtastic project's simulator
   `https://github.com/meshtastic/Meshtasticator` to `C:\Users\owner\StudioProjects\meshtasticator` (outside the repo).
   Install its Python requirements into a venv beside it. Record the commit hash you used. Use its **discrete-event
   simulator** (no real firmware, no radio).
2. **Model the responder exactly:** one asker, one BASTION node, the answer as N parts (N = 1–4) of 200 bytes, 4 s apart.
   Background chat traffic from the other nodes at a stated rate.
3. **Sweep:** hops between asker and BASTION 1–6 (Meshtastic's default hop limit is 3, so state what happens beyond
   it); node counts 5, 10, 20, 30; modem presets LongFast and MediumFast; `PART_GAP` 2, 4 and 8 s. At least 200 runs
   per point, seeded.
4. **Measure:** P(all N parts arrive), per-part delivery, out-of-order arrival, time to the last part, channel
   utilization and airtime, and collisions. **Headline:** the probability that an asker receives an incomplete
   multi-part answer, by hops and load.

## Files you may change

New files under `tools/meshsim-eval/` (scenario scripts, analysis) and your report. The Meshtasticator clone stays
outside the repo. Nothing under `android/`.

## Done when

`docs/chatgpt-tasks/meshsim-eval-1-report.md` is committed, labelled "simulated radio", with: setup and commit hash;
the sweep tables; the headline incomplete-answer probability by hops and load; and, as **evidence only**, what the
numbers imply for `MAX_PARTS`, `PART_GAP_MS` and the hop limit. State plainly what the simulator does not model
(terrain, real antennas, firmware rebroadcast details) so the numbers are not over-read.
