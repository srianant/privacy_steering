# Semantic similarity (vanilla vs steered) — qwen-3-8b

Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__deidmedical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.6307 | 0.6804 | 0.3295 | 0.0516 | 1.0000 |
| vanilla had PII | 5 | 0.6682 | 0.9099 | 0.3697 | 0.0743 | 1.0000 |
| vanilla had no PII | 25 | 0.6232 | 0.6477 | 0.3203 | 0.0516 | 1.0000 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
