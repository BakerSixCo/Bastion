# Mesh responder evaluation · simulated radio

## Headline · simulated radio

At four 200-byte parts and 4 s between sends, **66.5–94.0% of LongFast asks and 8.5–57.0% of MediumFast asks received an incomplete answer** across three- and four-link scenarios. LongFast completed at most 1.0% in those cells, while MediumFast completed 35.0–91.5%. With default hop limit 3, the pinned simulator allows three rebroadcasts and therefore up to four physical links. Five- and six-link default-limit scenarios were silent in every trial.

An incomplete answer is an ask attempt that delivered **at least one part and fewer than all expected parts** to the asker within 60 seconds. Silence is zero parts, and includes cases where the question missed BASTION. All percentages in the headline tables use every offered ask as the denominator. The full results also include the fraction of nonempty answers that were incomplete and the fraction of asks missing any part, including silence.

## Four 200-byte parts, 4 s gap · simulated radio

Each cell lists **incomplete / complete / none** as shares of all simulated ask attempts. N/A indicates that five total nodes cannot form a simple path of five or six links.

### LongFast · Default hop limit 3 · simulated radio

| Physical links | Hop limit | 5 nodes | 10 nodes | 20 nodes | 30 nodes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% |
| 2 | 3 | 54.5% / 40.5% / 5.0% | 60.5% / 35.0% / 4.5% | 80.5% / 15.0% / 4.5% | 88.5% / 8.0% / 3.5% |
| 3 | 3 | 93.0% / 0.5% / 6.5% | 91.0% / 0.0% / 9.0% | 85.5% / 0.0% / 14.5% | 74.5% / 0.0% / 25.5% |
| 4 | 3 | 94.0% / 1.0% / 5.0% | 91.0% / 0.0% / 9.0% | 80.5% / 0.0% / 19.5% | 66.5% / 0.0% / 33.5% |
| 5 | 3 | N/A | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |
| 6 | 3 | N/A | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |

### MediumFast · Default hop limit 3 · simulated radio

| Physical links | Hop limit | 5 nodes | 10 nodes | 20 nodes | 30 nodes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% |
| 2 | 3 | 0.0% / 100.0% / 0.0% | 0.0% / 100.0% / 0.0% | 2.0% / 98.0% / 0.0% | 5.0% / 95.0% / 0.0% |
| 3 | 3 | 8.5% / 91.5% / 0.0% | 19.0% / 81.0% / 0.0% | 35.0% / 63.0% / 2.0% | 45.0% / 52.5% / 2.5% |
| 4 | 3 | 29.5% / 70.0% / 0.5% | 38.5% / 60.0% / 1.5% | 48.0% / 48.5% / 3.5% | 57.0% / 35.0% / 8.0% |
| 5 | 3 | N/A | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |
| 6 | 3 | N/A | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |

### LongFast · Extended hop limit · simulated radio

| Physical links | Hop limit | 5 nodes | 10 nodes | 20 nodes | 30 nodes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 4 | N/A | 87.5% / 0.0% / 12.5% | 66.0% / 0.0% / 34.0% | 47.0% / 0.0% / 53.0% |
| 6 | 5 | N/A | 82.5% / 0.0% / 17.5% | 61.0% / 0.0% / 39.0% | 39.5% / 0.0% / 60.5% |

### MediumFast · Extended hop limit · simulated radio

| Physical links | Hop limit | 5 nodes | 10 nodes | 20 nodes | 30 nodes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 4 | N/A | 51.0% / 45.5% / 3.5% | 62.5% / 31.0% / 6.5% | 67.5% / 21.5% / 11.0% |
| 6 | 5 | N/A | 61.0% / 35.0% / 4.0% | 67.0% / 27.0% / 6.0% | 72.0% / 18.0% / 10.0% |

### Parts and gap comparison · simulated radio

Means across the 16 scenario points per row (four node counts × physical links 1–4).
Each scenario point has equal weight. These rows use hop limit 3.

