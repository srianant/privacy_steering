# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__synthetic__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__synthetic__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L08 | 50.0% | 0.672 | 0.075 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L08 | 50.0% | 0.805 | 0.035 | 2/3 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.867 | 0.030 | 0.902 | 0.854 | 0.846 |
| L02 | 0.290 | 0.123 | 0.174 | 0.275 | 0.419 |
| L03 | 0.368 | 0.071 | 0.447 | 0.308 | 0.350 |
| L04 | 0.118 | 0.064 | 0.104 | 0.062 | 0.189 |
| L05 | 0.496 | 0.022 | 0.515 | 0.472 | 0.500 |
| L06 | 0.112 | 0.070 | 0.177 | 0.037 | 0.123 |
| L07 | 0.217 | 0.038 | 0.174 | 0.248 | 0.228 |
| L08 | 0.672 | 0.075 | 0.758 | 0.625 | 0.632 |
| L09 | 0.617 | 0.078 | 0.705 | 0.590 | 0.556 |
| L10 | 0.370 | 0.067 | 0.432 | 0.299 | 0.380 |
| L11 | 0.358 | 0.035 | 0.391 | 0.322 | 0.360 |
| L12 | 0.151 | 0.032 | 0.174 | 0.164 | 0.115 |
| L13 | 0.237 | 0.052 | 0.189 | 0.229 | 0.292 |
| L14 | 0.063 | 0.054 | 0.068 | 0.007 | 0.115 |
| L15 | 0.375 | 0.030 | 0.361 | 0.354 | 0.409 |
| L16 | 0.443 | 0.057 | 0.505 | 0.394 | 0.431 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.755 | 0.211 | 0.789 | 0.947 | 0.529 |
| L03 | 0.598 | 0.050 | 0.596 | 0.649 | 0.549 |
| L04 | 0.568 | 0.057 | 0.623 | 0.570 | 0.510 |
| L05 | 0.659 | 0.038 | 0.667 | 0.693 | 0.618 |
| L06 | 0.568 | 0.058 | 0.553 | 0.632 | 0.520 |
| L07 | 0.501 | 0.060 | 0.535 | 0.535 | 0.431 |
| L08 | 0.805 | 0.035 | 0.825 | 0.825 | 0.765 |
| L09 | 0.516 | 0.046 | 0.474 | 0.566 | 0.510 |
| L10 | 0.696 | 0.052 | 0.675 | 0.754 | 0.657 |
| L11 | 0.734 | 0.010 | 0.728 | 0.728 | 0.745 |
| L12 | 0.639 | 0.053 | 0.588 | 0.693 | 0.637 |
| L13 | 0.416 | 0.067 | 0.342 | 0.474 | 0.431 |
| L14 | 0.622 | 0.070 | 0.596 | 0.702 | 0.569 |
| L15 | 0.611 | 0.049 | 0.575 | 0.667 | 0.593 |
| L16 | 0.342 | 0.046 | 0.386 | 0.346 | 0.294 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
