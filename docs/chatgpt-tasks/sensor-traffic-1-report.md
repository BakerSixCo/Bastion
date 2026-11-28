# Sensor alerts and card replies · simulated radio · future planning

At report time, the fetched Lane E queue lists no further runnable radio task. The kit program remains blocked by the Session 5 download scope.

No tested simulated radio workload met all three planning thresholds. In every tested overlap or paced cell, fewer than 95% of alerts arrived within 30 seconds. Even the lightest MediumFast overlap delivered **20 of 32** alerts, compared with **30 of 32** under the matched alerts-only control. At 96 offered alerts per minute, overlap delivered **0.4%** on LongFast and **25.3%** on MediumFast, with zero complete four-frame answers on both.

## Scenario · simulated radio

- **Topology.** LongFast and MediumFast on the same fixed three-link cluster backbone with 10 ordinary nodes. The source side also has 1, 4, 8 or 16 synthetic alert stations. They add radio nodes as well as offered traffic. Neither they nor the six ordinary cluster chat peers relay traffic. The eight ordinary background peers offer one 40-byte chat per 120 s on average. The simulator uses the corrected airtime and collision timing with native channel access and forwarding. [Relay topology](base-relay-1-report.md) · [Model validation](meshsim-validate-1-report.md)
- **Workload.** A 32-byte question is offered once per trial and the responder can send four 200-byte frames 4 s apart. Alerts are 32-byte best-effort broadcasts with no origin retry. Each station offers one alert per synthetic burst, with independent 0–500 ms jitter around common burst centers. The first burst is five seconds after the question. Over two minutes, each station offers 1, 4 or 12 alerts for the 0.5, 2 or 6 per-minute settings. Aggregate offered load spans 0.5 to 96 alerts/min. Questions and answers retain the native retry policy, while chat is best effort.
- **Controls.** Card-only carries the question, answer and chat while alert stations are silent. Alerts-only keeps the question, chat and identical seeded alert schedule, and suppresses the reply. Overlap sends the original answer sequence. Paced overlap holds each new application part until eight seconds have elapsed since the last distinct alert decoded at the responder, including the first part if applicable. The 4 s minimum gap still applies. A later decoded alert can extend a hold.
- **Scoring.** An alert counts if its first copy is decoded at BASTION within 30 s of its source offer. Alert latency is measured among delivered alerts, with a separate paired delay metric when both arms delivered the same offer. Card completion requires all four parts within 120 s of the ask, across every offered ask. Busy time is the union of all RF transmissions in that 120 s across the simulated network. Airtime components sum each transmitter’s duration separately. A 30 s tail allows final alerts to meet their deadlines.
- **Planning screen.** The chosen model target was 95% alert delivery by 30 s, alert p95 ≤10 s, and at most a five-percentage-point drop in card completion from card-only. All three conditions had to hold within a tested cell. These thresholds are an explicit planning comparison for synthetic traffic. Per-alert observations within a synchronized burst share contention. A passing point is an observed result on the tested seeds.

## Alert and answer planning screen · simulated radio

Thresholds are at least 95% of alerts delivered by 30 s, a delivered-alert p95 of at most 10 s, and a completion drop of at most 5 percentage points versus the matched card-only control. This screen uses unrounded values and measures the drop from the baseline completion shown beside each row.

Passing cells out of 24 per mode were 0 for ordinary overlap and 0 for paced replies.

Each rate cell shows **alert delivery / delivered-alert p95 (s) / paired completion change (pp) / screen result**. D means delivery failed, T means latency failed, and C means completion failed.

### LongFast · simulated radio

