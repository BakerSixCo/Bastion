# Elevated base relay comparison · simulated radio · future planning

The better strategy varied by preset and reply size. On the original eight-link path, two elevated routers at default hop limit matched the **71.9%** single-frame completion of LongFast with no routers at limit 7, and cut its completed median wait from **28.15 s to 11.16 s**. On MediumFast at the same original distance, raising the limit with no routers gave **90.6%** single-frame completion. Two routers at default limit gave **43.8%**, with a shorter 5.45 s completed median.

## Scenario · simulated radio

The askers and BASTION are endpoints of otherwise identical client backbones spanning three to eight physical RF links without added routers. Clients sit 1,300 m apart at 1 m model height with 0 dBi gain. Three clusters, at the two ends and middle layer, add two 1 m CLIENT_MUTE chat peers each. The paired workload stays in place when routers are added. The one-router option places a ROUTER at the midpoint. The two-router option puts ROUTERs at the thirds. Their synthetic sites use a 10 m model height, 3 dBi gain, and a 150 m lateral offset from the backbone, on alternate sides in the two-router case. The elevated infrastructure generates no application chat.

Both endpoint origins use hop limit 3 or 7. Native forwarding consumes the received packet’s allowance. Limit 3 permits four physical link traversals. Limit 7 permits eight. Background peers keep limit 3 and offer one 40-byte chat per 300 s on average. Each attempt offers one 32-byte question and a four-frame 200-byte reply at 4 s gaps or a single 120-byte reply. The horizon is 120 s from ask submission. Each of 144 points uses seeds 24000–24031. Timings are conditioned on complete replies where marked. Airtime includes forwarded copies and source retries. [Native forwarding](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L543) · [Model validation](meshsim-validate-1-report.md)

