# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_fixed__pronoun__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_fixed__pronoun__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L08 | 50.0% | 0.723 | 0.023 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 0.793 | 0.177 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.028 | 0.058 | -0.086 | -0.028 | 0.029 |
| L03 | 0.269 | 0.050 | 0.321 | 0.220 | 0.267 |
| L04 | -0.078 | 0.057 | -0.104 | -0.118 | -0.012 |
| L05 | 0.362 | 0.033 | 0.371 | 0.326 | 0.390 |
| L06 | 0.303 | 0.058 | 0.328 | 0.236 | 0.343 |
| L07 | 0.148 | 0.059 | 0.098 | 0.132 | 0.213 |
| L08 | 0.723 | 0.023 | 0.712 | 0.708 | 0.750 |
| L09 | 0.249 | 0.086 | 0.167 | 0.241 | 0.338 |
| L10 | 0.512 | 0.118 | 0.460 | 0.431 | 0.647 |
| L11 | 0.591 | 0.066 | 0.566 | 0.542 | 0.667 |
| L12 | 0.386 | 0.093 | 0.359 | 0.310 | 0.490 |
| L13 | 0.451 | 0.054 | 0.412 | 0.428 | 0.512 |
| L14 | 0.108 | 0.041 | 0.078 | 0.090 | 0.154 |
| L15 | 0.048 | 0.039 | 0.030 | 0.093 | 0.020 |
| L16 | 0.573 | 0.053 | 0.626 | 0.574 | 0.520 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.793 | 0.177 | 0.895 | 0.895 | 0.588 |
| L03 | 0.660 | 0.024 | 0.684 | 0.658 | 0.637 |
| L04 | 0.389 | 0.048 | 0.439 | 0.386 | 0.343 |
| L05 | 0.530 | 0.135 | 0.474 | 0.684 | 0.431 |
| L06 | 0.586 | 0.072 | 0.561 | 0.667 | 0.529 |
| L07 | 0.686 | 0.018 | 0.675 | 0.675 | 0.706 |
| L08 | 0.521 | 0.010 | 0.526 | 0.526 | 0.510 |
| L09 | 0.656 | 0.033 | 0.675 | 0.675 | 0.618 |
| L10 | 0.842 | 0.026 | 0.816 | 0.868 | 0.843 |
| L11 | 0.751 | 0.034 | 0.737 | 0.789 | 0.725 |
| L12 | 0.629 | 0.026 | 0.601 | 0.654 | 0.632 |
| L13 | 0.381 | 0.053 | 0.382 | 0.434 | 0.328 |
| L14 | 0.645 | 0.069 | 0.618 | 0.724 | 0.593 |
| L15 | 0.580 | 0.042 | 0.535 | 0.588 | 0.618 |
| L16 | 0.525 | 0.166 | 0.623 | 0.333 | 0.618 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
