# Semantic similarity (vanilla vs steered) — llama-3-1-8b

Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 20 | 0.0633 | 0.0455 | 0.0741 | -0.0810 | 0.1372 |
| vanilla had PII | 9 | 0.0304 | 0.0440 | 0.0859 | -0.0810 | 0.1282 |
| vanilla had no PII | 11 | 0.0903 | 0.1308 | 0.0481 | 0.0328 | 0.1372 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
