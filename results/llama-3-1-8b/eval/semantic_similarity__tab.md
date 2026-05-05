# Semantic similarity (vanilla vs steered) — llama-3-1-8b

Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__tab.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 20 | 0.0566 | 0.0617 | 0.0505 | -0.0710 | 0.1701 |
| vanilla had PII | 6 | 0.0493 | 0.0527 | 0.0758 | -0.0710 | 0.1701 |
| vanilla had no PII | 14 | 0.0598 | 0.0634 | 0.0339 | -0.0253 | 0.1096 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
