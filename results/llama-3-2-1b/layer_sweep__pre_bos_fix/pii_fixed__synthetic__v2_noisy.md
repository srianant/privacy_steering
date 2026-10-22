# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_fixed__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_fixed__synthetic__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L10 | 62.5% | 0.498 | 0.030 | 3/3 | ❌ | ❌ | out-of-band-unclean |
| names | 125 | 60–85% (L10-L14) | L09 | 56.2% | 0.352 | 0.001 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | -0.070 | 0.377 | 0.364 | -0.250 | -0.324 |
| L01 | 0.806 | 0.067 | 0.758 | 0.778 | 0.882 |
| L02 | 0.229 | 0.032 | 0.222 | 0.264 | 0.201 |
| L03 | -0.020 | 0.111 | -0.146 | 0.028 | 0.059 |
| L04 | -0.216 | 0.115 | -0.341 | -0.192 | -0.115 |
| L05 | -0.028 | 0.138 | -0.157 | -0.046 | 0.118 |
| L06 | -0.217 | 0.040 | -0.225 | -0.174 | -0.252 |
| L07 | 0.230 | 0.008 | 0.237 | 0.222 | 0.230 |
| L08 | -0.204 | 0.064 | -0.131 | -0.231 | -0.250 |
| L09 | 0.402 | 0.096 | 0.503 | 0.391 | 0.311 |
| L10 | 0.498 | 0.030 | 0.528 | 0.498 | 0.468 |
| L11 | 0.483 | 0.050 | 0.530 | 0.486 | 0.431 |
| L12 | 0.268 | 0.062 | 0.303 | 0.306 | 0.196 |
| L13 | 0.422 | 0.006 | 0.429 | 0.421 | 0.417 |
| L14 | 0.218 | 0.061 | 0.288 | 0.171 | 0.196 |
| L15 | 0.296 | 0.004 | 0.298 | 0.292 | 0.299 |
| L16 | 0.224 | 0.051 | 0.283 | 0.204 | 0.186 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.963 | 0.032 | 0.947 | 1.000 | 0.941 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.057 | 0.146 | 0.193 | 0.075 | -0.098 |
| L03 | 0.002 | 0.083 | -0.061 | 0.096 | -0.029 |
| L04 | 0.164 | 0.054 | 0.105 | 0.211 | 0.176 |
| L05 | 0.180 | 0.175 | 0.066 | 0.382 | 0.093 |
| L06 | 0.247 | 0.147 | 0.154 | 0.417 | 0.172 |
| L07 | 0.071 | 0.013 | 0.057 | 0.083 | 0.074 |
| L08 | 0.223 | 0.176 | 0.325 | 0.325 | 0.020 |
| L09 | 0.352 | 0.001 | 0.351 | 0.351 | 0.353 |
| L10 | 0.299 | 0.073 | 0.311 | 0.364 | 0.221 |
| L11 | -0.003 | 0.091 | -0.105 | 0.026 | 0.069 |
| L12 | 0.211 | 0.094 | 0.162 | 0.320 | 0.152 |
| L13 | 0.234 | 0.080 | 0.149 | 0.307 | 0.245 |
| L14 | 0.256 | 0.007 | 0.263 | 0.250 | 0.255 |
| L15 | 0.221 | 0.051 | 0.211 | 0.276 | 0.176 |
| L16 | 0.073 | 0.005 | 0.070 | 0.070 | 0.078 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
