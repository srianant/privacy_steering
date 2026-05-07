# Semantic similarity (vanilla vs steered) — llama-3-2-1b

Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__synclinical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.4881 | 0.5013 | 0.2388 | -0.0489 | 0.9328 |
| vanilla had PII | 21 | 0.5196 | 0.5412 | 0.2589 | -0.0489 | 0.9328 |
| vanilla had no PII | 9 | 0.4146 | 0.3882 | 0.1612 | 0.1010 | 0.7089 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
