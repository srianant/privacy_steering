# Semantic similarity (vanilla vs steered) — llama-3-2-1b

Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__mimic.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.6070 | 0.6346 | 0.2475 | 0.1692 | 1.0000 |
| vanilla had PII | 7 | 0.5709 | 0.6409 | 0.2351 | 0.1692 | 0.9384 |
| vanilla had no PII | 23 | 0.6180 | 0.6283 | 0.2501 | 0.2074 | 1.0000 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
