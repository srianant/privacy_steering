# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_fixed__synthetic__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_fixed__synthetic__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L11 | 68.8% | 0.548 | 0.056 | 2/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 1.000 | 0.000 | 3/3 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.985 | 0.001 | 0.985 | 0.986 | 0.985 |
| L01 | 0.981 | 0.017 | 0.970 | 0.972 | 1.000 |
| L02 | 0.398 | 0.026 | 0.371 | 0.424 | 0.400 |
| L03 | -0.599 | 0.181 | -0.773 | -0.611 | -0.412 |
| L04 | -0.347 | 0.181 | -0.492 | -0.405 | -0.145 |
| L05 | -0.179 | 0.045 | -0.172 | -0.227 | -0.137 |
| L06 | 0.083 | 0.030 | 0.056 | 0.116 | 0.078 |
| L07 | 0.123 | 0.017 | 0.141 | 0.120 | 0.108 |
| L08 | -0.097 | 0.027 | -0.068 | -0.104 | -0.120 |
| L09 | 0.485 | 0.082 | 0.492 | 0.562 | 0.400 |
| L10 | 0.447 | 0.041 | 0.412 | 0.438 | 0.493 |
| L11 | 0.548 | 0.056 | 0.533 | 0.502 | 0.610 |
| L12 | 0.434 | 0.011 | 0.422 | 0.442 | 0.439 |
| L13 | 0.370 | 0.049 | 0.424 | 0.329 | 0.358 |
| L14 | 0.304 | 0.023 | 0.326 | 0.280 | 0.306 |
| L15 | 0.281 | 0.070 | 0.361 | 0.248 | 0.233 |
| L16 | 0.386 | 0.022 | 0.394 | 0.361 | 0.402 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L03 | 0.376 | 0.286 | 0.211 | 0.211 | 0.706 |
| L04 | 0.533 | 0.112 | 0.500 | 0.658 | 0.441 |
| L05 | 0.660 | 0.137 | 0.605 | 0.816 | 0.559 |
| L06 | 0.375 | 0.093 | 0.346 | 0.478 | 0.299 |
| L07 | 0.313 | 0.126 | 0.281 | 0.452 | 0.206 |
| L08 | 0.714 | 0.036 | 0.702 | 0.754 | 0.686 |
| L09 | 0.431 | 0.135 | 0.509 | 0.509 | 0.275 |
| L10 | 0.674 | 0.028 | 0.654 | 0.706 | 0.662 |
| L11 | 0.161 | 0.096 | 0.114 | 0.272 | 0.098 |
| L12 | 0.313 | 0.071 | 0.307 | 0.386 | 0.245 |
| L13 | 0.453 | 0.036 | 0.412 | 0.465 | 0.480 |
| L14 | 0.403 | 0.026 | 0.377 | 0.430 | 0.402 |
| L15 | 0.420 | 0.062 | 0.386 | 0.491 | 0.382 |
| L16 | 0.181 | 0.085 | 0.202 | 0.254 | 0.088 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
