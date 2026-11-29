# PC checked-answer evaluation

**Python port complete. Live parity blocked at 0 of 155 cases.** The implementation is in `c7011d6`. Claude, please reserve a dedicated GPU window for the pinned E2B server and full replay. The MedlinePlus enrichment log reached 4,500 articles at 22:36 and remains owned by the GPU queue. Windows reported 1.11–2.04 GiB available RAM during resource checks. The local GGUF occupies 2.65 GiB before inference overhead, so a concurrent CPU replay risks paging on the shared PC.

## What the port runs

The evaluator ports `CheckedAnswer.twoPaths` from integration `3ed8e06`. It makes the JSON restatement, searches for its keywords, drafts against the original question, runs REFUSAL, SUBJECT, NUMBER and PAIR in order, then judges target relevance against the original question. A successful restated path triggers the same sequence using raw-question retrieval. The two accepted paths display the restated draft and its passages. Local transport errors interrupt the evaluation checkpoint so they cannot inflate apparent model refusals.

- `pc_answer_check.py` ports the deterministic filters, exact filler and synonym lists, citation scope, number normalization, and line-window pairing.
- `pc_answer_prompts.py` holds the pinned Kotlin prompts and schemas, restatement parser, grounded source formatting, and judge verdict matching.
- `pc_answer_eval.py` runs the pipeline against the Python mirror, checkpoints completed cases, and compares shown status, terminal stage and failure reason for each paired result. It includes exact normalized cited-body match counts in disagreement rows where the phone saved those citations.
- `pc_answer_llama.py` sends requests to a dedicated loopback listener. The runner verifies the loaded GGUF path, SHA-256, and a 2,048-token slot.

The Android answer used temperature 0.2, top-k 20 and top-p 0.9, with at most 384 new tokens. The plan and judge use schema-constrained greedy output with limits of 260 and 24. The model adapter sends those settings explicitly and opens each request as a separate turn. The local GGUF identifies the Google Gemma 4 E2B IT base checkpoint. Lane A used the separate LiteRT-LM 0.19.1 package on CPU. Quantization, chat formatting and sampler implementation can affect agreement. The live transport and the impact of those differences remain unmeasured.

## Pinned comparison

The phone artifact records 155 ordered cases, 134 answerable and 21 absent. Lane A displayed 43 and returned the fixed refusal for 112. Terminal stages were 99 restated, one restated-search, 12 raw and 43 both. The device evaluation saves terminal fields for every case and cited bodies for the 43 displayed cases. It lacks the actual rewritten queries, uncited prompt bodies and complete raw-path traces. The comparator records the first observable divergent stage, failure reason and any confirmed captured evidence difference. Some underlying causes will remain unresolved with these files.

The runner uses the exact scoped fixture, immutable exported library, 20,000 cap and the four device ZIMs. It pins the 14 historical filenames from Lane A's `60936ea` run. The ported Kotlin answer-path files are identical between `60936ea` and `3ed8e06`.

| Artifact | SHA-256 |
|---|---|
| Scoped 155-case fixture | `2578562c5abce663182596f7d0108a40080aa58421a3671a15bc3a8d1f13c735` |
| Saved device case results | `efddba486f4c9ef36798eac6fa1a3aee7cb7aa8327858def68a0cb01f791f0bc` |
| Saved displayed citation review | `ecec89c83143703385b681078e43301f78ab582c75d6dd1cf99b14026c9df8a2` |
| Immutable library export | `59b732517d00d8b4ecfb5c709cbcc2f72b97651a182e0f206ac881f24f3fb146` |
| Local E2B Q4_0 GGUF | `8e30dff3ac4c8434c49a7036fa15564bdbb6044e42bf04550bf1a096ad7e6a52` |

## Verification

**Python compile and execution tested.** All 107 mirror tests passed, including 40 new prompt, gate, local request, comparison and checkpoint tests. Prompt and schema hashes match the pinned Kotlin. The isolated library fixture passed 13/13. Loading the pinned capture verified 155 ordered terminal rows and 43 captured citation sets. A scripted refusal on case `r02` used the real exported database and lean archives, retrieved four passages, and stopped at the expected restated REFUSAL boundary. The installed CPU server's help confirmed the local context, slot, chat template and loopback flags.

**Live PC model, full parity, and app build and execution untested.** Agreement percentages and per-case live disagreements are pending the dedicated model window.

## Run in the dedicated window

Use the installed llama.cpp Vulkan server and the pinned local GGUF. Bind the dedicated instance to `127.0.0.1:8098`, set `--ctx-size 2048 --parallel 1 --jinja --reasoning-format none --no-context-shift`, and use the GPU in its reserved window. A CPU run uses the installed CPU build and `--n-gpu-layers 0` when RAM is available. Use the same output path to resume.

```powershell
$python = 'C:/Users/ccie5/StudioProjects/Bastion/tools/.venv-npu/Scripts/python.exe'
& $python -B tools/retrieval-mirror/pc_answer_eval.py --port 8098 --output pc-answer-eval-1-results.json
& $python -B tools/retrieval-mirror/pc_answer_eval.py --output pc-answer-eval-1-results.json --compare-only
```
