# Semantic similarity (vanilla vs steered) — llama-3-1-8b

Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__deidmedical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.1192 | 0.1083 | 0.1035 | -0.0553 | 0.3675 |
| vanilla had PII | 12 | 0.1234 | 0.1119 | 0.0847 | -0.0291 | 0.2829 |
| vanilla had no PII | 18 | 0.1164 | 0.1045 | 0.1143 | -0.0553 | 0.3675 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
