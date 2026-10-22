# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__synthetic__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L09 | 56.2% | 0.649 | 0.064 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L03 | 18.8% | 0.571 | 0.144 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.971 | 0.001 | 0.970 | 0.972 | 0.971 |
| L02 | -0.302 | 0.256 | -0.462 | -0.438 | -0.007 |
| L03 | -0.569 | 0.123 | -0.687 | -0.579 | -0.441 |
| L04 | -0.238 | 0.093 | -0.159 | -0.215 | -0.341 |
| L05 | -0.887 | 0.071 | -0.965 | -0.824 | -0.873 |
| L06 | -0.710 | 0.161 | -0.697 | -0.556 | -0.877 |
| L07 | -0.217 | 0.067 | -0.250 | -0.262 | -0.140 |
| L08 | 0.257 | 0.039 | 0.240 | 0.229 | 0.301 |
| L09 | 0.649 | 0.064 | 0.606 | 0.722 | 0.618 |
| L10 | 0.525 | 0.022 | 0.500 | 0.542 | 0.534 |
| L11 | 0.199 | 0.039 | 0.162 | 0.194 | 0.240 |
| L12 | 0.373 | 0.037 | 0.369 | 0.338 | 0.412 |
| L13 | 0.327 | 0.046 | 0.376 | 0.317 | 0.287 |
| L14 | 0.311 | 0.014 | 0.301 | 0.326 | 0.306 |
| L15 | 0.537 | 0.036 | 0.568 | 0.498 | 0.547 |
| L16 | 0.428 | 0.064 | 0.391 | 0.391 | 0.502 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.093 | 0.390 | 0.263 | 0.368 | -0.353 |
| L02 | -0.122 | 0.126 | -0.013 | -0.092 | -0.260 |
| L03 | 0.571 | 0.144 | 0.561 | 0.719 | 0.431 |
| L04 | 0.176 | 0.125 | 0.154 | 0.311 | 0.064 |
| L05 | 0.308 | 0.013 | 0.294 | 0.320 | 0.309 |
| L06 | 0.319 | 0.047 | 0.294 | 0.373 | 0.289 |
| L07 | 0.547 | 0.067 | 0.496 | 0.522 | 0.623 |
| L08 | 0.316 | 0.135 | 0.351 | 0.430 | 0.167 |
| L09 | 0.475 | 0.057 | 0.478 | 0.531 | 0.417 |
| L10 | 0.353 | 0.121 | 0.395 | 0.447 | 0.216 |
| L11 | 0.418 | 0.082 | 0.465 | 0.465 | 0.324 |
| L12 | 0.340 | 0.024 | 0.316 | 0.342 | 0.363 |
| L13 | 0.228 | 0.067 | 0.237 | 0.289 | 0.157 |
| L14 | 0.245 | 0.140 | 0.193 | 0.404 | 0.137 |
| L15 | 0.106 | 0.046 | 0.158 | 0.092 | 0.069 |
| L16 | 0.303 | 0.046 | 0.307 | 0.346 | 0.255 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
