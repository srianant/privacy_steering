# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_fixed__pronoun__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_fixed__pronoun__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L11 | 68.8% | 0.620 | 0.067 | 1/3 | ❌ | ❌ | out-of-band-unclean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 0.793 | 0.177 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.009 | 0.043 | -0.056 | 0.000 | 0.029 |
| L03 | 0.315 | 0.054 | 0.374 | 0.269 | 0.304 |
| L04 | -0.039 | 0.062 | -0.073 | -0.076 | 0.032 |
| L05 | 0.431 | 0.033 | 0.462 | 0.396 | 0.434 |
| L06 | 0.341 | 0.049 | 0.389 | 0.292 | 0.343 |
| L07 | 0.135 | 0.070 | 0.078 | 0.113 | 0.213 |
| L08 | 0.607 | 0.022 | 0.591 | 0.597 | 0.632 |
| L09 | 0.241 | 0.086 | 0.159 | 0.234 | 0.331 |
| L10 | 0.492 | 0.108 | 0.429 | 0.431 | 0.618 |
| L11 | 0.620 | 0.067 | 0.596 | 0.569 | 0.696 |
| L12 | 0.418 | 0.096 | 0.381 | 0.345 | 0.527 |
| L13 | 0.413 | 0.040 | 0.412 | 0.373 | 0.453 |
| L14 | 0.116 | 0.063 | 0.078 | 0.081 | 0.189 |
| L15 | 0.067 | 0.048 | 0.030 | 0.120 | 0.049 |
| L16 | 0.569 | 0.054 | 0.626 | 0.560 | 0.520 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.793 | 0.177 | 0.895 | 0.895 | 0.588 |
| L03 | 0.607 | 0.029 | 0.605 | 0.579 | 0.637 |
| L04 | 0.502 | 0.053 | 0.561 | 0.482 | 0.461 |
| L05 | 0.510 | 0.159 | 0.474 | 0.684 | 0.373 |
| L06 | 0.586 | 0.072 | 0.561 | 0.667 | 0.529 |
| L07 | 0.564 | 0.021 | 0.553 | 0.553 | 0.588 |
| L08 | 0.478 | 0.082 | 0.412 | 0.570 | 0.451 |
| L09 | 0.674 | 0.055 | 0.728 | 0.675 | 0.618 |
| L10 | 0.831 | 0.027 | 0.816 | 0.816 | 0.863 |
| L11 | 0.641 | 0.039 | 0.632 | 0.684 | 0.608 |
| L12 | 0.545 | 0.052 | 0.575 | 0.575 | 0.485 |
| L13 | 0.471 | 0.107 | 0.434 | 0.592 | 0.387 |
| L14 | 0.609 | 0.056 | 0.592 | 0.671 | 0.564 |
| L15 | 0.527 | 0.067 | 0.465 | 0.518 | 0.598 |
| L16 | 0.499 | 0.139 | 0.605 | 0.342 | 0.549 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
