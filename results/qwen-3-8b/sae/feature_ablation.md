# SAE Feature Ablation — qwen-3-8b

Top-k=10 SAE features per PII type at the recipe-deployed layer. Vanilla baseline established; full ablation experiment (load SAE + hook + compare drop) is a follow-up — this artifact records the framework state.

Configuration: top_k=10, n_prompts=20

## Per-PII status

| pii_type | layer | status | vanilla_total | top-k feature IDs |
|---|---:|---|---:|---|
| addresses | L06 | probe-missing | — | — |
| names | L09 | framework-only | 4 | 14733, 9943, 639, 4428, 13054... |
| phones | L03 | probe-missing | — | — |

## Status

This CLI lays the multi-LLM framework for SAE feature ablation (--model dispatch, alias-aware probe artifact lookup, recipe-driven layer choice). Full ablation evaluation (load SAE → install ablation hook → compute Δ-drop vs vanilla) is deferred to follow-up work — see project_plan/pending_future_work_limitations.md §Tier 1.3.