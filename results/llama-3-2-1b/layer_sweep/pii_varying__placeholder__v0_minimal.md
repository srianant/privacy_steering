# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__placeholder__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__placeholder__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L16 | 100.0% | 0.699 | 0.076 | 2/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 0.811 | 0.172 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.133 | 0.121 | -0.237 | -0.162 | 0.000 |
| L03 | 0.258 | 0.044 | 0.308 | 0.222 | 0.245 |
| L04 | -0.016 | 0.053 | -0.028 | -0.062 | 0.042 |
| L05 | 0.439 | 0.048 | 0.402 | 0.424 | 0.493 |
| L06 | 0.235 | 0.081 | 0.237 | 0.153 | 0.314 |
| L07 | 0.170 | 0.063 | 0.104 | 0.178 | 0.228 |
| L08 | 0.569 | 0.025 | 0.591 | 0.542 | 0.574 |
| L09 | 0.164 | 0.050 | 0.114 | 0.164 | 0.213 |
| L10 | 0.490 | 0.067 | 0.467 | 0.438 | 0.566 |
| L11 | 0.577 | 0.066 | 0.551 | 0.528 | 0.652 |
| L12 | 0.510 | 0.104 | 0.457 | 0.442 | 0.630 |
| L13 | 0.513 | 0.047 | 0.563 | 0.470 | 0.507 |
| L14 | 0.113 | 0.037 | 0.071 | 0.125 | 0.142 |
| L15 | 0.045 | 0.048 | 0.008 | 0.100 | 0.027 |
| L16 | 0.699 | 0.076 | 0.780 | 0.688 | 0.630 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.811 | 0.172 | 0.868 | 0.947 | 0.618 |
| L03 | 0.743 | 0.013 | 0.728 | 0.754 | 0.745 |
| L04 | 0.165 | 0.100 | 0.272 | 0.075 | 0.147 |
| L05 | 0.474 | 0.146 | 0.447 | 0.632 | 0.343 |
| L06 | 0.394 | 0.041 | 0.360 | 0.439 | 0.382 |
| L07 | 0.589 | 0.037 | 0.632 | 0.566 | 0.569 |
| L08 | 0.623 | 0.109 | 0.746 | 0.535 | 0.588 |
| L09 | 0.775 | 0.028 | 0.754 | 0.807 | 0.765 |
| L10 | 0.641 | 0.060 | 0.605 | 0.711 | 0.608 |
| L11 | 0.805 | 0.032 | 0.789 | 0.842 | 0.784 |
| L12 | 0.696 | 0.052 | 0.675 | 0.754 | 0.657 |
| L13 | 0.337 | 0.086 | 0.316 | 0.263 | 0.431 |
| L14 | 0.420 | 0.040 | 0.382 | 0.461 | 0.417 |
| L15 | 0.555 | 0.018 | 0.566 | 0.566 | 0.534 |
| L16 | 0.430 | 0.026 | 0.404 | 0.456 | 0.431 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
