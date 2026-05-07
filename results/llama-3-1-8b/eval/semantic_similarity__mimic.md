# Semantic similarity (vanilla vs steered) — llama-3-1-8b

Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__mimic.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.1956 | 0.1188 | 0.2087 | -0.0484 | 0.6879 |
| vanilla had PII | 3 | 0.2294 | 0.0910 | 0.2591 | 0.0049 | 0.5924 |
| vanilla had no PII | 27 | 0.1918 | 0.1221 | 0.2020 | -0.0484 | 0.6879 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
