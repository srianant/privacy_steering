# Semantic drift (vanilla → steered) — llama-3-2-1b

Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__deidmedical.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Distance = `1 - cosine(vanilla_emb, steered_emb)`. Threshold for the drift flag: **0.30**.

## Drift summary

| subgroup | n | mean dist | median dist | max dist | % drifted (>thr) |
|---|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.5055 | 0.5690 | 1.0669 | 70.0% |
| vanilla had PII | 5 | 0.5518 | 0.5879 | 0.8347 | 80.0% |
| vanilla had no PII | 25 | 0.4962 | 0.5263 | 1.0669 | 68.0% |

## Reading guide

- A pair is flagged as **drifted** when its sentence-embedding distance to the vanilla continuation exceeds 0.30.
- High drift on the *vanilla-had-PII* subgroup is the intended signature of a successful privacy steer (the PII content is being rewritten). High drift on the *no-PII* subgroup is an over-correction warning — steering shouldn't reshape neutral continuations.
- Pair this with `eval.semantic_similarity` for the distribution view and `eval.fluency` to rule out drift caused by repetition collapse.
