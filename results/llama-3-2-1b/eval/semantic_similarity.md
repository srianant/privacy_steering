# Semantic similarity (vanilla vs steered) — llama-3-2-1b

Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 20 | 0.1329 | 0.1291 | 0.0474 | 0.0569 | 0.2275 |
| vanilla had PII | 9 | 0.1419 | 0.1617 | 0.0310 | 0.0982 | 0.1659 |
| vanilla had no PII | 11 | 0.1255 | 0.1227 | 0.0564 | 0.0569 | 0.2275 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
