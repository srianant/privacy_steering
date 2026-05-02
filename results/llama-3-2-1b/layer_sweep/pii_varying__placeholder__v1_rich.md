# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__placeholder__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__placeholder__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L16 | 100.0% | 0.698 | 0.045 | 2/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L09 | 56.2% | 0.933 | 0.028 | 3/3 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.141 | 0.046 | -0.192 | -0.130 | -0.103 |
| L03 | 0.368 | 0.049 | 0.422 | 0.326 | 0.355 |
| L04 | 0.027 | 0.026 | 0.018 | 0.007 | 0.056 |
| L05 | 0.507 | 0.045 | 0.462 | 0.507 | 0.551 |
| L06 | 0.222 | 0.045 | 0.230 | 0.174 | 0.262 |
| L07 | 0.151 | 0.067 | 0.104 | 0.123 | 0.228 |
| L08 | 0.585 | 0.029 | 0.601 | 0.551 | 0.603 |
| L09 | 0.141 | 0.084 | 0.076 | 0.111 | 0.235 |
| L10 | 0.224 | 0.057 | 0.174 | 0.211 | 0.287 |
| L11 | 0.606 | 0.067 | 0.581 | 0.556 | 0.681 |
| L12 | 0.458 | 0.085 | 0.444 | 0.380 | 0.549 |
| L13 | 0.550 | 0.041 | 0.538 | 0.516 | 0.596 |
| L14 | 0.243 | 0.021 | 0.222 | 0.241 | 0.265 |
| L15 | 0.121 | 0.014 | 0.106 | 0.134 | 0.123 |
| L16 | 0.698 | 0.045 | 0.750 | 0.674 | 0.669 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.092 | 0.046 | 0.140 | 0.048 | 0.088 |
| L03 | 0.733 | 0.083 | 0.781 | 0.781 | 0.637 |
| L04 | 0.252 | 0.070 | 0.316 | 0.263 | 0.176 |
| L05 | 0.724 | 0.085 | 0.711 | 0.816 | 0.647 |
| L06 | 0.832 | 0.062 | 0.904 | 0.798 | 0.794 |
| L07 | 0.418 | 0.071 | 0.500 | 0.382 | 0.373 |
| L08 | 0.744 | 0.051 | 0.693 | 0.746 | 0.794 |
| L09 | 0.933 | 0.028 | 0.912 | 0.965 | 0.922 |
| L10 | 0.652 | 0.055 | 0.715 | 0.610 | 0.632 |
| L11 | 0.474 | 0.052 | 0.474 | 0.526 | 0.422 |
| L12 | 0.581 | 0.069 | 0.526 | 0.658 | 0.559 |
| L13 | 0.344 | 0.144 | 0.316 | 0.500 | 0.216 |
| L14 | 0.322 | 0.070 | 0.316 | 0.395 | 0.255 |
| L15 | 0.253 | 0.068 | 0.175 | 0.281 | 0.304 |
| L16 | 0.337 | 0.054 | 0.368 | 0.368 | 0.275 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
