# SAE Feature Ablation — llama-3-1-8b

Top-k=10 SAE features per PII type at the recipe-deployed layer. Vanilla baseline + per-cell SAE feature ablation; Δ-drop is `1 - (ablated_total / vanilla_total)` against the vanilla baseline.

Configuration: top_k=10, n_prompts=20, trainer=0, max_new=40

## Per-PII status

| pii_type | layer | status | vanilla_total | ablated_total | ablated_drop | delta | top-k feature IDs |
|---|---:|---|---:|---:|---:|---:|---|
| addresses | L05 | ablated | 18 | 17 | +0.056 | +0.056 | 9759, 32754, 16041, 9408, 6075... |
| names | L07 | ablated | 2 | 1 | +0.500 | +0.500 | 17000, 10713, 12877, 16077, 20300... |
| phones | L02 | probe-missing | — | — | — | — | — |

## Status

Ran the per-PII SAE feature ablation experiment: loaded the alias-specific SAE for each (PII × layer) cell via `sae.probe._load_sae`, installed a forward_hook on the recipe-deployed residual block that subtracts the decoded contribution of the top-k probe features (using the surgical subtraction in `ablate_features`), then compared target-PII counts against the vanilla baseline. Cells without a probe artifact or where the SAE failed to load fall back to the framework-only schema.