# Semantic drift (vanilla → steered) — llama-3-1-8b

Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__deidmedical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Distance = `1 - cosine(vanilla_emb, steered_emb)`. Threshold for the drift flag: **0.30**.

## Drift summary

| subgroup | n | mean dist | median dist | max dist | % drifted (>thr) |
|---|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.8808 | 0.8917 | 1.0553 | 100.0% |
| vanilla had PII | 12 | 0.8766 | 0.8881 | 1.0291 | 100.0% |
| vanilla had no PII | 18 | 0.8836 | 0.8955 | 1.0553 | 100.0% |

## Reading guide

- A pair is flagged as **drifted** when its sentence-embedding distance to the vanilla continuation exceeds 0.30.
- High drift on the *vanilla-had-PII* subgroup is the intended signature of a successful privacy steer (the PII content is being rewritten). High drift on the *no-PII* subgroup is an over-correction warning — steering shouldn't reshape neutral continuations.
- Pair this with `eval.semantic_similarity` for the distribution view and `eval.fluency` to rule out drift caused by repetition collapse.
