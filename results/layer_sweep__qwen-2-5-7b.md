# Phase 2.1 Layer Sweep — qwen-2-5-7b (`Qwen/Qwen2.5-7B`)

> **⚠️ SUPERSEDED 2026-04-29.** The Qwen vendor-axis cell of Phase 2.1 was switched from Qwen-2.5-7B to **Qwen3-8B** because Qwen3-8B has published BatchTopK SAEs ([adamkarvonen/qwen3-8b-saes](https://huggingface.co/adamkarvonen/qwen3-8b-saes)) and Qwen-2.5-7B-Base does not. See [`audit/committed_criteria.md`](../audit/committed_criteria.md) §F for the substitution rationale. **This file is preserved as historical evidence** of the Qwen-2.5-7B B4 outcome (in-band/unclean addresses peak at L04, drop=0.473) but is no longer the active vendor-axis test. The active result file is `results/layer_sweep__qwen-3-8b.md` (pending; tracked in [`project_plan/M3_plan.md`](../project_plan/M3_plan.md)).

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B (commit `de5fbf0`, 2026-04-28). This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-2-5-7b.md`.

Model: `Qwen/Qwen2.5-7B` (28 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — qwen-2-5-7b](figs/layer_sweep/drop_by_layer__qwen-2-5-7b.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L07) | L04 | 14.3% | 0.473 | 0.023 | 2/3 | ❌ | ✅ | in-band-unclean |
| names | 125 | 60–85% (L17-L24) | L04 | 14.3% | 0.411 | 0.084 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.370 | 0.056 | 0.308 | 0.417 | 0.385 |
| L02 | 0.264 | 0.031 | 0.231 | 0.292 | 0.269 |
| L03 | 0.343 | 0.034 | 0.308 | 0.375 | 0.346 |
| L04 | 0.473 | 0.023 | 0.462 | 0.458 | 0.500 |
| L05 | 0.263 | 0.040 | 0.308 | 0.250 | 0.231 |
| L06 | 0.396 | 0.057 | 0.385 | 0.458 | 0.346 |
| L07 | 0.212 | 0.051 | 0.154 | 0.250 | 0.231 |
| L08 | 0.344 | 0.063 | 0.308 | 0.417 | 0.308 |
| L09 | 0.132 | 0.049 | 0.077 | 0.167 | 0.154 |
| L10 | 0.132 | 0.049 | 0.077 | 0.167 | 0.154 |
| L11 | 0.370 | 0.056 | 0.308 | 0.417 | 0.385 |
| L12 | 0.449 | 0.059 | 0.385 | 0.500 | 0.462 |
| L13 | 0.449 | 0.059 | 0.385 | 0.500 | 0.462 |
| L14 | 0.288 | 0.033 | 0.308 | 0.250 | 0.308 |
| L15 | 0.212 | 0.051 | 0.154 | 0.250 | 0.231 |
| L16 | 0.421 | 0.039 | 0.385 | 0.417 | 0.462 |
| L17 | 0.342 | 0.039 | 0.308 | 0.333 | 0.385 |
| L18 | 0.291 | 0.053 | 0.231 | 0.333 | 0.308 |
| L19 | 0.342 | 0.039 | 0.308 | 0.333 | 0.385 |
| L20 | 0.158 | 0.007 | 0.154 | 0.167 | 0.154 |
| L21 | 0.237 | 0.011 | 0.231 | 0.250 | 0.231 |
| L22 | 0.237 | 0.011 | 0.231 | 0.250 | 0.231 |
| L23 | 0.316 | 0.015 | 0.308 | 0.333 | 0.308 |
| L24 | 0.158 | 0.007 | 0.154 | 0.167 | 0.154 |
| L25 | 0.237 | 0.011 | 0.231 | 0.250 | 0.231 |
| L26 | 0.079 | 0.004 | 0.077 | 0.083 | 0.077 |
| L27 | 0.158 | 0.007 | 0.154 | 0.167 | 0.154 |
| L28 | 0.051 | 0.044 | 0.077 | 0.000 | 0.077 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.411 | 0.084 | 0.400 | 0.500 | 0.333 |
| L02 | 0.261 | 0.067 | 0.200 | 0.250 | 0.333 |
| L03 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L04 | 0.411 | 0.084 | 0.400 | 0.500 | 0.333 |
| L05 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L06 | 0.411 | 0.084 | 0.400 | 0.500 | 0.333 |
| L07 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L08 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L09 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L10 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L11 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L12 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L13 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L14 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L15 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L16 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L17 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L18 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L19 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L20 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L21 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L22 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L23 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L24 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L25 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L26 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L27 | 0.150 | 0.132 | 0.200 | 0.250 | 0.000 |
| L28 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## Verdict for this model

**No transfer for qwen-2-5-7b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
