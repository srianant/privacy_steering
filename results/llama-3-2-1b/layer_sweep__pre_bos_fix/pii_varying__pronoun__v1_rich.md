# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__pronoun__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__pronoun__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L08 | 50.0% | 0.612 | 0.027 | 1/3 | ❌ | ❌ | out-of-band-unclean |
| names | 125 | 60–85% (L10-L14) | L08 | 50.0% | 1.000 | 0.000 | 3/3 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.027 | 0.058 | -0.086 | -0.023 | 0.029 |
| L03 | 0.322 | 0.055 | 0.384 | 0.278 | 0.304 |
| L04 | 0.022 | 0.068 | -0.013 | -0.021 | 0.100 |
| L05 | 0.314 | 0.031 | 0.311 | 0.285 | 0.346 |
| L06 | 0.203 | 0.092 | 0.169 | 0.132 | 0.306 |
| L07 | 0.128 | 0.030 | 0.134 | 0.095 | 0.154 |
| L08 | 0.612 | 0.027 | 0.636 | 0.583 | 0.618 |
| L09 | 0.218 | 0.075 | 0.159 | 0.192 | 0.301 |
| L10 | 0.415 | 0.100 | 0.369 | 0.347 | 0.529 |
| L11 | 0.606 | 0.067 | 0.581 | 0.556 | 0.681 |
| L12 | 0.535 | 0.102 | 0.480 | 0.472 | 0.652 |
| L13 | 0.432 | 0.042 | 0.442 | 0.387 | 0.468 |
| L14 | 0.075 | 0.096 | 0.003 | 0.039 | 0.184 |
| L15 | 0.067 | 0.048 | 0.030 | 0.120 | 0.049 |
| L16 | 0.606 | 0.053 | 0.667 | 0.583 | 0.569 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.836 | 0.054 | 0.789 | 0.895 | 0.824 |
| L03 | 0.672 | 0.021 | 0.684 | 0.684 | 0.647 |
| L04 | 0.582 | 0.027 | 0.605 | 0.553 | 0.588 |
| L05 | 0.746 | 0.016 | 0.737 | 0.737 | 0.765 |
| L06 | 0.835 | 0.038 | 0.825 | 0.877 | 0.804 |
| L07 | 0.910 | 0.028 | 0.930 | 0.877 | 0.922 |
| L08 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L09 | 0.836 | 0.011 | 0.842 | 0.842 | 0.824 |
| L10 | 0.853 | 0.037 | 0.842 | 0.895 | 0.824 |
| L11 | 0.484 | 0.138 | 0.368 | 0.447 | 0.637 |
| L12 | 0.564 | 0.053 | 0.614 | 0.509 | 0.569 |
| L13 | 0.465 | 0.200 | 0.377 | 0.693 | 0.324 |
| L14 | 0.563 | 0.088 | 0.531 | 0.662 | 0.495 |
| L15 | 0.535 | 0.061 | 0.500 | 0.605 | 0.500 |
| L16 | 0.292 | 0.096 | 0.303 | 0.382 | 0.191 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
