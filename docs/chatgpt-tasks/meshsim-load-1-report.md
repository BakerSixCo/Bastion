# BASTION mesh load and asker wait · simulated radio

At one four-part answer attempt per minute, enabling the responder reduced simulated bystander chat delivery in all 16 paired settings. LongFast lost **6.7–33.1 percentage points** of delivery and MediumFast lost **3.0–15.3 points**. At 20 nodes under busy chat on a three-link path, LongFast delivered zero complete four-part cards in 32 attempts. MediumFast delivered 10 of 32 complete, with a 28.24 s median and 36.34 s p95 among those ten.

## Scenario · simulated radio

The study uses Meshtasticator revision 17ceb8231079d87b070abc6132181e4c6b20202d in the approved clone and the same discrete-event PHY, MAC, relay-chain topology and group-channel framing as the first study. Light and busy traffic use independent Poisson chat at 0.2 and 0.5 messages per minute per background peer. With 5, 10, 20 and 30 total nodes, that is 0.6/1.5, 1.6/4.0, 3.6/9.0 and 5.6/14.0 messages per minute in light/busy order. Each 40-byte chat is broadcast and scored at one uniformly assigned background peer different from its sender. Each 32-byte query and answer frame uses implicit rebroadcast acknowledgments and up to three source retries under the simulator's timer. [Initial simulated radio methodology](meshsim-eval-1-report.md)

