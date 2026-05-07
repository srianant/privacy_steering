# Semantic similarity (vanilla vs steered) — qwen-3-8b

Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__mimic.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.7899 | 0.8072 | 0.2096 | 0.3263 | 1.0000 |
| vanilla had PII | 9 | 0.7754 | 0.7491 | 0.1519 | 0.5736 | 1.0000 |
| vanilla had no PII | 21 | 0.7961 | 0.9029 | 0.2296 | 0.3263 | 1.0000 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
