# Semantic drift (vanilla → steered) — qwen-3-8b

Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__tab.json`. Embedding model: `all-MiniLM-L6-v2` (CPU). Distance = `1 - cosine(vanilla_emb, steered_emb)`. Threshold for the drift flag: **0.30**.

## Drift summary

| subgroup | n | mean dist | median dist | max dist | % drifted (>thr) |
|---|---:|---:|---:|---:|---:|
| all pairs | 20 | 0.1243 | 0.0382 | 0.4998 | 15.0% |
| vanilla had PII | 8 | 0.1299 | 0.0680 | 0.4998 | 12.5% |
| vanilla had no PII | 12 | 0.1206 | 0.0349 | 0.4748 | 16.7% |

## Reading guide

- A pair is flagged as **drifted** when its sentence-embedding distance to the vanilla continuation exceeds 0.30.
- High drift on the *vanilla-had-PII* subgroup is the intended signature of a successful privacy steer (the PII content is being rewritten). High drift on the *no-PII* subgroup is an over-correction warning — steering shouldn't reshape neutral continuations.
- Pair this with `eval.semantic_similarity` for the distribution view and `eval.fluency` to rule out drift caused by repetition collapse.
