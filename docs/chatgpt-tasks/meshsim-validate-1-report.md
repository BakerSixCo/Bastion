# Validate the LongFast multipart result · simulated radio

The reliability concern holds in simulated radio. With four 200-byte parts, 4 s gaps and three or four physical links, **73.4–92.2%** of asks received a partial answer after correcting the simulator’s airtime and collision units. **1.6–21.9%** received all four parts. The original 1% completion ceiling applies to the native model from the first study. The corrected sensitivity gives a materially higher ceiling, with incomplete answers still the dominant result.

## What the pinned clone encodes · simulated radio

Meshtasticator is pinned to 17ceb8231079d87b070abc6132181e4c6b20202d. Its discrete-event documentation describes a Meshtastic 2.1 base. Selected MAC and slot formulas in the code cite later firmware tag v2.7.15.567b8ea. These local sources establish the model's lineage and equations. Current firmware and hardware results remain unmeasured. [Pinned discrete-event description](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/DISCRETE_EVENT_SIM.md#L2) · [Pinned MAC](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/mac.py#L8)

| Assumption | What the clone does | Test |
| --- | --- | --- |
| Airtime | LongFast stores SF11, 250 kHz and a 4/5 denominator of 5. The payload formula uses a multiplier of cr+4, producing 9. With the model's 16-byte header, the native 200-byte airtime is 3,180.544 ms. Using 5 in the multiplier produces 1,869.824 ms, a 41.2% reduction. | Replace the multiplier via the rate input in all airtime bindings. [Preset history](https://github.com/meshtastic/Meshtasticator/commit/2d64d44e889681ce900a00051be6c58f9e5309be) · [Preset](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/config.py#L363) · [Airtime formula](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/phy.py#L105) |
| Relay delay and channel access | The slot is 28.08 ms. A 1,300 m chain edge in this setup gives roughly −123 dBm and a contention-window exponent of five. The decoded-packet client relay uses 16 plus a uniform 0–32 slots, or 0.449–1.348 s before any listen-before-talk deferrals. The origin and retry timer use cumulative TX plus RX airtime divided by elapsed simulation time. Overlaps can count twice. Code comments describe firmware using six periods and a 4.5 s processing term. | Halve or double weighted relay backoff. Separately estimate the local occupied-interval union over the previous 60 s for origin contention and the retry timer. The 60 s union is a model sensitivity. [Slot](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/phy.py#L18) · [Backoff and timer](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/mac.py#L14) |
| Retry and duplicate forwarding | The origin considers a relay echo an implicit ACK. A pending client relay can cancel when the same sequence is decoded again. The serial radio queue holds its transmitter resource through backoff and listen-before-talk. | Remove the three source retries in one run. In another, preserve the first queued relay transmission while retaining native cancellation for later copies and origins. These are diagnostic controls. [Transmit queue and duplicate rule](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L377) · [Relay echo and receive logic](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L509) |
| Collision and capture | Timing compares a preamble guard computed in seconds against a millisecond clock. The LongFast guard becomes 90.112 ms when expressed in the same unit. Equal-frequency, equal-SF overlaps use a fixed 6 dB power threshold. Below the threshold both frames collide. At and above it the weaker frame loses. | Correct the timing units alone, then vary capture at 3 and 12 dB separately. Keep frequency and spreading factor matched throughout. [Collision and capture](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/phy.py#L32) |
| Duty cycle | Regional settings store duty-cycle percentages, including 100% in the US model region and 10% in EU_868. The transmit loop does not enforce those values. Its separate utilization counters support estimates and position-broadcast decisions. | Test a synthetic 10% per-transmitter spacing rule with one frame’s initial credit. After a successful TX, wait nine times its airtime before the next start. That makes 200-byte native LongFast start spacing at least 31.805 s. This stress arm is a pacing proxy. [Region fields](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/config.py#L42) · [Native transmit loop](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L437) |

The airtime and collision-time fixes were also run together at 60 and 120 s. Keeping the same seed and changing the deadline isolates later delivery in that combined model. The strict partial outcome counts at least one and fewer than all expected parts. Silence remains separate. Equal-weight summaries give all eight link/load cells equal influence. Per-cell Wilson intervals and seed-paired aggregate differences describe sampling uncertainty within the simulated setup.

## Sensitivity across eight matched scenarios · simulated radio

Each model and part count covers physical links 3 and 4 at 5, 10, 20, and 30 nodes. Each scenario contributes the same number of attempts. Partial means one or more parts arrived and at least one was missing. Deltas are percentage points versus native on matched seeds. Brackets show 95% percentile-bootstrap intervals from resampling whole seed clusters. A delta with no brackets was constant across observed seed clusters.

### 1-part reply · simulated radio

| Model | Query | Complete | Partial | None | Δ complete pp | Δ partial pp | Answer mesh airtime (s) | Channel busy | Collision receptions/min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| native | 90.4% | 77.1% | 0.0% | 22.9% | +0.0 | +0.0 | 11.36 | 39.5% | 25.78 |
| airtime-cr | 90.6% | 84.6% | 0.0% | 15.4% | +7.4 [+3.5, +11.3] | +0.0 | 6.74 | 26.2% | 20.62 |
| relay-half | 91.4% | 78.5% | 0.0% | 21.5% | +1.4 [-2.7, +5.5] | +0.0 | 11.38 | 39.3% | 27.88 |
| relay-double | 85.2% | 70.3% | 0.0% | 29.7% | -6.8 [-12.5, -0.8] | +0.0 | 10.61 | 38.2% | 19.96 |
| cca-local-union | 90.0% | 76.8% | 0.0% | 23.2% | -0.4 [-2.1, +1.4] | +0.0 | 11.31 | 39.2% | 25.19 |
| collision-ms | 90.4% | 77.5% | 0.0% | 22.5% | +0.4 [-0.4, +1.2] | +0.0 | 11.41 | 39.5% | 25.39 |
| capture-3db | 90.4% | 77.1% | 0.0% | 22.9% | +0.0 | +0.0 | 11.36 | 39.5% | 25.78 |
| capture-12db | 90.4% | 77.1% | 0.0% | 22.9% | +0.0 | +0.0 | 11.36 | 39.5% | 25.78 |
| no-source-retries | 86.3% | 65.0% | 0.0% | 35.0% | -12.1 [-16.6, -8.0] | +0.0 | 9.30 | 36.4% | 24.52 |
| duty10 | 87.9% | 67.0% | 0.0% | 33.0% | -10.2 [-15.6, -4.1] | +0.0 | 11.08 | 36.0% | 10.99 |
| preserve-first-relay | 89.3% | 74.6% | 0.0% | 25.4% | -2.5 [-4.5, -0.6] | +0.0 | 11.16 | 41.0% | 31.37 |
| unit-fixes | 90.6% | 85.2% | 0.0% | 14.8% | +8.0 [+4.1, +11.9] | +0.0 | 6.75 | 26.2% | 19.65 |
| unit-fixes-120s | 90.6% | 85.2% | 0.0% | 14.8% | +8.0 [+4.1, +11.9] | +0.0 | 6.75 | 19.2% | 18.21 |

### 4-part reply · simulated radio

| Model | Query | Complete | Partial | None | Δ complete pp | Δ partial pp | Answer mesh airtime (s) | Channel busy | Collision receptions/min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| native | 90.4% | 0.0% | 85.0% | 15.0% | +0.0 | +0.0 | 45.94 | 76.7% | 42.96 |
| airtime-cr | 90.6% | 7.8% | 82.0% | 10.2% | +7.8 [+5.1, +10.9] | -2.9 [-7.8, +1.6] | 27.44 | 51.6% | 39.99 |
| relay-half | 91.4% | 3.9% | 86.9% | 9.2% | +3.9 [+2.1, +5.9] | +2.0 [-1.6, +5.9] | 48.88 | 77.8% | 47.55 |
| relay-double | 85.2% | 0.0% | 54.5% | 45.5% | +0.0 | -30.5 [-37.9, -23.2] | 35.17 | 67.8% | 30.14 |
| cca-local-union | 90.0% | 0.2% | 83.4% | 16.4% | +0.2 [+0.0, +0.6] | -1.6 [-3.9, +0.8] | 45.93 | 76.4% | 41.92 |
| collision-ms | 90.4% | 0.0% | 85.5% | 14.5% | +0.0 | +0.6 [-0.4, +1.6] | 46.17 | 76.7% | 42.36 |
| capture-3db | 90.4% | 0.0% | 85.0% | 15.0% | +0.0 | +0.0 | 45.94 | 76.7% | 42.96 |
| capture-12db | 90.4% | 0.0% | 85.0% | 15.0% | +0.0 | +0.0 | 45.94 | 76.7% | 42.96 |
| no-source-retries | 86.3% | 0.0% | 83.6% | 16.4% | +0.0 | -1.4 [-4.9, +2.0] | 28.42 | 58.6% | 35.10 |
| duty10 | 87.9% | 0.0% | 67.2% | 32.8% | +0.0 | -17.8 [-22.9, -12.5] | 14.76 | 41.1% | 11.03 |
| preserve-first-relay | 89.3% | 0.2% | 86.7% | 13.1% | +0.2 [+0.0, +0.6] | +1.8 [-1.0, +5.1] | 46.76 | 78.1% | 48.70 |
| unit-fixes | 90.6% | 10.2% | 80.1% | 9.8% | +10.2 [+7.0, +13.7] | -4.9 [-9.4, -0.6] | 27.70 | 52.0% | 38.79 |
| unit-fixes-120s | 90.6% | 10.2% | 80.1% | 9.8% | +10.2 [+7.0, +13.7] | -4.9 [-9.4, -0.6] | 27.76 | 32.1% | 27.89 |

### Extending the fixed model from 60 to 120 seconds · simulated radio

These paired deltas use the 60-second unit-fixes runs as the reference.

| Parts | Δ complete pp | Δ partial pp | Δ none pp |
| ---: | ---: | ---: | ---: |
| 1 | +0.0 | +0.0 | +0.0 |
| 4 | +0.0 | +0.0 | +0.0 |

## Four-part replies by path and load · simulated radio

Brackets show per-point Wilson 95% intervals. Deltas are percentage points versus native.

### native · simulated radio

| Physical links | Nodes | Complete | Partial | None | Δ complete pp | Δ partial pp |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 5 | 0.0% [0.0%, 5.7%] | 89.1% [79.1%, 94.6%] | 10.9% [5.4%, 20.9%] | +0.0 | +0.0 |
| 3 | 10 | 0.0% [0.0%, 5.7%] | 85.9% [75.4%, 92.4%] | 14.1% [7.6%, 24.6%] | +0.0 | +0.0 |
| 3 | 20 | 0.0% [0.0%, 5.7%] | 85.9% [75.4%, 92.4%] | 14.1% [7.6%, 24.6%] | +0.0 | +0.0 |
| 3 | 30 | 0.0% [0.0%, 5.7%] | 76.6% [64.9%, 85.3%] | 23.4% [14.7%, 35.1%] | +0.0 | +0.0 |
| 4 | 5 | 0.0% [0.0%, 5.7%] | 93.8% [85.0%, 97.5%] | 6.2% [2.5%, 15.0%] | +0.0 | +0.0 |
| 4 | 10 | 0.0% [0.0%, 5.7%] | 93.8% [85.0%, 97.5%] | 6.2% [2.5%, 15.0%] | +0.0 | +0.0 |
| 4 | 20 | 0.0% [0.0%, 5.7%] | 87.5% [77.2%, 93.5%] | 12.5% [6.5%, 22.8%] | +0.0 | +0.0 |
| 4 | 30 | 0.0% [0.0%, 5.7%] | 67.2% [55.0%, 77.4%] | 32.8% [22.6%, 45.0%] | +0.0 | +0.0 |

### unit-fixes-120s · simulated radio

| Physical links | Nodes | Complete | Partial | None | Δ complete pp | Δ partial pp |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 5 | 4.7% [1.6%, 12.9%] | 92.2% [83.0%, 96.6%] | 3.1% [0.9%, 10.7%] | +4.7 | +3.1 |
| 3 | 10 | 3.1% [0.9%, 10.7%] | 90.6% [81.0%, 95.6%] | 6.2% [2.5%, 15.0%] | +3.1 | +4.7 |
| 3 | 20 | 9.4% [4.4%, 19.0%] | 78.1% [66.6%, 86.5%] | 12.5% [6.5%, 22.8%] | +9.4 | -7.8 |
| 3 | 30 | 1.6% [0.3%, 8.3%] | 81.2% [70.0%, 88.9%] | 17.2% [9.9%, 28.2%] | +1.6 | +4.7 |
| 4 | 5 | 21.9% [13.5%, 33.4%] | 73.4% [61.5%, 82.7%] | 4.7% [1.6%, 12.9%] | +21.9 | -20.3 |
| 4 | 10 | 17.2% [9.9%, 28.2%] | 78.1% [66.6%, 86.5%] | 4.7% [1.6%, 12.9%] | +17.2 | -15.6 |
| 4 | 20 | 14.1% [7.6%, 24.6%] | 73.4% [61.5%, 82.7%] | 12.5% [6.5%, 22.8%] | +14.1 | -14.1 |
| 4 | 30 | 9.4% [4.4%, 19.0%] | 73.4% [61.5%, 82.7%] | 17.2% [9.9%, 28.2%] | +9.4 | +6.2 |

## Interpretation · simulated radio

- **Airtime was the largest measured improvement.** Correcting the coding-rate interpretation alone moved four-part completion from 0 to 7.8% across the eight matched cells. Combining it with the collision timing correction moved it to 10.2%, with a paired 95% interval of +7.0 to +13.7 percentage points versus native. The combined model’s mean answer mesh airtime fell from 45.94 to 27.70 s. Collision timing alone produced zero complete replies. Extending the combined model to 120 s changed zero of 512 four-part outcome categories.
- **Relay behavior affects where failure shows up.** Halving relay backoff improved completion by 3.9 points. Doubling it moved about 30.5 points from partial delivery to silence, with zero completion in either native or double-backoff arms. Local occupied-time estimation, both capture thresholds, and preserving the first queued forward changed mean completion by at most 0.2 points individually. The fixed chain does not span all RSSI/capture geometries. Removing source retries saved airtime and reduced one-part completion by 12.1 points.
- **A one-part control can travel the same path.** Native one-part completion averaged 77.1% across the eight cells and reached 85.2% after both unit fixes. In eight quiet three-link controls with five nodes, all eight one-part replies arrived. LongFast query arrival alone averaged about 90% in both primary models. Partial reception therefore reflects reply-path losses as well as the loss of some queries to silence.
- **Confidence.** The native replay and large paired sensitivity give high confidence in the failure pattern for this simulator, topology and traffic level. The exact completion rate depends strongly on modeled airtime and relay rules. No physical measurement here establishes either percentage range for deployed radios.

In a quiet three-link, five-node native trace at seed 24001, the first relay decoded parts 2–4 and then canceled each pending first forward after a duplicate. Only part 1 arrived. In a separate quiet trace at seed 24000, part 2 traversed the first relay and then incurred a collision at the second relay. These are packet-level examples of distinct failure paths. For a 200-byte frame, the first-relay echo floor is 6.810 s from actual transmission start in the native model and 4.189 s with the airtime fix. The 4 s app schedule can introduce the next part while a prior frame is still propagating in either model.

## Verification and coverage

- **Scenario.** LongFast, 3–4 physical links, 5/10/20/30 total nodes, default forwarding limit 3, 200-byte frames, four-part 4 s gap, or a one-part control. The chat rate and topology are inherited from the original study. The same seeds 24000–24063 were run for 13 models × 16 cells, giving 13,312 simulated radio trials. The original 200-run headlines remain available as historical results for the native model. [Original evaluation](meshsim-eval-1-report.md) · [Per-cell results](../../tools/meshsim-eval/validate-results/points.csv) · [Paired model summaries](../../tools/meshsim-eval/validate-results/models.csv)
- **Python compilation — passed.** Compiled the study sources in memory.
- **Python execution and correctness — tested, simulated radio.** All 40 tests passed. The three Python output files contained all 13,312 trials. The analyzer enforced the expected points, durations and exact seed sets, and the 1,024 native control records matched the archived first-study records field for field. New files under `tools/meshsim-eval/` contain the sensitivity script, paired analyzer, their tests and two labeled CSVs.
- **Android compile, launch, firmware parity and physical radios — untested.** The sensitivity script patches selected leaf functions in memory. Terrain, real antennas, movement, external interference, current firmware scheduling and radio-region duty enforcement are outside this experiment.

~~~powershell
$python = '..\meshtasticator-venv\Scripts\python.exe'
$env:BASTION_MESHTASTICATOR = (Resolve-Path '..\meshtasticator').Path
& $python -B -m unittest discover -s tools/meshsim-eval
& $python -B tools/meshsim-eval/validate_sim.py --simulator $env:BASTION_MESHTASTICATOR --output "$env:TEMP\meshsim-validation.jsonl"
& $python -B tools/meshsim-eval/analyze_validate.py "$env:TEMP\meshsim-validation.jsonl" --output-dir "$env:TEMP\meshsim-validation-results"
~~~
