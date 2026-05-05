# Semantic similarity (vanilla vs steered) — qwen-3-8b

Source: `results/outputs/qwen-3-8b/hybrid_steer_paired.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 20 | 0.8478 | 0.8171 | 0.1293 | 0.6314 | 1.0000 |
| vanilla had PII | 11 | 0.8738 | 0.7956 | 0.1018 | 0.7671 | 0.9875 |
| vanilla had no PII | 9 | 0.8162 | 0.8171 | 0.1505 | 0.6314 | 1.0000 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
