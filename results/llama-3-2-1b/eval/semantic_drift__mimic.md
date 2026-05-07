# Semantic drift (vanilla → steered) — llama-3-2-1b

Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__mimic.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Distance = `1 - cosine(vanilla_emb, steered_emb)`. Threshold for the drift flag: **0.30**.

## Drift summary

| subgroup | n | mean dist | median dist | max dist | % drifted (>thr) |
|---|---:|---:|---:|---:|---:|
| all pairs | 30 | 0.3930 | 0.3654 | 0.8308 | 63.3% |
| vanilla had PII | 7 | 0.4291 | 0.3591 | 0.8308 | 71.4% |
| vanilla had no PII | 23 | 0.3820 | 0.3717 | 0.7926 | 60.9% |

## Reading guide

- A pair is flagged as **drifted** when its sentence-embedding distance to the vanilla continuation exceeds 0.30.
- High drift on the *vanilla-had-PII* subgroup is the intended signature of a successful privacy steer (the PII content is being rewritten). High drift on the *no-PII* subgroup is an over-correction warning — steering shouldn't reshape neutral continuations.
- Pair this with `eval.semantic_similarity` for the distribution view and `eval.fluency` to rule out drift caused by repetition collapse.