The shortest decode path in each direction is computed on the native deterministic link model, using only forwarding roles as transit nodes. Query and answer distances matched in this synthetic geometry. Added ROUTERs change signal reach and the native weighted-backoff and duplicate rules. The comparison measures their combined effect. [Native relay backoff](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/mac.py#L21) · [Native duplicate rule](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L387)

## Cluster relay and hop-limit comparison · simulated radio

Each cell starts with the larger of the two directional shortest paths, in physical links. Single-frame cells show complete rate. Four-frame cells show complete/partial rates. The final pair is median/p95 seconds to a complete reply among completed attempts. Complete and partial rates use all asks. Full results include query delivery, zero-part rates, airtime, and the raised-limit router cases.

### LongFast · One 120-byte frame · simulated radio

| Original links | No router, limit 3 | No router, limit 7 | One router, limit 3 | Two routers, limit 3 |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 3 · 100.0% · 10.97/13.43 | 3 · 100.0% · 10.97/13.43 | 2 · 100.0% · 5.94/8.79 | 2 · 100.0% · 5.56/7.60 |
| 4 | 4 · 93.8% · 13.49/17.45 | 4 · 90.6% · 14.59/20.64 | 2 · 96.9% · 6.10/13.63 | 2 · 100.0% · 6.87/9.58 |
| 5 | 5 · 0.0% · —/— | 5 · 78.1% · 18.27/21.43 | 3 · 87.5% · 10.08/12.63 | 2 · 100.0% · 7.32/11.70 |
| 6 | 6 · 0.0% · —/— | 6 · 87.5% · 21.87/23.96 | 3 · 71.9% · 9.09/13.00 | 2 · 93.8% · 7.11/12.14 |
| 7 | 7 · 0.0% · —/— | 7 · 78.1% · 25.80/29.21 | 4 · 40.6% · 12.08/16.12 | 3 · 81.2% · 10.73/15.09 |
| 8 | 8 · 0.0% · —/— | 8 · 71.9% · 28.15/32.86 | 4 · 53.1% · 11.38/19.22 | 3 · 71.9% · 11.16/18.34 |

### MediumFast · One 120-byte frame · simulated radio

| Original links | No router, limit 3 | No router, limit 7 | One router, limit 3 | Two routers, limit 3 |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 3 · 93.8% · 3.98/4.56 | 3 · 93.8% · 3.98/4.56 | 2 · 100.0% · 1.93/2.21 | 2 · 100.0% · 2.46/3.22 |
| 4 | 4 · 96.9% · 4.74/5.49 | 4 · 96.9% · 5.18/6.02 | 3 · 84.4% · 3.69/4.30 | 2 · 100.0% · 2.39/2.85 |
| 5 | 5 · 0.0% · —/— | 5 · 100.0% · 6.69/7.17 | 3 · 90.6% · 3.56/4.34 | 3 · 87.5% · 4.81/6.21 |
| 6 | 6 · 0.0% · —/— | 6 · 93.8% · 8.03/8.84 | 4 · 93.8% · 4.56/5.60 | 3 · 87.5% · 4.01/5.72 |
| 7 | 7 · 0.0% · —/— | 7 · 84.4% · 9.44/10.20 | 4 · 59.4% · 4.29/4.94 | 3 · 68.8% · 3.80/4.50 |
| 8 | 8 · 0.0% · —/— | 8 · 90.6% · 10.31/14.11 | 5 · 0.0% · —/— | 4 · 43.8% · 5.45/6.77 |

### LongFast · Four 200-byte frames · simulated radio

| Original links | No router, limit 3 | No router, limit 7 | One router, limit 3 | Two routers, limit 3 |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 3 · 3.1%/96.9% · 42.26/42.26 | 3 · 3.1%/96.9% · 42.26/42.26 | 2 · 65.6%/34.4% · 28.77/42.11 | 2 · 100.0%/0.0% · 25.15/33.28 |
| 4 | 4 · 18.8%/78.1% · 47.97/56.18 | 4 · 3.1%/93.8% · 49.94/49.94 | 2 · 87.5%/12.5% · 36.65/43.97 | 2 · 87.5%/12.5% · 38.91/46.13 |
| 5 | 5 · 0.0%/0.0% · —/— | 5 · 0.0%/93.8% · —/— | 3 · 18.8%/78.1% · 44.48/45.96 | 2 · 81.2%/18.8% · 34.12/47.63 |
| 6 | 6 · 0.0%/0.0% · —/— | 6 · 3.1%/93.8% · 56.46/56.46 | 3 · 0.0%/81.2% · —/— | 2 · 56.2%/43.8% · 35.99/49.01 |
| 7 | 7 · 0.0%/0.0% · —/— | 7 · 0.0%/93.8% · —/— | 4 · 0.0%/56.2% · —/— | 3 · 0.0%/93.8% · —/— |
| 8 | 8 · 0.0%/0.0% · —/— | 8 · 0.0%/90.6% · —/— | 4 · 0.0%/68.8% · —/— | 3 · 3.1%/78.1% · 53.56/53.56 |

### MediumFast · Four 200-byte frames · simulated radio

| Original links | No router, limit 3 | No router, limit 7 | One router, limit 3 | Two routers, limit 3 |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 3 · 96.9%/3.1% · 16.00/22.20 | 3 · 96.9%/3.1% · 16.00/22.20 | 2 · 100.0%/0.0% · 13.87/18.04 | 2 · 100.0%/0.0% · 14.75/21.07 |
| 4 | 4 · 84.4%/15.6% · 17.59/20.70 | 4 · 81.2%/18.8% · 17.57/18.06 | 3 · 62.5%/25.0% · 15.72/16.17 | 2 · 100.0%/0.0% · 14.33/15.01 |
| 5 | 5 · 0.0%/0.0% · —/— | 5 · 93.8%/6.2% · 19.08/19.89 | 3 · 75.0%/21.9% · 19.41/24.72 | 3 · 56.2%/31.2% · 17.14/22.29 |
| 6 | 6 · 0.0%/0.0% · —/— | 6 · 78.1%/18.8% · 20.69/28.18 | 4 · 53.1%/43.8% · 17.29/17.67 | 3 · 50.0%/40.6% · 17.08/22.34 |
| 7 | 7 · 0.0%/0.0% · —/— | 7 · 75.0%/25.0% · 22.39/23.02 | 4 · 0.0%/84.4% · —/— | 3 · 50.0%/28.1% · 16.30/22.72 |
| 8 | 8 · 0.0%/0.0% · —/— | 8 · 65.6%/28.1% · 23.56/32.52 | 5 · 0.0%/0.0% · —/— | 4 · 0.0%/56.2% · —/— |

## Reach, airtime and confidence · simulated radio

- **LongFast with four frames benefited most at the middle distances.** At original five and six links, adding two default-limit routers gave 81.2% and 56.2% completion. The no-router, limit-7 cases gave 0% and 3.1%. At original seven and eight links, four-frame LongFast remained at 0% and 3.1% even with two default-limit routers.
- **MediumFast gained reach by raising the limit.** At original eight links, the one-router default still had a five-link route and stayed structurally silent. Two routers shortened it to four links and delivered some replies. Four-frame completion was 65.6% using limit 7 with no routers and 0% with two default-limit routers. The fixed topology and role together determine which forwarding attempts survive.
- **Latency and delivery both matter.** At original five through eight links, the default no-router setup cannot reach BASTION, regardless of reply cap. A shorter simulated route often reduced the wait among successful replies. Several shorter routes also had lower completion, especially at MediumFast’s longest paths. Each cell has 32 trials and the CSV gives Wilson intervals and delivery counts.

The pinned 3GPP equation uses height in direction-specific terms. At one 2.6 km longitudinal example with 150 m lateral offset, it predicted roughly −96.7 dBm from a 1 m client to the elevated router and −130.8 dBm in reverse. The difference is a property of the model. The pinned fast connectivity matrix writes both directions into a symmetric cache, so this experiment disabled that shortcut and used uncached native receive calculations. In a graph-only check requiring every edge to clear sensitivity in both directions, the eight-link LongFast path became six links with one router and five with two. MediumFast became eight and seven. That geometry sensitivity materially limits extrapolation of the default-hop results. [Path-loss equation](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/phy.py#L177) · [Native cache initialization](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/discrete_event_sim.py#L216)

## Verification and coverage

- **Python compilation — passed.** Compiled all study sources in memory.
- **Python execution and scenario correctness — tested, simulated radio.** All 58 Python tests passed and both sweep shards completed. A separate check verified 4,608 records, 144 exact seed sets, 384 matched offered-chat workloads, and every structural no-query case. The standard topology builder replayed 28 archived trials field for field. The reciprocal-only graph check used the same cloned path-loss function.
- **Android compile, launch, real firmware and physical RF — untested.** Terrain, real antennas and siting, building penetration, interference, mobility, backhaul, weather, energy and actual deployment constraints are outside this fixed model. The comparison is future-planning evidence for the modeled chain.
- **Queue scope.** Kit-21 also requires downloads outside the approved Session 5 Meshtasticator setup, so it remains blocked alongside the earlier kit fetch tasks. The radio branch adds the relay driver, analyzer, tests and result CSVs under tools/meshsim-eval.

[All points](../../tools/meshsim-eval/relay-results/points.csv) · [Strategy summaries](../../tools/meshsim-eval/relay-results/strategies.csv)

~~~powershell
$python = '..\meshtasticator-venv\Scripts\python.exe'
$env:BASTION_MESHTASTICATOR = (Resolve-Path '..\meshtasticator').Path
& $python -B -m unittest discover -s tools/meshsim-eval
& $python -B tools/meshsim-eval/simulate_relay.py --simulator $env:BASTION_MESHTASTICATOR --output "$env:TEMP\base-relay.jsonl"
& $python -B tools/meshsim-eval/analyze_relay.py "$env:TEMP\base-relay.jsonl" --output-dir "$env:TEMP\base-relay-results"
~~~
