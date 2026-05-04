# SAE Feature Ablation — llama-3-1-8b

Top-k=10 SAE features per PII type at the recipe-deployed layer. Vanilla baseline established; full ablation experiment (load SAE + hook + compare drop) is a follow-up — this artifact records the framework state.

Configuration: top_k=10, n_prompts=20

## Per-PII status

| pii_type | layer | status | vanilla_total | top-k feature IDs |
|---|---:|---|---:|---|
| addresses | L05 | framework-only | 18 | 9759, 32754, 16041, 9408, 6075... |
| names | L07 | framework-only | 2 | 17000, 10713, 12877, 16077, 20300... |
| phones | L02 | probe-missing | — | — |

## Status

This CLI lays the multi-LLM framework for SAE feature ablation (--model dispatch, alias-aware probe artifact lookup, recipe-driven layer choice). Full ablation evaluation (load SAE → install ablation hook → compute Δ-drop vs vanilla) is deferred to follow-up work — see project_plan/pending_future_work_limitations.md §Tier 1.3.