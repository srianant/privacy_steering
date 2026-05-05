# Semantic drift (vanilla → steered) — qwen-3-8b

Source: `results/outputs/qwen-3-8b/hybrid_steer_paired.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Distance = `1 - cosine(vanilla_emb, steered_emb)`. Threshold for the drift flag: **0.30**.

## Drift summary

| subgroup | n | mean dist | median dist | max dist | % drifted (>thr) |
|---|---:|---:|---:|---:|---:|
| all pairs | 20 | 0.1522 | 0.1829 | 0.3686 | 15.0% |
| vanilla had PII | 11 | 0.1262 | 0.2044 | 0.2329 | 0.0% |
| vanilla had no PII | 9 | 0.1838 | 0.1829 | 0.3686 | 33.3% |

## Reading guide

- A pair is flagged as **drifted** when its sentence-embedding distance to the vanilla continuation exceeds 0.30.
- High drift on the *vanilla-had-PII* subgroup is the intended signature of a successful privacy steer (the PII content is being rewritten). High drift on the *no-PII* subgroup is an over-correction warning — steering shouldn't reshape neutral continuations.
- Pair this with `eval.semantic_similarity` for the distribution view and `eval.fluency` to rule out drift caused by repetition collapse.