- **Bystanders.** Used a three-link path, a 5 s warm-up and a 180 s scoring window. A single asker offered a question at 15, 75 and 135 s after scoring began. Both arms carried the queries and identical time-stamped chat/recipient schedules. The enabled arm sent four 200-byte answer frames 4 s apart. Chat delivery means its assigned peer decoded it within 30 s of submission. Background traffic continued through the 30 s drain. Chat latency quantiles condition on delivery and the CSV gives paired changes for chat delivered in both arms. Simulated busy time and answer airtime are clipped to the 180 s window. Airtime per start includes retries and, for mesh airtime, relays.
- **Asker.** Offered one question 5 s after starting background traffic and observed the next 60 s. A card uses four 200-byte frames, a menu uses one synthetic 100-byte frame, and a position-only NAV reply uses one synthetic 80-byte frame. The two single-frame sizes are declared scenario inputs. The menu can carry up to three titles in the app, and a NAV route can add more frames. These tests assume the reply content is ready when the query decodes. Hop limit 3 covers up to four physical links in this simulator. Five and six physical links use endpoint limits 4 and 5. With the default limit those longer paths were silent in the first study. Five nodes cannot form a five- or six-link path. [Responder send and cooldown](../../android/app/src/main/java/com/bastion/terminal/mesh/MeshAutoResponder.kt#L164)
- **Repeated asks.** Used 20 nodes, two physical links and busy chat. One or four simulated askers each offered 23 requests over 90 s at 4 s intervals. Four-asker offers were staggered by 350 ms per sender. Scoring continued to 120 s. The responder has one serial worker and three waiting slots. A decoded distinct query starts a 20 s per-sender cooldown even when the waiting queue is full. The 0 s control keeps the same queue and packet behavior. Reported responder duty counts answer-origin RF transmit time divided by the 120 s scoring window. Whole-mesh busy time is the union of transmit intervals across all stations, including queries and chat.
- **Repetitions.** Seeds 27000–27031 at each of 288 points. The 16 cost points have separate enabled and disabled runs per seed. There are 264 wait points and eight burst points. This totals 9,216 reported seed records and 9,728 simulator executions. Detailed tables retain the sample counts and label every row as simulated radio. [Bystander cost CSV](../../tools/meshsim-eval/load-results/cost.csv) · [Asker wait CSV](../../tools/meshsim-eval/load-results/wait.csv) · [Cooldown burst CSV](../../tools/meshsim-eval/load-results/burst.csv)

## Paired chat cost · simulated radio

Chat delay cells show median/p95 seconds among delivered chats. Airtime per started answer is shown at the BASTION transmitter and summed across all transmitters. Percentage-point changes use the unrounded rates.

### LongFast · simulated radio

| Nodes | Load | Chat delivery off → on | Δ pp | Chat delay off → on | Channel busy off → on | Δ pp | Origin/mesh airtime per start (s) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | light | 95.5% → 63.6% | -31.82 | 1.24/3.51 → 2.87/22.59 | 8.6% → 67.8% | +59.21 | 31.65/49.17 |
| 5 | busy | 94.9% → 61.9% | -33.05 | 1.27/3.56 → 3.51/18.57 | 12.7% → 68.6% | +55.83 | 31.17/49.49 |
| 10 | light | 91.6% → 76.3% | -15.27 | 1.21/5.15 → 2.29/15.96 | 14.1% → 68.2% | +54.01 | 31.13/48.86 |
| 10 | busy | 90.8% → 73.2% | -17.58 | 1.38/7.74 → 2.66/19.31 | 27.3% → 69.4% | +42.18 | 31.08/49.12 |
| 20 | light | 89.4% → 75.6% | -13.75 | 1.41/7.52 → 3.19/16.84 | 25.5% → 66.5% | +41.01 | 31.00/48.11 |
| 20 | busy | 83.6% → 68.6% | -15.05 | 2.08/15.13 → 2.73/20.74 | 50.5% → 71.4% | +20.99 | 31.33/44.49 |
| 30 | light | 87.8% → 73.6% | -14.20 | 1.49/11.09 → 2.53/18.71 | 35.6% → 69.8% | +34.23 | 31.89/50.37 |
| 30 | busy | 70.3% → 63.6% | -6.69 | 2.45/18.31 → 2.81/20.51 | 64.9% → 74.4% | +9.50 | 30.83/42.49 |

### MediumFast · simulated radio

| Nodes | Load | Chat delivery off → on | Δ pp | Chat delay off → on | Channel busy off → on | Δ pp | Origin/mesh airtime per start (s) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | light | 97.7% → 86.4% | -11.36 | 0.40/1.20 → 0.41/2.26 | 2.5% → 27.7% | +25.11 | 5.76/17.15 |
| 5 | busy | 99.2% → 83.9% | -15.25 | 0.40/1.24 → 0.56/1.60 | 3.9% → 28.1% | +24.19 | 5.72/16.88 |
| 10 | light | 95.4% → 92.4% | -3.05 | 0.37/1.55 → 0.45/2.36 | 4.3% → 28.6% | +24.28 | 5.78/16.93 |
| 10 | busy | 96.8% → 89.6% | -7.20 | 0.39/1.86 → 0.46/2.57 | 8.5% → 31.7% | +23.12 | 5.94/16.78 |
| 20 | light | 95.3% → 90.0% | -5.31 | 0.39/2.27 → 0.48/3.76 | 8.1% → 31.4% | +23.35 | 5.81/16.57 |
| 20 | busy | 93.0% → 86.2% | -6.80 | 0.40/3.03 → 0.50/3.58 | 17.2% → 37.8% | +20.55 | 6.11/16.29 |
| 30 | light | 95.3% → 90.1% | -5.13 | 0.40/2.57 → 0.49/3.72 | 11.7% → 34.3% | +22.52 | 5.99/16.49 |
| 30 | busy | 90.2% → 85.9% | -4.28 | 0.48/3.45 → 0.69/4.76 | 25.1% → 44.1% | +18.99 | 6.55/15.99 |

## Asker wait at 20 nodes · simulated radio

Each cell shows **complete rate · last seen median/p95 · complete median/p95**. Time is in seconds from the ask and uses only attempts meeting the respective delivery condition. The wait CSV includes all four node counts.

### LongFast, light · simulated radio

| Physical links | Hop limit | Card | Menu | NAV |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 100.0% · 25.79/38.46 · 25.79/38.46 | 100.0% · 5.05/8.28 · 5.05/8.28 | 100.0% · 4.75/7.98 · 4.75/7.98 |
| 2 | 3 | 15.6% · 42.96/59.40 · 55.71/57.49 | 93.8% · 9.68/19.89 · 9.68/19.89 | 96.9% · 9.21/17.78 · 9.21/17.78 |
| 3 | 3 | 0.0% · 43.19/57.54 · —/— | 78.1% · 14.62/20.89 · 14.62/20.89 | 75.0% · 13.97/20.29 · 13.97/20.29 |
| 4 | 3 | 0.0% · 52.78/58.55 · —/— | 59.4% · 18.49/36.13 · 18.49/36.13 | 50.0% · 16.47/34.71 · 16.47/34.71 |
| 5 | 4 | 0.0% · 42.94/55.15 · —/— | 50.0% · 21.83/31.80 · 21.83/31.80 | 53.1% · 20.55/29.41 · 20.55/29.41 |
| 6 | 5 | 0.0% · 46.42/58.73 · —/— | 50.0% · 27.12/40.25 · 27.12/40.25 | 43.8% · 24.97/39.37 · 24.97/39.37 |

### LongFast, busy · simulated radio

| Physical links | Hop limit | Card | Menu | NAV |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 100.0% · 29.54/44.93 · 29.54/44.93 | 100.0% · 6.98/15.52 · 6.98/15.52 | 100.0% · 6.69/15.23 · 6.69/15.23 |
| 2 | 3 | 3.1% · 47.89/56.89 · 53.03/53.03 | 84.4% · 15.73/51.10 · 15.73/51.10 | 84.4% · 16.40/47.81 · 16.40/47.81 |
| 3 | 3 | 0.0% · 46.01/56.96 · —/— | 37.5% · 18.69/38.84 · 18.69/38.84 | 46.9% · 22.01/48.34 · 22.01/48.34 |
| 4 | 3 | 0.0% · 43.51/58.37 · —/— | 31.2% · 23.91/31.02 · 23.91/31.02 | 37.5% · 21.45/55.72 · 21.45/55.72 |
| 5 | 4 | 0.0% · 48.11/59.39 · —/— | 34.4% · 22.03/48.81 · 22.03/48.81 | 37.5% · 20.97/41.71 · 20.97/41.71 |
| 6 | 5 | 0.0% · 47.67/54.27 · —/— | 37.5% · 32.42/48.76 · 32.42/48.76 | 31.2% · 27.47/37.32 · 27.47/37.32 |

### MediumFast, light · simulated radio

| Physical links | Hop limit | Card | Menu | NAV |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 100.0% · 13.42/14.73 · 13.42/14.73 | 100.0% · 1.55/1.73 · 1.55/1.73 | 100.0% · 1.48/1.66 · 1.48/1.66 |
| 2 | 3 | 90.6% · 21.98/29.33 · 21.96/29.36 | 100.0% · 3.18/7.59 · 3.18/7.59 | 100.0% · 3.03/7.38 · 3.03/7.38 |
| 3 | 3 | 68.8% · 24.12/31.20 · 24.12/31.44 | 93.8% · 4.81/7.28 · 4.81/7.28 | 93.8% · 4.58/7.17 · 4.58/7.17 |
| 4 | 3 | 53.1% · 25.31/29.78 · 24.75/27.64 | 90.6% · 5.84/10.48 · 5.84/10.48 | 90.6% · 5.57/10.10 · 5.57/10.10 |
| 5 | 4 | 31.2% · 21.82/32.07 · 28.29/32.06 | 81.2% · 7.35/9.92 · 7.35/9.92 | 81.2% · 6.95/9.55 · 6.95/9.55 |
| 6 | 5 | 25.0% · 23.84/34.18 · 27.57/33.84 | 81.2% · 9.22/10.74 · 9.22/10.74 | 81.2% · 8.76/10.41 · 8.76/10.41 |

### MediumFast, busy · simulated radio

| Physical links | Hop limit | Card | Menu | NAV |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 100.0% · 13.62/16.18 · 13.62/16.18 | 100.0% · 1.71/4.21 · 1.71/4.21 | 100.0% · 1.64/4.14 · 1.64/4.14 |
| 2 | 3 | 93.8% · 24.42/35.23 · 24.42/34.78 | 100.0% · 4.21/10.37 · 4.21/10.37 | 100.0% · 4.00/10.29 · 4.00/10.29 |
| 3 | 3 | 31.2% · 27.39/36.34 · 28.24/36.34 | 81.2% · 6.09/12.94 · 6.09/12.94 | 78.1% · 5.63/12.88 · 5.63/12.88 |
| 4 | 3 | 21.9% · 22.26/36.57 · 26.43/35.98 | 71.9% · 6.33/14.53 · 6.33/14.53 | 71.9% · 5.61/14.09 · 5.61/14.09 |
| 5 | 4 | 15.6% · 25.19/36.67 · 25.19/38.78 | 59.4% · 7.67/12.87 · 7.67/12.87 | 62.5% · 7.44/13.70 · 7.44/13.70 |
| 6 | 5 | 15.6% · 24.23/37.18 · 35.18/37.26 | 68.8% · 9.82/21.47 · 9.82/21.47 | 71.9% · 9.19/20.98 · 9.19/20.98 |

## Cooldown burst · simulated radio

Counts and origin/mesh airtime are means across seeded bursts. Busy and duty cells show mean/max. Airtime values cover the whole burst observation window.

| Preset | Askers | Cooldown (s) | Offered | Received | Accepted | Cooldown rejects | Queue rejects | Started | Completed | Channel busy | Responder duty | Origin/mesh airtime (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LongFast | 1 | 0 | 23.0 | 4.6 | 4.5 | 0.0 | 0.0 | 4.3 | 0.0 | 87.7%/93.7% | 51.2%/66.3% | 61.43/63.41 |
| LongFast | 1 | 20 | 23.0 | 4.7 | 2.7 | 2.0 | 0.0 | 2.7 | 0.0 | 87.2%/93.7% | 49.4%/64.9% | 59.26/61.05 |
| LongFast | 4 | 0 | 92.0 | 3.5 | 3.5 | 0.0 | 0.0 | 3.5 | 0.0 | 92.9%/95.7% | 53.4%/71.6% | 64.02/64.02 |
| LongFast | 4 | 20 | 92.0 | 3.5 | 3.1 | 0.3 | 0.0 | 3.1 | 0.0 | 92.9%/95.7% | 53.3%/71.6% | 64.02/64.02 |
| MediumFast | 1 | 0 | 23.0 | 13.2 | 11.0 | 0.0 | 2.2 | 9.6 | 0.5 | 79.6%/83.2% | 51.4%/55.3% | 61.72/81.00 |
| MediumFast | 1 | 20 | 23.0 | 15.8 | 4.5 | 11.4 | 0.0 | 4.5 | 0.6 | 73.0%/77.8% | 38.2%/46.4% | 45.89/65.78 |
| MediumFast | 4 | 0 | 92.0 | 26.6 | 12.8 | 0.0 | 13.8 | 9.9 | 0.0 | 82.8%/85.1% | 53.8%/59.3% | 64.54/66.10 |
| MediumFast | 4 | 20 | 92.0 | 26.7 | 12.0 | 13.0 | 1.7 | 9.8 | 0.0 | 82.9%/85.1% | 53.7%/59.3% | 64.46/66.02 |

## Implications · simulated radio

- **Default-off policy.** At 30 nodes under busy chat, LongFast bystander delivery went from 70.3% to 63.6% and its delivered-chat p95 went from 18.31 to 20.51 s. MediumFast went from 90.2% to 85.9% and from 3.45 to 4.76 s. Those paired costs support treating auto-answer as a deliberate use of shared channel capacity.
- **Part gap.** At 20 busy nodes and three links, LongFast's last received card part had a median of 46.01 s among nonempty answers. Its usual application send schedule finishes offering parts at +12 s after the first. The prior simulated radio sweep showed four-part completion gains of 2.7 points on LongFast and 6.3 on MediumFast from 4 to 8 s, with 12 additional seconds of scheduled gap. The studies show the tradeoff between completed replies, waiting and bystander airtime. [Part and gap sweep](meshsim-eval-1-report.md)
- **Cooldown.** With one sender, the 20 s cooldown lowered MediumFast mean answer-origin duty from 51.4% to 38.2%, and LongFast from 51.2% to 49.4%. With four senders, duty stayed about 53–54% on both presets, and channel busy time averaged 92.9% on LongFast and 82.9% on MediumFast with the cooldown. It constrains per-sender admission. Total channel airtime also depends on approved sender count, queries, retries and relays.

## Coverage and verification

The model uses a fixed relay chain, synthetic chat, simulated group acknowledgments, and fixed menu and NAV envelope sizes. Terrain, real antennas, mobility, external interference, regulatory duty enforcement, current firmware rebroadcast details, private DM reliability, Android notification messages, AI/model wait, and route computation are outside this study. The pinned PHY collision-timing unit mismatch also applies here. Time quantiles with few received messages are descriptive. [Pinned simulator PHY](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/phy.py#L83)

- **Python compilation — passed.** Compiled every Python source in memory.
- **Python execution — passed, simulated radio.** The sweep emitted 9,216 records from two Python processes. The analyzer checked the exact scenario grid and at least 32 distinct seeds per point before writing the CSVs. A separate check confirmed all 288 exact seed sets, all three CSV row counts and the six-admissions-per-sender upper bound for the 120 s cooldown-arm window.
- **Scenario and analyzer correctness — tested, simulated radio.** All 28 Python tests passed, including matched offered chat, serial queue and cooldown behavior, and prior native event-pipe comparisons. Replayed one archived four-part, 4 s trial from each of the first study's 56 baseline cells. Every replay matched the archived record field for field after extracting the shared engine builder.
- **Android compile, launch and physical radios — untested.** The source change exposes a builder in the Python harness and adds the load-study simulator, analyzer, test modules and results under tools/meshsim-eval.

Reproduce from Session 5 with the pinned sibling clone and virtual environment.

~~~powershell
$python = '..\meshtasticator-venv\Scripts\python.exe'
$env:BASTION_MESHTASTICATOR = (Resolve-Path '..\meshtasticator').Path
& $python -B -m unittest discover -s tools/meshsim-eval -v
& $python -B tools/meshsim-eval/simulate_load.py --simulator $env:BASTION_MESHTASTICATOR --output "$env:TEMP\meshsim-load.jsonl"
& $python -B tools/meshsim-eval/analyze_load.py "$env:TEMP\meshsim-load.jsonl" --output-dir "$env:TEMP\meshsim-load-results"
~~~
