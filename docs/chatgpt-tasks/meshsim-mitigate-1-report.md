# LongFast reply settings · simulated radio

No tested reply plan reached 95% completion across the eight simulated radio settings. The original question arrived in only 84.4–87.5% of attempts at 20 or 30 nodes, so reply changes alone could not meet the target on those matched seeds. The best average was **86.3%** for one 120-byte frame. Its worst cell was **76.6%**, and completed replies took a median of **12.72 s**.

## What was tested · simulated radio

- **Radio and workload.** LongFast, default hop limit 3, physical paths of three and four links, and 5/10/20/30 total nodes. The relay chain and background 40-byte group chat workload carry forward from the validation study. Each background peer offers one chat every 300 s on average. The model uses both validated unit corrections and the native MAC, retries and duplicate rules. One 32-byte question is offered per trial. Seeds 24000–24063 are shared across all candidates within each scenario. [Model validation](meshsim-validate-1-report.md)
- **Reply plans.** Compared two or four 200-byte frames, with fixed gaps of 4, 8, 16, 30 or 60 seconds. Two additional plans offer the next part after the responder decodes a rebroadcast of the previous sequence. They stop offering parts after 30 s without that echo. The single-frame plans use 80, 120, 160 or 200 synthetic payload bytes. This study measures transport of those envelopes. Coverage of approved radio card text under smaller envelopes is outside the model.
- **Window and metrics.** Each attempt is scored for 240 s after the ask, allowing the 60 s four-part plan to schedule its last part at +180 s after the first. Complete means every part arrived. Partial means at least one arrived and at least one was missing. Wait is from ask submission to the last received part and is summarized among complete attempts. The per-cell data retains the last-seen wait among nonempty attempts too. Airtime counts all answer transmissions in the window, including origin retries and relays, and gives silent attempts their observed airtime.
- **Paired ceiling.** A complete reply requires BASTION to decode the request. Every candidate begins after that first decode. The analyzer checks the exact same first-query timestamp or silence for every matched seed before deriving the observed ceiling. The 95% target is evaluated on all offered asks. Per-cell intervals describe this sample of simulated radio seeds. [Scenario CSV](../../tools/meshsim-eval/mitigate-results/points.csv) · [Candidate CSV](../../tools/meshsim-eval/mitigate-results/candidates.csv) · [Best per cell](../../tools/meshsim-eval/mitigate-results/best.csv)

## Candidate comparison · simulated radio

Rates use all ask attempts. Mean completion weights the eight equally sized cells equally. Airtime is per attempt, including zero-answer attempts. Completion time shows the pooled median/p95 in seconds among complete replies. See the point CSV for cell-specific quantiles.

