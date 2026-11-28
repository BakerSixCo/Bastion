# Radio payload limits and layout · simulated radio

For the same 641-byte synthetic text, three 226-byte frames completed in **46.6%** of LongFast attempts, up from **34.7%** with four frames under the 200-byte cap. MediumFast rose from **86.0% to 88.8%**. The equally sized three-frame layout that included 230-byte frames scored 45.8% on LongFast and 88.5% on MediumFast. The known 200-byte margin is 33 bytes at the SDK boundary. The real encrypted over-the-air limit remains unverified.

## Byte budget · tested against the installed SDK

BASTION counts UTF-8 bytes, including the 13-byte numbered prefix in a multi-part reply. It packs whole lines or sentences into the limit. The 200-byte app cap leaves **33 bytes before the host SDK’s 233-byte text-payload check**. At 230 bytes the headroom is **3 bytes**. The installed Meshtastic 2.6.4 SDK accepted 200, 230 and 233 UTF-8 bytes and rejected 234 in a local stubbed-send check. The pinned Meshtasticator interactive adapter compares decoded payload length to the same constant. The discrete-event code adds a 16-byte mesh header to the supplied payload length. [BASTION byte counter and packing](../../android/app/src/main/java/com/bastion/terminal/mesh/MeshBridge.kt#L24) · [Numbered prefix](../../android/app/src/main/java/com/bastion/terminal/mesh/MeshAutoResponder.kt#L319) · [Pinned SDK length check](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/interactive.py#L563-L569) · [Pinned mesh header](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/config.py#L395)

| App envelope (UTF-8 B) | SDK headroom (B) | Minimal protobuf Data (B) | Minimal Data + 16 B (B) | Data with bitfield and reply ID + 16 B (B) |
| ---: | ---: | ---: | ---: | ---: |
| 200 | 33 | 205 | 221 | 228 |
| 226 | 7 | 231 | 247 | 254 |
| 228 | 5 | 233 | 249 | 256 |
| 230 | 3 | 235 | 251 | 258 |
| 233 | 0 | 238 | 254 | 261 |

The serialization probe used TEXT_MESSAGE_APP and then added bitfield 1 and a fixed-width reply ID as a sensitivity. Those fields can add seven bytes. For a hypothetical 255-byte on-air envelope, the optional-fields calculation leaves 27 bytes at 200, one at 226, and goes three bytes over at 230 before accounting for any crypto overhead. The approved sources establish the SDK boundary. The actual encrypted Android-to-firmware allowance, fields used by the owner’s devices, and channel encryption overhead remain unverified. The published margin is the SDK margin.

## What was compared · simulated radio

The filled-envelope comparison uses 4 × 200 and 3 × 230 as separate load cases. They have different text capacities. The four equal-text layouts each reconstruct the same 641-byte synthetic body when one separator is restored between frames. They use only break positions available in that one synthetic byte string. Test lengths include the numbered prefixes, with no approved card text involved. The current BASTION packing algorithm can produce different break choices on real input.

| Layout | App frame lengths (B) | Transmitted body (B) | Reconstructed body (B) | LongFast first-send airtime (s) | MediumFast first-send airtime (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| Full 4 × 200 | 200 / 200 / 200 / 200 | 748 | 751 | 7.479 | 2.238 |
| Full 3 × 230 | 230 / 230 / 230 | 651 | 653 | 6.224 | 1.863 |
| Equal body, four under 200 cap | 200 / 200 / 200 / 90 | 638 | 641 | 6.660 | 1.982 |
| Equal body, four balanced | 173 / 173 / 172 / 172 | 638 | 641 | 6.660 | 1.972 |
| Equal body, three under 226 cap | 226 / 226 / 226 | 639 | 641 | 6.101 | 1.832 |
| Equal body, three under 230 cap | 230 / 230 / 218 | 639 | 641 | 6.142 | 1.843 |

First-send airtime uses the pinned discrete PHY with the validated coding-rate interpretation and its automatic 16-byte header. Feeding in the measured minimal serialized Data sizes as a separate calculation changes the equal-body LongFast four-under-200 and three-under-226 totals from 6.660/6.101 to 6.783/6.224 s. The event sweep uses the same application-byte input convention as the prior studies. Full-path airtime in the results includes origin retries and relay transmissions. [Pinned frame-level airtime call](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/packet.py#L115) · [Unit sensitivity](meshsim-validate-1-report.md)

## Reading the tables · simulated radio

Each aggregate weights the 22 feasible physical-link and node-count points equally. Complete, partial and none use all asks. Partial requires one or more parts and at least one missing part. Airtime is per ask. Wait percentiles pool complete replies only. Same-body deltas compare matched seeds with the four-frame 200-byte cap. Brackets show 95% bootstrap intervals from resampling whole seed clusters, when the observed deltas vary.

## Same 641-byte reconstructed body · simulated radio

| Preset | Layout | Body bytes sent/reconstructed | Complete | Partial | None | Δ complete pp | Δ partial pp | Origin/mesh answer airtime (s) | Complete median/p95 (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LongFast | equal-4-cap200 | 638/641 | 34.7% | 54.5% | 10.9% | +0.0 | +0.0 | 10.14/23.03 | 25.03/46.18 |
| LongFast | equal-4-balanced | 638/641 | 38.6% | 51.0% | 10.3% | +4.0 [+1.4, +6.3] | -3.4 [-6.0, -0.7] | 10.22/23.44 | 28.88/49.43 |
| LongFast | equal-3-cap226 | 639/641 | 46.6% | 41.8% | 11.6% | +11.9 [+9.0, +14.8] | -12.7 [-15.7, -9.6] | 9.07/21.42 | 26.44/49.64 |
| LongFast | equal-3-cap230 | 639/641 | 45.8% | 42.4% | 11.7% | +11.2 [+8.4, +13.9] | -12.0 [-15.2, -9.0] | 9.19/21.48 | 26.06/50.00 |
| MediumFast | equal-4-cap200 | 638/641 | 86.0% | 13.3% | 0.8% | +0.0 | +0.0 | 2.08/7.51 | 15.41/21.57 |
| MediumFast | equal-4-balanced | 638/641 | 86.8% | 12.4% | 0.8% | +0.9 [-1.1, +2.8] | -0.9 [-2.8, +1.1] | 2.05/7.47 | 15.94/21.32 |
| MediumFast | equal-3-cap226 | 639/641 | 88.8% | 10.4% | 0.8% | +2.8 [+0.8, +5.1] | -2.8 [-5.1, -0.8] | 1.91/6.94 | 12.26/20.03 |
| MediumFast | equal-3-cap230 | 639/641 | 88.5% | 10.7% | 0.8% | +2.6 [+0.4, +4.9] | -2.6 [-4.9, -0.4] | 1.92/6.98 | 12.22/19.79 |

## Full layouts with different body capacities · simulated radio

| Preset | Layout | Body bytes sent/reconstructed | Complete | Partial | None | Δ complete pp | Δ partial pp | Origin/mesh answer airtime (s) | Complete median/p95 (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LongFast | full-4x200 | 748/751 | 36.2% | 53.0% | 10.8% | — | — | 11.87/26.46 | 29.51/52.31 |
| LongFast | full-3x230 | 651/653 | 45.8% | 42.8% | 11.4% | — | — | 9.32/21.78 | 26.49/49.52 |
| MediumFast | full-4x200 | 748/751 | 85.3% | 13.9% | 0.8% | — | — | 2.35/8.47 | 16.16/22.28 |
| MediumFast | full-3x230 | 651/653 | 88.6% | 10.6% | 0.8% | — | — | 1.94/7.07 | 12.28/19.87 |

## Selected same-body path and load cases · simulated radio

Each cell compares the four-frame 200-byte cap to three 226-byte frames, using the same 641-byte reconstructed body. Layouts use the same initial query delivery and arrival time.

| Preset | Links | Nodes | Complete 4 → 3 frames | Partial 4 → 3 frames | Δ mesh answer airtime (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| LongFast | 1 | 5 | 100.0% → 100.0% | 0.0% → 0.0% | -1.21 |
| LongFast | 3 | 5 | 2.1% → 6.2% | 93.8% → 89.6% | -2.28 |
| LongFast | 3 | 30 | 4.2% → 6.2% | 77.1% → 70.8% | -2.15 |
| LongFast | 4 | 5 | 6.2% → 58.3% | 87.5% → 35.4% | -0.15 |
| LongFast | 4 | 30 | 0.0% → 6.2% | 77.1% → 70.8% | -1.67 |
| LongFast | 6 | 30 | 0.0% → 8.3% | 68.8% → 56.2% | -1.44 |
| MediumFast | 1 | 5 | 100.0% → 100.0% | 0.0% → 0.0% | -0.30 |
| MediumFast | 3 | 5 | 97.9% → 95.8% | 2.1% → 4.2% | -0.64 |
| MediumFast | 3 | 30 | 79.2% → 83.3% | 18.8% → 14.6% | -0.58 |
| MediumFast | 4 | 5 | 97.9% → 95.8% | 2.1% → 4.2% | -0.66 |
| MediumFast | 4 | 30 | 75.0% → 77.1% | 22.9% → 20.8% | -0.72 |
| MediumFast | 6 | 30 | 45.8% → 66.7% | 54.2% → 33.3% | -0.69 |

## Findings · simulated radio

- **Fewer frames carried the same text more often in this sweep.** The three-under-226 gain was 11.9 percentage points on LongFast, with a paired 95% interval of +9.0 to +14.8. The gain was 2.8 points on MediumFast, with an interval of +0.8 to +5.1. Average mesh answer airtime fell from 23.03 to 21.42 s and from 7.51 to 6.94 s, respectively.
- **Dense LongFast scenarios still lost most multi-part replies.** At 30 nodes, the 226-byte plan completed only 6.2% across three or four links and 8.3% across six links. At four links and five nodes, the same plan reached 58.3%. The improvements are specific to the measured lengths, topology and offered load.
- **The longer envelope had no observed aggregate advantage over 226 bytes.** In these tested layouts, the 230-byte cap used more nominal first-send airtime in both presets and left four fewer bytes of SDK headroom. The filled 3 × 230 run is a separate smaller-content stress case. A fully used four-under-200 response can represent more text than any three-by-230 plan.

## Setup and verification

- **Sweep.** LongFast and MediumFast, paths of one to six physical links, 5/10/20/30 nodes, a 4 s gap and a 90 s deadline. Limits were 3 up to four links and 4/5 on five/six links. Five nodes can span at most four links in the fixed chain. Background chat matched the first study’s 40-byte offers, mean 300 s per peer. This sweep used the validated airtime and collision-time interpretations, with 48 matched seeds 24000–24047 across 264 feasible points. [Point results](../../tools/meshsim-eval/payload-results/points.csv) · [Layout results](../../tools/meshsim-eval/payload-results/layouts.csv)
- **Python compilation — passed.** Compiled all 20 study Python files in memory.
- **Python execution and scenario correctness — tested, simulated radio.** All 52 Python tests passed. Both sweep shards completed. An independent check verified 12,672 records, 264 exact seed sets, identical query timing under every matched layout and all reconstructed body sizes. The SDK gate and serialization checks ran locally with no transport.
- **Android compile, launch, encrypted transport and hardware acceptance — untested.** The model uses fixed geometry and synthetic traffic. Terrain, real antennas, interference, mobility, current firmware behavior and application serialization and crypto inside transmits are outside the simulated radio sweep.
- **Queue scope.** The refreshed Lane E queue inserted kit-7 through kit-20 before this study. Session 5 was authorized to download only Meshtasticator and its setup requirements. The kit fetch program depends on other downloads, and kit-20 also requires the owner to name regions. The program was skipped as blocked under this session’s download scope. This branch adds only the payload driver, analyzer, tests, result CSVs and report.

~~~powershell
$python = '..\meshtasticator-venv\Scripts\python.exe'
$env:BASTION_MESHTASTICATOR = (Resolve-Path '..\meshtasticator').Path
& $python -B -m unittest discover -s tools/meshsim-eval
& $python -B tools/meshsim-eval/simulate_payload.py --simulator $env:BASTION_MESHTASTICATOR --output "$env:TEMP\payload-limit.jsonl"
& $python -B tools/meshsim-eval/analyze_payload.py "$env:TEMP\payload-limit.jsonl" --output-dir "$env:TEMP\payload-limit-results"
~~~
