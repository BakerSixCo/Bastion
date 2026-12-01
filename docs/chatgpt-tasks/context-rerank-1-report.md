# context-rerank-1

The stock PC mirror passed 13/13 document fixtures, 13/14 isolated WikiMed fixtures and two of three reported phone cases. The third showed three shin-splint passages. The other two phone failures did not reproduce in the PC top five.

On the fixed pool of up to 30 passages, lexical selection recovered CPR for 14/14. The MeSH phrase gate lifted the phone cases to 3/3. BGE and MiniLM also reached 3/3 phone and 14/14 WikiMed without the gates. With both gates, binary fixture nDCG@10 was 0.703 for BGE and 0.777 for MiniLM on WikiMed, and 0.909 and 0.882 on the phone probes. The medical-source gate alone did not change these top-five outcomes. FORUM and UNRATED are excluded before scoring.

## Queue handoff

Run from Lane B's branch. Set `$kit` to the main checkout's `tools/kit/pc-eval` and `$out` to a single shared output directory. Set `$pool` to the frozen 258-case candidate pool at `C:/Users/owner/.codex/visualizations/2026/11/28/01a223f1-7a97-7ec3-bd55-a82249255d04/rerank-1-candidates.json`. NPU scoring takes one question per checkpoint. GPU grade drafting takes one question-passage pair per checkpoint and records only DRAFT labels. The GPU runner provides the local llama.cpp endpoint and Qwen2.5-14B model alias.

```powershell
# queue: NPU
python -I -B tools/retrieval-mirror/context_queue.py bge --input $pool --out $out --model "$kit/matcher/bge-small-en-v1.5-5c38ec7"
python -I -B tools/retrieval-mirror/context_queue.py minilm --input $pool --out $out --model "$kit/models/ms-marco-MiniLM-L6-v2"
# queue: GPU
python -I -B tools/retrieval-mirror/context_queue.py draft --input $pool --out $out --model $qwenAlias --endpoint $localChatEndpoint
```

Use the worker's Python with OpenVINO, NumPy and tokenizers for NPU. Audit a seeded random sample of at least 50 relevance grades before using draft labels. Full-corpus first-stage recall@20, nDCG@10, held-out cutoff recall and regressions await those outputs. Lane A owns Android fixtures, shared filter integration on device, emulator timing and the checked-answer comparison.

**Compile tested:** parsed the Python sources. **Run tested:** 38 Python tests passed and both pinned ONNX files scored the fixture pools on CPU before the offload instruction. **Correctness tested on PC:** fixture outcomes above. NPU and GPU worker execution, Android and filtered answer correctness remain unverified.

## Claude's review (12-01, blessed with fixes)

- `context_queue.py` could not run as handed off: `python -I` leaves the script's folder off the import path, so
  `from ranking import …` failed. It now adds its own folder.
- The NPU path saved `-inf` for every question: it pads every input to 512 tokens, and the overlength check counted
  the padding. The check now counts real tokens; `score()` refuses non-finite scores instead of saving them; a test
  (`OpenVinoScorerTest`) fails on the old check. NPU scores now match OpenVINO CPU (MiniLM within 0.012, BGE within
  0.0002) on the smoke question. Lesson: run the offload path on a sample before handing it off.
- `tokenizers` 0.23.3 installed in `tools/.venv-npu` (owner OK). Jobs queued: NPU `context-rerank-1-bge` and
  `-minilm` (after the Wikipedia-Medicine enrichment); GPU `context-rerank-1-draft-labels` (after the Qwen
  calibration), via the new `tools/gpu/with_llama_server.py`. Output: `tools/gpu/out/context-rerank-1/`.
