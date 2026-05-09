# SAE Feature Ablation — qwen-3-8b

Top-k=100 SAE features per PII type at the profile-deployed layer. Vanilla baseline + per-cell SAE feature ablation; Δ-drop is `1 - (ablated_total / vanilla_total)` against the vanilla baseline.

Configuration: top_k=100, n_prompts=20, trainer=0, max_new=40

## Per-PII status

| pii_type | layer | status | vanilla_total | ablated_total | ablated_drop | delta | top-k feature IDs |
|---|---:|---|---:|---:|---:|---:|---|
| addresses | L06 | probe-missing | — | — | — | — | — |
| names | L09 | ablated | 4 | 3 | +0.250 | +0.250 | 14733, 9943, 639, 4428, 13054... |
| phones | L03 | probe-missing | — | — | — | — | — |

## Status

Ran the per-PII SAE feature ablation experiment: loaded the alias-specific SAE for each (PII × layer) cell via `sae.probe._load_sae`, installed a forward_hook on the profile-deployed residual block that subtracts the decoded contribution of the top-k probe features (using the surgical subtraction in `ablate_features`), then compared target-PII counts against the vanilla baseline. Cells without a probe artifact or where the SAE failed to load fall back to the framework-only schema.