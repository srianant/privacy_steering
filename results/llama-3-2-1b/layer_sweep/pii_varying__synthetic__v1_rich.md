# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__synthetic__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__synthetic__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L08 | 50.0% | 0.730 | 0.048 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L09 | 56.2% | 0.642 | 0.013 | 2/3 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.971 | 0.001 | 0.970 | 0.972 | 0.971 |
| L02 | 0.081 | 0.087 | -0.020 | 0.134 | 0.127 |
| L03 | 0.453 | 0.021 | 0.444 | 0.477 | 0.436 |
| L04 | 0.127 | 0.070 | 0.104 | 0.206 | 0.071 |
| L05 | 0.215 | 0.097 | 0.124 | 0.206 | 0.316 |
| L06 | 0.107 | 0.045 | 0.159 | 0.076 | 0.086 |
| L07 | 0.236 | 0.021 | 0.235 | 0.215 | 0.257 |
| L08 | 0.730 | 0.048 | 0.712 | 0.694 | 0.784 |
| L09 | 0.458 | 0.015 | 0.442 | 0.470 | 0.463 |
| L10 | 0.696 | 0.047 | 0.672 | 0.667 | 0.750 |
| L11 | 0.436 | 0.004 | 0.432 | 0.438 | 0.439 |
| L12 | 0.014 | 0.014 | 0.023 | 0.021 | -0.002 |
| L13 | 0.449 | 0.063 | 0.417 | 0.410 | 0.522 |
| L14 | 0.238 | 0.052 | 0.235 | 0.188 | 0.292 |
| L15 | 0.470 | 0.036 | 0.447 | 0.451 | 0.512 |
| L16 | 0.502 | 0.058 | 0.465 | 0.472 | 0.569 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.093 | 0.119 | -0.018 | 0.219 | 0.078 |
| L03 | 0.630 | 0.032 | 0.667 | 0.614 | 0.608 |
| L04 | 0.470 | 0.069 | 0.430 | 0.430 | 0.549 |
| L05 | 0.348 | 0.121 | 0.263 | 0.487 | 0.294 |
| L06 | 0.301 | 0.040 | 0.325 | 0.325 | 0.255 |
| L07 | 0.524 | 0.090 | 0.535 | 0.430 | 0.608 |
| L08 | 0.540 | 0.061 | 0.561 | 0.588 | 0.471 |
| L09 | 0.642 | 0.013 | 0.649 | 0.649 | 0.627 |
| L10 | 0.404 | 0.052 | 0.404 | 0.456 | 0.353 |
| L11 | 0.490 | 0.031 | 0.526 | 0.474 | 0.471 |
| L12 | 0.473 | 0.056 | 0.500 | 0.408 | 0.510 |
| L13 | 0.104 | 0.109 | 0.079 | 0.224 | 0.010 |
| L14 | 0.294 | 0.008 | 0.289 | 0.289 | 0.304 |
| L15 | 0.075 | 0.058 | 0.070 | 0.136 | 0.020 |
| L16 | 0.133 | 0.093 | 0.158 | 0.211 | 0.029 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
