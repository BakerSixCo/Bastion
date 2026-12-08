### 1. Owner’s proposal
**Verdict: Reject.** The premise is wrong: BASTION already searches user documents via SQLite FTS4 passage retrieval, so AI is unnecessary. Generating answers from unverified user PDFs violates your zero-wrong-answer rule and invites **automation bias**—stressed users trust fluent summaries over checking originals. On-device 2–4B models failed 49–61% of answers and suffer **RAG faithfulness failures** (omitting warnings, fabricating steps). Use consistent **extractive passage retrieval** (verbatim excerpts, file/page provenance, missing-term flags) for both built-in cards and user files.

### 2. AI roles on the phone
- **a) Embedding ranking of verbatim passages — Test.** Clarify to the owner: embeddings never rewrite text; they only rank verbatim passages (**hybrid BM25 + dense retrieval**, e.g., **Reciprocal Rank Fusion**). *Conditions:* verbatim excerpts only, abstention floor, acceptable mobile RAM, battery, and on-phone PDF indexing speed. *Measure:* Recall@5, MRR, and **false-acceptance rate** on the 142 near-miss negatives plus an unseen holdout set (preventing tuning-set leakage), alongside on-device latency and memory benchmarks.
- **b) AI-generated answers from user documents — Drop.** Unacceptable safety risk; 2–4B models cannot meet safety-critical error bounds without human review. Keep generation strictly in debug builds.
- **c) Chat model picking one card for radio auto-answer — Drop.** Sending a wrong card over LoRa is a silent safety failure, and running a 2–4 GB LLM for shortlist selection breaks mobile resource engineering (OOMs, battery drain, cold-start latency). *Condition:* Use deterministic BM25 thresholds with strict abstention ("not covered"), or disable auto-answer. *Measure:* **selective classification (risk-coverage)** targeting near-zero wrong sends on near-miss and out-of-domain queries.
- **d) Speech in and out — Keep.** Essential for hands-free emergency use. *Conditions:* **human-in-the-loop** transcript confirmation before searching, no unconfirmed radio sends, TTS reads verbatim text with attribution. *Measure:* domain Word Error Rate (WER) under noise (wind, sirens), latency, and battery draw.

### 3. Shipping the 2–4 GB chat model in release builds
**Verdict: Reject.** Following **safety-critical minimalism** and mobile resource budgeting, unverified weights without a safe role must not ship. A 2–4 GB payload blocks installs on older phones, risks OOM crashes, and adds dead failure surface.

### 4. Recommended order of work
1. **Lock the lexical baseline:** Measure BM25 + abstention on the 142 near-miss negatives and a new unseen holdout set; freeze thresholds.
2. **Remove the 2–4 GB chat model** from release builds; enforce deterministic lexical matching or abstention for radio auto-answer.
3. **Ship the verbatim search UI** uniformly for built-in cards and user FTS4 passages, with noise-tested ASR confirmation.
4. **Optionally test EmbeddingGemma** offline (hybrid vs. BM25 on unseen and negative sets) and on-device (indexing speed, RAM, battery) before considering an optional download.
