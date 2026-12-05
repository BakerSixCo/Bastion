# Task meshsim-load-1: what does BASTION cost a busy mesh, and how fast does an asker get an answer? (branch `chatgpt/meshsim-load-1`)

**Lane E (Session 5), after `meshsim-eval-1`. Python only; never Gradle, `adb` or the emulator.** Same Meshtasticator
setup (the owner-approved clone; no other downloads). Branch from your meshsim branch:

```powershell
git fetch origin
git switch -c chatgpt/meshsim-load-1 chatgpt/meshsim-eval-1
```

Rules: `AGENTS.md`, `CLAUDE.md`. **No app-code changes.** Every result is labelled **"simulated radio"**.

## Why

`meshsim-eval-1` asks whether an answer arrives whole. This asks two other questions the owner will face before
turning auto-answer on: **(1)** does BASTION answering degrade the mesh for everyone else, and **(2)** what does an
asker actually wait? The responder sends up to 4 × 200-byte parts 4 s apart, with a 20 s per-sender cooldown
(`mesh/MeshAutoResponder.kt:64-68`). It can also reply with a card menu (up to 3 titles, `RadioCardFallback`) or a
computed `NAV:` reply.

## Do

1. **Cost to others:** with background traffic at stated rates, compare other users' message delivery and latency
   with BASTION answering a realistic ask rate versus without it. Report channel utilization and airtime per answer,
   by preset (LongFast, MediumFast) and node count.
2. **Asker's wait:** the time from `?question` to the last part, and to a menu or `NAV:` reply, by hops (1–6) and
   load, as median and 95th percentile.
3. **Abuse case:** repeated asks from one or several askers. Does the 20 s cooldown keep BASTION's airtime bounded?
   What utilization does it reach under a burst?

## Done when

`docs/chatgpt-tasks/meshsim-load-1-report.md` is committed, labelled "simulated radio", with the tables, and **as
evidence only** what they imply for the cooldown, part gap and default-off policy. State what the simulator does not
model.