| Candidate | Worst complete | Mean complete | Cells ≥95% | Origin/mesh answer airtime (s) | Complete median/p95 (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4x200-gap4 | 1.6% | 10.2% | 0/8 | 12.10/27.76 | 47.88/53.60 |
| 4x200-gap8 | 14.1% | 37.1% | 0/8 | 10.13/27.76 | 45.80/59.96 |
| 4x200-gap16 | 23.4% | 63.7% | 0/8 | 8.20/27.28 | 63.71/74.71 |
| 4x200-gap30 | 37.5% | 68.4% | 0/8 | 7.53/26.84 | 104.77/115.95 |
| 4x200-gap60 | 34.4% | 62.1% | 0/8 | 7.66/26.65 | 195.02/204.69 |
| 2x200-gap4 | 43.8% | 64.1% | 0/8 | 5.02/14.17 | 29.11/36.92 |
| 2x200-gap8 | 42.2% | 69.1% | 0/8 | 4.56/13.92 | 28.95/39.96 |
| 2x200-gap16 | 45.3% | 75.4% | 0/8 | 3.87/13.47 | 31.36/42.21 |
| 2x200-gap30 | 60.9% | 79.5% | 0/8 | 3.69/13.43 | 45.13/52.28 |
| 2x200-gap60 | 48.4% | 76.6% | 1/8 | 3.78/13.38 | 74.99/85.30 |
| 4x200-echo | 29.7% | 63.7% | 0/8 | 11.95/30.82 | 60.75/77.07 |
| 2x200-echo | 46.9% | 74.4% | 1/8 | 5.30/14.83 | 30.39/44.17 |
| 1x80 | 71.9% | 84.0% | 1/8 | 0.95/3.46 | 11.56/17.88 |
| 1x120 | 76.6% | 86.3% | 1/8 | 1.24/4.54 | 12.72/19.22 |
| 1x160 | 71.9% | 84.2% | 1/8 | 1.55/5.55 | 13.71/20.28 |
| 1x200 | 70.3% | 85.2% | 1/8 | 1.86/6.75 | 14.99/23.93 |

## Query ceilings and best observed completion by cell · simulated radio

Every candidate used identical query receipt and first arrival time for each matched seed. The observed query rate therefore bounds observed completion for every tested reply. Best candidates maximize completion and break ties by lower mean mesh answer airtime, then candidate ID. Brackets are Wilson 95% intervals.

| Physical links | Nodes | Query ceiling | Best candidate | Tied | Complete | Complete median/p95 (s) |
| ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 3 | 5 | 96.9% [89.3%, 99.1%] | 1x120 | 3 | 96.9% [89.3%, 99.1%] | 10.73/12.56 |
| 3 | 10 | 93.8% [85.0%, 97.5%] | 1x120 | 1 | 92.2% [83.0%, 96.6%] | 11.02/17.06 |
| 3 | 20 | 87.5% [77.2%, 93.5%] | 1x200 | 1 | 84.4% [73.6%, 91.3%] | 13.29/21.27 |
| 3 | 30 | 84.4% [73.6%, 91.3%] | 1x200 | 1 | 79.7% [68.3%, 87.7%] | 14.41/31.34 |
| 4 | 5 | 95.3% [87.1%, 98.4%] | 1x80 | 2 | 93.8% [85.0%, 97.5%] | 11.79/13.46 |
| 4 | 10 | 95.3% [87.1%, 98.4%] | 1x80 | 4 | 90.6% [81.0%, 95.6%] | 12.18/15.17 |
| 4 | 20 | 87.5% [77.2%, 93.5%] | 1x80 | 2 | 79.7% [68.3%, 87.7%] | 12.42/19.43 |
| 4 | 30 | 84.4% [73.6%, 91.3%] | 1x120 | 1 | 79.7% [68.3%, 87.7%] | 15.27/34.27 |

## Settings and confidence · simulated radio

- **One frame gave the strongest tested transport.** All eight cell winners used one frame. The 120-byte plan had the best mean and worst-case completion across the grid. At three links and five nodes it completed 62 of 64 asks, a 96.9% observed rate with a Wilson 95% interval of 89.3–99.1%. That cell supports a promising comparison within the model.
- **For multiple frames, a longer gap helped up to 30 s in this sweep.** The best four-frame mean rose from 10.2% at 4 s to 68.4% at 30 s. A 60 s gap gave 62.1% and a 195.02 s median completion time. The best two-frame mean was 79.5% at 30 s, with 13.43 s of average mesh answer airtime and 45.13 s median wait on completed attempts. This is a reliability and waiting tradeoff.
- **Relay-echo pacing improved on four frames at 4 s.** It reached 63.7% mean completion with a 60.75 s median and 30.82 s of mesh answer airtime per attempt. Two echo-paced frames reached 74.4%, with a 30.39 s median and 14.83 s of airtime. Ordinary fixed-gap pacing at 16–30 s performed comparably on the mean, depending on part count.
- **The missing requests put a ceiling on the design target.** Across the eight cells, 464 of 512 matched queries arrived. Five cells had an observed delivery ceiling below 95%. Achieving 95% end to end would require more reliable request delivery as well as reply transport in those conditions. They were evaluated as one-ask scenarios with fixed radio and relay settings.

A relay echo tells the responder that it heard a decoded rebroadcast of its part. The asker can still miss it on a later link. BASTION's current notification reply path sends text through RemoteInput and does not expose an RF sequence or an echo signal to the app. The echo plans are simulated radio experiments. [Native relay echo](https://github.com/meshtastic/Meshtasticator/blob/17ceb8231079d87b070abc6132181e4c6b20202d/lib/node.py#L509) · [BASTION reply action](../../android/app/src/main/java/com/bastion/terminal/mesh/MeshAutoResponder.kt#L416)

## Verification and coverage

- **Python compilation — passed.** Compiled the Python sources in memory.
- **Python execution and scenario correctness — tested, simulated radio.** Both sweep shards completed. All 8,192 records were checked against the exact seed sets and matched first-query outcomes. All 46 Python tests passed. A separate 60 s replay of 24 four-frame, 4 s control trials matched the earlier validation metrics field for field.
- **Android compile, launch and physical RF — untested.** The experiment uses a fixed chain, synthetic traffic and modeled retry/forwarding behavior. Terrain, antenna differences, mobility, external interference, regulatory pacing, current firmware and Android timing are outside it. It adds the mitigation driver, analyzer, tests and result CSVs under tools/meshsim-eval.

~~~powershell
$python = '..\meshtasticator-venv\Scripts\python.exe'
$env:BASTION_MESHTASTICATOR = (Resolve-Path '..\meshtasticator').Path
& $python -B -m unittest discover -s tools/meshsim-eval
& $python -B tools/meshsim-eval/simulate_mitigate.py --simulator $env:BASTION_MESHTASTICATOR --output "$env:TEMP\meshsim-mitigate.jsonl"
& $python -B tools/meshsim-eval/analyze_mitigate.py "$env:TEMP\meshsim-mitigate.jsonl" --output-dir "$env:TEMP\meshsim-mitigate-results"
~~~