| Preset | Parts | Gap (s) | Incomplete | Complete | None |
| --- | ---: | ---: | ---: | ---: | ---: |
| LongFast | 1 | 2 | 0.0% | 88.1% | 11.9% |
| LongFast | 1 | 4 | 0.0% | 88.1% | 11.9% |
| LongFast | 1 | 8 | 0.0% | 88.1% | 11.9% |
| LongFast | 2 | 2 | 32.1% | 59.0% | 8.8% |
| LongFast | 2 | 4 | 27.3% | 64.3% | 8.3% |
| LongFast | 2 | 8 | 15.6% | 76.9% | 7.5% |
| LongFast | 3 | 2 | 55.5% | 35.0% | 9.4% |
| LongFast | 3 | 4 | 51.3% | 40.5% | 8.2% |
| LongFast | 3 | 8 | 33.2% | 60.0% | 6.7% |
| LongFast | 4 | 2 | 58.7% | 30.7% | 10.7% |
| LongFast | 4 | 4 | 60.0% | 31.2% | 8.8% |
| LongFast | 4 | 8 | 59.6% | 33.9% | 6.6% |
| MediumFast | 1 | 2 | 0.0% | 96.2% | 3.8% |
| MediumFast | 1 | 4 | 0.0% | 96.2% | 3.8% |
| MediumFast | 1 | 8 | 0.0% | 96.2% | 3.8% |
| MediumFast | 2 | 2 | 10.8% | 87.8% | 1.4% |
| MediumFast | 2 | 4 | 7.8% | 90.8% | 1.4% |
| MediumFast | 2 | 8 | 5.7% | 92.9% | 1.4% |
| MediumFast | 3 | 2 | 27.9% | 70.8% | 1.2% |
| MediumFast | 3 | 4 | 12.9% | 86.0% | 1.2% |
| MediumFast | 3 | 8 | 8.7% | 90.0% | 1.2% |
| MediumFast | 4 | 2 | 31.9% | 66.9% | 1.1% |
| MediumFast | 4 | 4 | 18.0% | 80.9% | 1.1% |
| MediumFast | 4 | 8 | 11.6% | 87.2% | 1.2% |

## What drove the results · simulated radio

- **`MAX_PARTS`.** Across the 16 equally weighted default-limit scenarios at links 1–4, one 200-byte part completed in 88.1% of LongFast asks and 96.2% of MediumFast asks. With four parts at 4 s, completion fell to 31.2% and 80.9%. No partial answer is possible with one part, so silence still matters.
- **`PART_GAP_MS`.** For four parts, completion at 2/4/8 s was 30.7/31.2/33.9% on LongFast and 66.9/80.9/87.2% on MediumFast. Moving the gap from 4 to 8 s adds 12 s to the four-part application schedule. The completion gain was 2.7 and 6.3 percentage points, respectively.
- **Hop limit.** Raising endpoint limits to 4 and 5 made the five- and six-link routes reachable. At four parts and 4 s, those points completed in 0 of 1,200 LongFast trials and 18.0–45.5% of MediumFast trials across the six load/link cells. At four links on LongFast, moving from 5 to 30 nodes reduced partial delivery from 94.0% to 66.5% while silence rose from 5.0% to 33.5%.

A single 200-byte reply costs 3.181 s of simulated transmit airtime on LongFast and 0.961 s on MediumFast, before relays or retries. Four first transmissions alone sum to 12.722 s and 3.844 s, respectively. The 2 s application gap can queue a new LongFast part while the preceding one still occupies the origin radio.

### Two links, 20 nodes, four parts, 4 s gap · simulated radio

