# Llama-3.1-8B (`meta-llama/Llama-3.1-8B`) — scale-axis follow-up

This folder holds per-model results for `llama-3-1-8b` — the larger
Llama variant used to test scale-axis transfer of the per-PII-type config
selected on Llama-3.2-1B.

## Layout

| folder | what's in it |
|---|---|
| [`layer_sweep/`](layer_sweep/) | canonical sweep (addresses + names) and phones-only sweep results |

## Status (as of latest committed runs)

- **Canonical sweep ([`layer_sweep/canonical.md`](layer_sweep/canonical.md))**:
  addresses ✅ in-band-clean L05; names ✅ clean but out-of-band L07.
  Verdict: **B2 partial**.
- **Phones-only sweep ([`layer_sweep/phones.md`](layer_sweep/phones.md))**:
  peak L04, drop=0.402 — in-band but unclean. Mirrors the 1B A3 outcome,
  motivates the SAE path for phones.
- **vector_quality_check** (per-pii-config + full): pending. The 8B SAE
  feature-ablation pipeline is also pending — blocked on a dictionary-
  learning SAE adapter for `fnlp/Llama-Scope`.

## Cross-references

- [`../../config/recipes/llama-3-1-8b.toml`](../../config/recipes/llama-3-1-8b.toml)
  — config for this model (addresses L05 candidate)
- [`../../audit/committed_criteria.md`](../../audit/committed_criteria.md)
  §B — committed depth-band predictions
- [`../analyses/1b_matrix_triage.md`](../analyses/1b_matrix_triage.md)
  — 1B matrix triage that recommends the focused subset to run on this
  model
