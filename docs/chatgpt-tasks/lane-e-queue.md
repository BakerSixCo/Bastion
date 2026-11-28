# Lane E queue: the radio mesh, simulated (Session 5, `Bastion-chatgpt5`)

**Before every task: `git fetch origin` and read this file from origin (`git show origin/claude/hello-e9r4rq:docs/chatgpt-tasks/lane-e-queue.md`). Claude updates it.**

**Python only: never run Gradle, `adb` or the emulator. Use only the owner-approved Meshtasticator clone; no other
downloads.** Rules: `AGENTS.md`, `CLAUDE.md`. **No app-code changes.** Every result is labelled **"simulated radio"**,
and every report states what the simulator does not model. Work in order. When a task is committed, start the next
one (standing order). Branch each from the previous one so `tools/meshsim-eval/` carries forward.

| # | Task | Spec |
|---|---|---|
| 1 | `meshsim-eval-1`: P(an asker gets an incomplete multi-part answer) by hops and load | `meshsim-eval-1.md` |
| 2 | `meshsim-load-1`: BASTION's cost to the mesh, and the asker's wait | `meshsim-load-1.md` |
| 3 | `payload-limit-1` | below |
| 4 | `base-relay-1` | below |
| 5 | `sensor-traffic-1` | below |

---

## 3. `payload-limit-1`: is 200 bytes the right message size?

BASTION caps each radio message at **200 UTF-8 bytes** (`mesh/MeshBridge.kt`, `MAX_BYTES`) and sends up to 4 parts.
Meshtastic's text payload limit is somewhat larger, and every packet carries header and encryption overhead. Using
Meshtasticator's packet model and the firmware constants it encodes (cite them from the clone), compare 4 × 200 B
with 3 × ~230 B and other layouts for the same card text: airtime, delivery probability across hops (reuse your
`meshsim-eval-1` scenarios), and the chance of an incomplete answer. **Done when:** a report gives the evidence and the
safe margin to the real limit. It is evidence only; the constant is app code.

## 4. `base-relay-1`: what a base-station relay would buy

The owner plans an off-grid base station after the phone MVP, including a LoRa relay so meshes can reach each other at
distance. Simulate where a high-placed ROUTER node (better antenna and elevation, as Meshtasticator allows) sits
between clusters: for askers 3–8 hops away, how does complete-answer delivery and latency change with and without
the relay, and with one or two relays? Is a relay worth more than raising the hop limit? **Done when:** a report with
the tables is committed, labelled simulated and future-planning, for the base-station design.

## 5. `sensor-traffic-1`: can perimeter sensors and BASTION share a mesh?

A back-burner idea: LoRa/Meshtastic intrusion sensors (PIR, door, tripwire) reporting to BASTION over the same mesh.
Simulate sensor alerts (short, bursty, occasionally many at once) sharing airtime with BASTION card answers and normal
chat. Measure alert delivery latency and loss during an answer burst, and answer completeness during an alert burst.
Find the load where either degrades. **Done when:** the report gives the safe envelope (sensor count and alert rate)
and whether alerts need priority. It is future-planning evidence only.
