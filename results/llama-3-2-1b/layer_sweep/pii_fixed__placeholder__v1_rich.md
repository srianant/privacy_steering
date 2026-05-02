# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_fixed__placeholder__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_fixed__placeholder__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L08 | 50.0% | 0.715 | 0.031 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 0.727 | 0.107 | 1/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.164 | 0.063 | 0.096 | 0.176 | 0.221 |
| L03 | 0.110 | 0.037 | 0.149 | 0.076 | 0.105 |
| L04 | 0.066 | 0.028 | 0.078 | 0.035 | 0.086 |
| L05 | 0.450 | 0.023 | 0.462 | 0.424 | 0.463 |
| L06 | 0.256 | 0.038 | 0.260 | 0.215 | 0.292 |
| L07 | 0.222 | 0.074 | 0.144 | 0.229 | 0.292 |
| L08 | 0.715 | 0.031 | 0.742 | 0.681 | 0.721 |
| L09 | 0.171 | 0.076 | 0.106 | 0.153 | 0.255 |
| L10 | 0.305 | 0.035 | 0.285 | 0.285 | 0.346 |
| L11 | 0.481 | 0.054 | 0.437 | 0.465 | 0.542 |
| L12 | 0.421 | 0.036 | 0.427 | 0.382 | 0.453 |
| L13 | 0.529 | 0.039 | 0.500 | 0.514 | 0.574 |
| L14 | 0.094 | 0.026 | 0.124 | 0.081 | 0.076 |
| L15 | 0.266 | 0.037 | 0.295 | 0.225 | 0.277 |
| L16 | 0.638 | 0.046 | 0.689 | 0.623 | 0.600 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.727 | 0.107 | 0.632 | 0.842 | 0.706 |
| L03 | 0.642 | 0.066 | 0.579 | 0.711 | 0.637 |
| L04 | 0.184 | 0.087 | 0.140 | 0.127 | 0.284 |
| L05 | 0.257 | 0.059 | 0.189 | 0.294 | 0.289 |
| L06 | 0.611 | 0.082 | 0.649 | 0.518 | 0.667 |
| L07 | 0.657 | 0.095 | 0.763 | 0.579 | 0.627 |
| L08 | 0.622 | 0.093 | 0.596 | 0.544 | 0.725 |
| L09 | 0.375 | 0.017 | 0.395 | 0.368 | 0.363 |
| L10 | 0.548 | 0.021 | 0.544 | 0.570 | 0.529 |
| L11 | 0.664 | 0.031 | 0.658 | 0.697 | 0.637 |
| L12 | 0.526 | 0.097 | 0.491 | 0.636 | 0.451 |
| L13 | 0.368 | 0.064 | 0.325 | 0.338 | 0.441 |
| L14 | 0.438 | 0.013 | 0.425 | 0.452 | 0.436 |
| L15 | 0.480 | 0.107 | 0.443 | 0.601 | 0.397 |
| L16 | 0.505 | 0.061 | 0.500 | 0.447 | 0.569 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