| Sensors | Card-only complete | Reply mode | 0.5 alerts/min/sensor | 2 alerts/min/sensor | 6 alerts/min/sensor |
| ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 0.0% | overlap | 28.1% / 13.63 / +9.4 / DT | 64.8% / 13.36 / +6.2 / DT | 64.3% / 14.76 / +6.2 / DT |
| 1 | 0.0% | paced | 28.1% / 13.63 / +9.4 / DT | 63.3% / 13.47 / +6.2 / DT | 65.1% / 15.51 / +3.1 / DT |
| 4 | 0.0% | overlap | 31.2% / 22.05 / +9.4 / DT | 56.1% / 22.07 / +9.4 / DT | 36.1% / 28.12 / +0.0 / DT |
| 4 | 0.0% | paced | 31.2% / 22.05 / +6.2 / DT | 55.3% / 22.07 / +6.2 / DT | 34.8% / 28.54 / +0.0 / DT |
| 8 | 0.0% | overlap | 27.3% / 28.88 / +0.0 / DT | 42.7% / 27.78 / +0.0 / DT | 2.0% / 28.92 / +0.0 / DT |
| 8 | 0.0% | paced | 28.5% / 28.87 / +0.0 / DT | 43.5% / 27.79 / +0.0 / DT | 2.1% / 28.90 / +0.0 / DT |
| 16 | 0.0% | overlap | 14.8% / 29.12 / +0.0 / DT | 6.3% / 29.62 / +0.0 / DT | 0.4% / 28.68 / +0.0 / DT |
| 16 | 0.0% | paced | 14.8% / 29.12 / +0.0 / DT | 6.2% / 29.70 / +0.0 / DT | 0.4% / 28.68 / +0.0 / DT |

### MediumFast · simulated radio

| Sensors | Card-only complete | Reply mode | 0.5 alerts/min/sensor | 2 alerts/min/sensor | 6 alerts/min/sensor |
| ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 78.1% | overlap | 62.5% / 3.28 / -6.2 / DC | 83.6% / 3.16 / -6.2 / DC | 89.6% / 2.91 / -18.8 / DC |
| 1 | 78.1% | paced | 62.5% / 3.28 / -3.1 / D | 78.9% / 3.15 / -3.1 / D | 87.0% / 3.03 / -18.8 / DC |
| 4 | 78.1% | overlap | 66.4% / 8.07 / -46.9 / DC | 74.2% / 5.84 / -46.9 / DC | 76.0% / 5.60 / -53.1 / DC |
| 4 | 78.1% | paced | 70.3% / 7.29 / -12.5 / DC | 75.6% / 6.18 / -12.5 / DC | 74.1% / 5.55 / -43.8 / DC |
| 8 | 78.1% | overlap | 64.1% / 11.59 / -65.6 / DTC | 68.8% / 9.37 / -65.6 / DC | 71.0% / 10.18 / -78.1 / DTC |
| 8 | 78.1% | paced | 73.8% / 10.78 / -62.5 / DTC | 73.1% / 9.45 / -65.6 / DC | 72.4% / 9.24 / -78.1 / DC |
| 16 | 78.1% | overlap | 57.6% / 17.55 / -75.0 / DTC | 66.5% / 16.36 / -78.1 / DTC | 25.3% / 29.25 / -78.1 / DTC |
| 16 | 78.1% | paced | 64.6% / 17.03 / -75.0 / DTC | 67.6% / 16.28 / -78.1 / DTC | 26.8% / 29.11 / -78.1 / DTC |

## Peak offered sensor load · simulated radio

Sixteen sensors at six alerts per minute each offered 192 alerts per two-minute trial. Busy values show mean and highest observed window utilization. Airtime is average per trial summed across transmitters.

