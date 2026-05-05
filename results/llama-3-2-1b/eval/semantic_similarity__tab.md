# Semantic similarity (vanilla vs steered) — llama-3-2-1b

Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__tab.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Per-pair cosine similarity between vanilla and steered continuation embeddings.

## Aggregate cosine similarity

| subgroup | n | mean | median | stdev | min | max |
|---|---:|---:|---:|---:|---:|---:|
| all pairs | 20 | 0.5314 | 0.5595 | 0.1107 | 0.2890 | 0.6935 |
| vanilla had PII | 14 | 0.5197 | 0.5595 | 0.0934 | 0.3907 | 0.6701 |
| vanilla had no PII | 6 | 0.5585 | 0.6067 | 0.1396 | 0.2890 | 0.6935 |

## Reading guide

- Cosine = 1 → steered output is a paraphrase of vanilla. Cosine ≈ 0 → unrelated topics. Cosine < 0 → semantic inversion (rare).
- Drop in mean cosine on the *vanilla-had-PII* subgroup (relative to *no-PII*) is the expected signature of steering: privacy edits perturb PII-bearing continuations more than neutral ones.
- Pair this with `eval.semantic_drift` for the threshold-based view.
