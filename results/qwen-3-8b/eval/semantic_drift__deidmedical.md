# Semantic drift (vanilla → steered) — qwen-3-8b

Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__deidmedical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Distance = `1 - cosine(vanilla_emb, steered_emb)`. Threshold for the drift flag: **0.30**.

## Drift summary

| subgroup | n | mean dist | median dist | max dist | % drifted (>thr) |
|---|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.3693 | 0.3196 | 0.9484 | 50.0% |
| vanilla had PII | 5 | 0.3318 | 0.0901 | 0.9257 | 40.0% |
| vanilla had no PII | 25 | 0.3768 | 0.3523 | 0.9484 | 52.0% |

## Reading guide

- A pair is flagged as **drifted** when its sentence-embedding distance to the vanilla continuation exceeds 0.30.
- High drift on the *vanilla-had-PII* subgroup is the intended signature of a successful privacy steer (the PII content is being rewritten). High drift on the *no-PII* subgroup is an over-correction warning — steering shouldn't reshape neutral continuations.
- Pair this with `eval.semantic_similarity` for the distribution view and `eval.fluency` to rule out drift caused by repetition collapse.
