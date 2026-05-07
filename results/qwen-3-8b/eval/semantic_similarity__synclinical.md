# Semantic similarity (vanilla vs steered) — qwen-3-8b

Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__synclinical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.6067 | 0.6883 | 0.3317 | -0.0547 | 1.0000 |
| vanilla had PII | 19 | 0.6415 | 0.7051 | 0.3170 | -0.0271 | 1.0000 |
| vanilla had no PII | 11 | 0.5467 | 0.6127 | 0.3474 | -0.0547 | 1.0000 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
