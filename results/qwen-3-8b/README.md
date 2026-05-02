# Qwen3-8B (`Qwen/Qwen3-8B-Base`) — vendor-axis follow-up

Placeholder. Vendor-axis transfer testing is not yet executed for this
model. When it lands, results follow the same per-pipeline subfolder
convention as [`../llama-3-2-1b/`](../llama-3-2-1b/).

## Status

- Vectors and tone activations: pending extraction.
- Layer-sweep / vector_quality_check / SAE: not started.
- SAE adapter for `adamkarvonen/qwen3-8b-saes` (BatchTopK via
  `dictionary_learning`) is the engineering blocker for SAE work.

## Cross-references

- [`../../config/recipes/qwen-3-8b.toml`](../../config/recipes/qwen-3-8b.toml)
  — placeholder config
- [`../../audit/committed_criteria.md`](../../audit/committed_criteria.md)
  §F — Qwen3-8B caveats (attention-sink filter + sparse SAE coverage)
- [`../analyses/1b_matrix_triage.md`](../analyses/1b_matrix_triage.md)
  — 1B-derived candidate cells to run on this model first
