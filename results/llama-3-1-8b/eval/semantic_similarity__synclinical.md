# Semantic similarity (vanilla vs steered) — llama-3-1-8b

Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__synclinical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.0708 | 0.0424 | 0.1177 | -0.0641 | 0.5201 |
| vanilla had PII | 21 | 0.0295 | 0.0144 | 0.0684 | -0.0641 | 0.1875 |
| vanilla had no PII | 9 | 0.1671 | 0.1280 | 0.1484 | -0.0090 | 0.5201 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