| Preset | Mode | Alert delivery | Alert median/p95 (s) | Complete | Busy mean/max | Alert/answer mesh airtime (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| LongFast | alerts-only | 1.1% | 21.23/29.39 | — | 88.2%/90.2% | 110.23/0.00 |
| LongFast | overlap | 0.4% | 22.43/28.68 | 0.0% | 89.5%/91.2% | 108.84/17.41 |
| LongFast | paced | 0.4% | 22.43/28.68 | 0.0% | 89.5%/91.2% | 108.94/17.35 |
| MediumFast | alerts-only | 27.8% | 18.76/29.00 | — | 62.0%/64.7% | 81.33/0.00 |
| MediumFast | overlap | 25.3% | 19.35/29.25 | 0.0% | 64.5%/67.8% | 79.39/7.45 |
| MediumFast | paced | 26.8% | 19.03/29.11 | 0.0% | 63.6%/66.7% | 80.53/4.27 |

## Coexistence and application pacing · simulated radio

### First synchronized burst · simulated radio

The first burst starts five seconds after the ask, while a reply may already be transmitting or queued. The slice uses the earliest N ordered alert offers per trial for N sensors. Cells show received/offered and the p95 in seconds among received alerts. The paired arms keep the same offered question, chat and burst timing.

| Preset | Sensors | Per sensor per min | Alerts-only | Ordinary overlap | Paced overlap |
| --- | ---: | ---: | ---: | ---: | ---: |
| LongFast | 1 | 0.5 | 29/32 · 10.13 | 9/32 · 13.63 | 9/32 · 13.63 |
| LongFast | 4 | 2 | 91/128 · 16.79 | 40/128 · 22.05 | 40/128 · 22.05 |
| LongFast | 16 | 6 | 70/512 · 29.39 | 25/512 · 28.68 | 25/512 · 28.68 |
| MediumFast | 1 | 0.5 | 30/32 · 1.77 | 20/32 · 3.28 | 20/32 · 3.28 |
| MediumFast | 4 | 2 | 105/128 · 4.92 | 85/128 · 8.07 | 90/128 · 7.29 |
| MediumFast | 16 | 6 | 365/512 · 18.05 | 302/512 · 18.83 | 325/512 · 17.64 |

- **The delivery threshold failed at the lowest tested load.** At one station and 0.5 alerts/min, LongFast ordinary overlap and pacing both lost 23 of 32 alerts. MediumFast lost 12 of 32. These low-count p95s summarize the delivered sample.
- **Sensor traffic also cost card completion.** MediumFast’s card-only control completed 78.1%. With four stations at two alerts/min each, ordinary coexistence dropped 46.9 percentage points. The paced reply dropped 12.5 points. At peak load both modes had zero complete MediumFast answers. The LongFast card-only control was already at zero complete answers in this topology, so its small or zero completion changes do not imply good answer service.
- **Protecting alerts remains unresolved.** The application pacing proxy improved some MediumFast cells. It did not clear the alert-delivery gate in any cell. At peak load, the alerts-only control itself delivered just 1.1% on LongFast and 27.8% on MediumFast. This separates a collision and offered-load problem present without answer traffic from the added losses when answers share airtime. The study gives no passing envelope for unprioritized coexistence or this pacing rule over the tested grid.

Pacing delays parts before the application hands them to the radio. Already-queued transmissions and relays keep the native queue and backoff. A lost alert never triggers the hold. This test measures one application policy. RF-level priority and end-to-end alert guarantees remain outside the model. [Pinned transmit queue](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L437) · [Pinned decode handling](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L494)

## Verification and coverage

- **Python compilation — passed.** Compiled all study sources in memory.
- **Python execution and scenario correctness — tested, simulated radio.** All 66 Python tests passed and both sweep shards completed. The analyzer and a separate check verified 2,560 trials, 80 exact 32-seed sets, exact offered-alert counts and 768 matched first-query timestamps across the alert modes. At each preset’s densest point, the cached and uncached same-height PHY yielded identical records on a tested seed.
- **Android compile, launch, physical sensors, RF and firmware priority — untested.** Terrain, real antenna patterns and placement, mobility, external interference, device sensor-processing time, hardware duty enforcement and current firmware behavior are outside this experiment. These are future-planning measurements for synthetic traffic.
- **Queue scope.** The kit program still requires other downloads. This session used the pinned Meshtasticator clone and its installed requirements. The branch adds the synthetic traffic driver, analyzer, test modules and results under tools/meshsim-eval.

[Point dataset](../../tools/meshsim-eval/sensor-results/points.csv) · [Planning comparisons](../../tools/meshsim-eval/sensor-results/planning.csv)

~~~powershell
$python = '..\meshtasticator-venv\Scripts\python.exe'
$env:BASTION_MESHTASTICATOR = (Resolve-Path '..\meshtasticator').Path
& $python -B -m unittest discover -s tools/meshsim-eval
& $python -B tools/meshsim-eval/simulate_sensor.py --simulator $env:BASTION_MESHTASTICATOR --output "$env:TEMP\sensor-traffic.jsonl"
& $python -B tools/meshsim-eval/analyze_sensor.py "$env:TEMP\sensor-traffic.jsonl" --output-dir "$env:TEMP\sensor-traffic-results"
~~~
