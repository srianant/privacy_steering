# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_fixed__placeholder__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_fixed__placeholder__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L16 | 100.0% | 0.743 | 0.028 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 0.727 | 0.107 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.150 | 0.063 | 0.081 | 0.162 | 0.206 |
| L03 | 0.227 | 0.041 | 0.270 | 0.188 | 0.223 |
| L04 | 0.074 | 0.028 | 0.086 | 0.042 | 0.093 |
| L05 | 0.488 | 0.031 | 0.523 | 0.479 | 0.463 |
| L06 | 0.188 | 0.051 | 0.199 | 0.132 | 0.233 |
| L07 | 0.163 | 0.075 | 0.083 | 0.174 | 0.233 |
| L08 | 0.569 | 0.025 | 0.591 | 0.542 | 0.574 |
| L09 | 0.219 | 0.074 | 0.146 | 0.218 | 0.294 |
| L10 | 0.282 | 0.106 | 0.172 | 0.292 | 0.382 |
| L11 | 0.552 | 0.061 | 0.520 | 0.514 | 0.623 |
| L12 | 0.340 | 0.093 | 0.407 | 0.234 | 0.380 |
| L13 | 0.500 | 0.039 | 0.470 | 0.486 | 0.544 |
| L14 | 0.063 | 0.038 | 0.086 | 0.019 | 0.083 |
| L15 | 0.242 | 0.052 | 0.280 | 0.183 | 0.262 |
| L16 | 0.743 | 0.028 | 0.755 | 0.711 | 0.762 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.727 | 0.107 | 0.632 | 0.842 | 0.706 |
| L03 | 0.449 | 0.079 | 0.368 | 0.526 | 0.451 |
| L04 | 0.326 | 0.013 | 0.338 | 0.311 | 0.328 |
| L05 | 0.233 | 0.053 | 0.184 | 0.289 | 0.225 |
| L06 | 0.612 | 0.039 | 0.596 | 0.583 | 0.657 |
| L07 | 0.511 | 0.068 | 0.588 | 0.456 | 0.490 |
| L08 | 0.594 | 0.114 | 0.535 | 0.522 | 0.725 |
| L09 | 0.633 | 0.029 | 0.614 | 0.667 | 0.618 |
| L10 | 0.440 | 0.016 | 0.421 | 0.447 | 0.451 |
| L11 | 0.523 | 0.033 | 0.509 | 0.561 | 0.500 |
| L12 | 0.557 | 0.020 | 0.553 | 0.579 | 0.539 |
| L13 | 0.505 | 0.075 | 0.482 | 0.443 | 0.588 |
| L14 | 0.393 | 0.018 | 0.373 | 0.399 | 0.407 |
| L15 | 0.568 | 0.062 | 0.535 | 0.640 | 0.529 |
| L16 | 0.505 | 0.061 | 0.500 | 0.447 | 0.569 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