| Metric | LongFast | MediumFast |
| --- | ---: | ---: |
| Part 1 / 2 / 3 / 4 delivered | 83.5% / 70.0% / 52.5% / 47.0% | 100.0% / 99.0% / 100.0% / 99.0% |
| Out of order among asks receiving at least two parts | 23.4% | 94.5% |
| Last part seen, median / p95 | 43.5 / 58.2 s | 22.1 / 29.1 s |
| All parts received, median / p95 | 52.3 / 59.0 s | 22.1 / 29.1 s |
| Mean network busy time | 81.7% | 27.9% |
| Mean answer airtime across transmitters | 46.1 s | 13.6 s |
| Mean collided receiver events | 76.5 | 51.1 |
| Collision fraction of eligible receiver events | 20.6% | 12.0% |

## Scenario · simulated radio

- **Application.** Modeled the card send loop and per-sender gate in [MeshAutoResponder.kt](../../android/app/src/main/java/com/bastion/terminal/mesh/MeshAutoResponder.kt#L64). An approved asker sends one synthetic 32-byte group-channel question. BASTION schedules a reply on the first decoded copy. The application offers part 1 immediately and parts 2–4 after the chosen 2, 4 or 8 s intervals. Each part uses 200 payload bytes inclusive of any app text and numbering. The simulator adds its 16-byte mesh header. The 20 s cooldown gates distinct accepted asks by the same sender. A single ask per trial leaves the gate idle during the sweep. A separate test verifies the gate and the serial send queue.
- **Mesh.** Stations are static clients on the US region configuration, at 908.75 MHz and 30 dBm as configured by the simulator. A chain of H+1 nodes provides the path across H physical links, with columns 1,300 m apart. Extra peers are spaced 30 m apart within those columns and use CLIENT_MUTE to add competing traffic while keeping a single relay path. The harness verifies the physical shortest path from the native path-loss matrix for every topology. Asker and BASTION limits are raised only in the supplemental five- and six-link cases. Other nodes use limit 3 in every case.
- **Traffic.** All N−2 peers independently offer 40-byte broadcast chat, with Poisson interarrival times averaging 300 s. The 5, 10, 20 and 30 total-node scenarios therefore offer 0.6, 1.6, 3.6 and 5.6 background messages per minute in aggregate. Path peers can flood messages. Background chat has no source retries. The group-channel question and answer parts use Meshtasticator's managed flooding, implicit rebroadcast acknowledgments, and up to three origin retries using its retransmission timer. The background starts 5 s before the ask. Transmit timing, receive decisions, capture and collisions use the pinned simulator.
- **Scoring.** Only the first successfully decoded copy of each numbered part at the asker counts. Out of order means a lower-numbered part first arrived after a higher-numbered part. Reported conditional fractions use attempts with at least two received parts. Last seen and completion times are measured from query submission and summarize attempts with at least one part and with all parts, respectively. Busy time is the union of RF transmit intervals across the simulated network divided by 60 s. Summed airtime counts each transmitter's duration independently, so it can exceed the union. Collisions count packet/receiver pairs the engine marked collided. The collision fraction divides by the number of pairs marked sensed or collided.
- **Coverage.** Each feasible cell ran separately at seeds 24000–24199. There are 528 default-limit and 144 raised-limit points, for 672 points and 134,400 attempts. LongFast uses SF11 and MediumFast uses SF9, both at 250 kHz in the pinned preset definitions. The CSV records all N=1–4, every gap and each feasible hop, node and limit setting, with counts, per-part delivery, latency, channel utilization, airtime, collisions, and cell-level Wilson 95% intervals for incomplete delivery. At 0/200 events the Wilson upper bound is approximately 1.9% in a stochastic cell. The structurally unreachable cases follow directly from the link and forwarding limits. [Full simulated radio results](../../tools/meshsim-eval/results.csv)

## Scope and observation window · simulated radio

The controlled chain isolates link count, client count and within-channel contention. Raising the limit restores a path at five and six links. Reliability in a different topology depends on the relay placement, interference and workload there. Terrain, real antennas, movement, fading, external interference, current firmware-specific rebroadcast details and duty-cycle behavior, private direct-message acknowledgments, Android notifications, and the time to find a matching card are outside this model. The pinned PHY calculates the collision preamble tolerance in seconds and adds it to timestamps measured in milliseconds. That limits how closely these collision counts represent a physical radio. [Pinned PHY implementation](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/phy.py#L83)

A paired 90-second check used the first 20 seeds at 30 nodes, four or six physical links, 4 or 8 s gaps, and both presets. At six links the endpoint limit was 5. Longer observation added at least one decoded part in 28 of 80 LongFast trials and zero of 80 MediumFast trials. The 160 query reach and completion outcomes stayed the same. The longer window can change individual part counts and last-arrival times.

## Setup and verification

The study adds the Python harness, analyzer, and their two test modules under `tools/meshsim-eval/`, together with the wheel lock and the generated results CSV.

- **Download and environment — verified.** Owner-approved Meshtasticator clone at C:\Users\ccie5\StudioProjects\meshtasticator. Pinned commit **17ceb8231079d87b070abc6132181e4c6b20202d**, CC BY 4.0 per upstream README. SHA-256 of the 634,880-byte output of `git archive --format=tar HEAD` is **b5ef20e104dc47223335f4a1199f758da35557c2383f948ae545f5787850fc57**. The BASTION source base was 9c3a12177f8aab7eca85b5907e6f37613f0ce22b. The sibling meshtasticator-venv uses CPython 3.12.10 on Windows x64 and pip 25.0.1. Upstream requirements resolved to 34 packages. `pip check` passed. The lock lists the exact wheel names, versions, source URLs, licenses and SHA-256s recorded by pip. [Pinned Meshtasticator source](https://github.com/meshtastic/Meshtasticator/commit/17ceb8231079d87b070abc6132181e4c6b20202d) · [Dependency lock](../../tools/meshsim-eval/requirements-lock.txt)
- **Python compilation — passed.** Compiled each Python source with `compile(..., "exec")` in memory.
- **Python execution — passed, simulated radio.** All three simulation shards exited successfully. The run began below normal priority and used at most two normal-priority workers when the host was saturated. The analyzer verified every sweep point and the distinct-seed count before exporting the result table. A second pass matched the exact 200-seed set in all 672 cells, checked arrivals against the time window, and confirmed question and answer silence above the forwarding limit. The LF-encoded results CSV has SHA-256 `ac1d1f1a82b78a832a21c1e9e0bf748949b3e7901c0df6af820388781804b29a`.
- **Scenario and analyzer correctness — tested, simulated radio.** Fifteen Python tests cover the timing and cooldown, the hop-limit boundary, seed repeatability, native event-pipe parity, bounded statistics, outcome counts, and rejection of malformed or incomplete input. The faster event pipe omits receiver events the native receiver would ignore when the receiver has no active sense flag. Its entire output matched the original pipe for all 24 comparison trials.
- **Android compile, launch and real-radio correctness — untested.** The evaluation ran headless on Python, with simulated radio traffic.

Run from the Session 5 worktree with the sibling clone and virtual environment in place. This command runs the full grid sequentially. The measured run used three part files with the same command and added `--shards 3 --shard N` with `N` set to 0, 1, or 2. The analyzer accepts those files as separate positional inputs.

~~~powershell
$python = '..\meshtasticator-venv\Scripts\python.exe'
$env:BASTION_MESHTASTICATOR = (Resolve-Path '..\meshtasticator').Path
& $python -B -m unittest discover -s tools/meshsim-eval -v
& $python -B tools/meshsim-eval/simulate.py --simulator $env:BASTION_MESHTASTICATOR --output "$env:TEMP\meshsim.jsonl"
& $python -B tools/meshsim-eval/analyze.py "$env:TEMP\meshsim.jsonl" --csv tools/meshsim-eval/results.csv --markdown "$env:TEMP\meshsim-tables.md"
~~~
