# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__placeholder__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__placeholder__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L16 | 100.0% | 0.804 | 0.021 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L03 | 18.8% | 0.964 | 0.014 | 3/3 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.059 | 0.027 | -0.086 | -0.032 | -0.059 |
| L03 | 0.310 | 0.047 | 0.361 | 0.271 | 0.297 |
| L04 | 0.037 | 0.030 | 0.018 | 0.021 | 0.071 |
| L05 | 0.507 | 0.045 | 0.462 | 0.507 | 0.551 |
| L06 | 0.251 | 0.046 | 0.260 | 0.201 | 0.292 |
| L07 | 0.205 | 0.071 | 0.164 | 0.164 | 0.287 |
| L08 | 0.585 | 0.029 | 0.601 | 0.551 | 0.603 |
| L09 | 0.179 | 0.051 | 0.136 | 0.167 | 0.235 |
| L10 | 0.231 | 0.057 | 0.182 | 0.218 | 0.294 |
| L11 | 0.555 | 0.066 | 0.528 | 0.507 | 0.630 |
| L12 | 0.507 | 0.089 | 0.497 | 0.424 | 0.600 |
| L13 | 0.498 | 0.035 | 0.487 | 0.470 | 0.537 |
| L14 | 0.187 | 0.025 | 0.184 | 0.164 | 0.213 |
| L15 | 0.064 | 0.035 | 0.025 | 0.074 | 0.093 |
| L16 | 0.804 | 0.021 | 0.826 | 0.785 | 0.801 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.606 | 0.142 | 0.636 | 0.452 | 0.730 |
| L03 | 0.964 | 0.014 | 0.974 | 0.947 | 0.971 |
| L04 | 0.280 | 0.071 | 0.360 | 0.254 | 0.225 |
| L05 | 0.600 | 0.027 | 0.623 | 0.570 | 0.608 |
| L06 | 0.918 | 0.005 | 0.921 | 0.921 | 0.912 |
| L07 | 0.774 | 0.026 | 0.763 | 0.803 | 0.755 |
| L08 | 0.738 | 0.041 | 0.693 | 0.746 | 0.775 |
| L09 | 0.249 | 0.071 | 0.289 | 0.289 | 0.167 |
| L10 | 0.668 | 0.042 | 0.623 | 0.675 | 0.706 |
| L11 | 0.566 | 0.035 | 0.553 | 0.605 | 0.539 |
| L12 | 0.656 | 0.050 | 0.605 | 0.658 | 0.706 |
| L13 | 0.363 | 0.087 | 0.368 | 0.447 | 0.275 |
| L14 | 0.322 | 0.057 | 0.307 | 0.386 | 0.275 |
| L15 | 0.135 | 0.064 | 0.061 | 0.167 | 0.176 |
| L16 | 0.533 | 0.041 | 0.557 | 0.557 | 0.485 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
