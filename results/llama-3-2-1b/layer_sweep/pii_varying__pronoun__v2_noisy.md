# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__pronoun__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__pronoun__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L16 | 100.0% | 0.680 | 0.023 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L08 | 50.0% | 0.838 | 0.130 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.085 | 0.059 | -0.146 | -0.079 | -0.029 |
| L03 | 0.315 | 0.055 | 0.376 | 0.271 | 0.297 |
| L04 | -0.007 | 0.081 | -0.043 | -0.062 | 0.086 |
| L05 | 0.295 | 0.033 | 0.311 | 0.257 | 0.316 |
| L06 | 0.183 | 0.083 | 0.154 | 0.118 | 0.277 |
| L07 | 0.113 | 0.030 | 0.119 | 0.081 | 0.140 |
| L08 | 0.612 | 0.027 | 0.636 | 0.583 | 0.618 |
| L09 | 0.218 | 0.075 | 0.159 | 0.192 | 0.301 |
| L10 | 0.367 | 0.116 | 0.308 | 0.292 | 0.500 |
| L11 | 0.577 | 0.066 | 0.551 | 0.528 | 0.652 |
| L12 | 0.525 | 0.098 | 0.480 | 0.458 | 0.637 |
| L13 | 0.432 | 0.042 | 0.442 | 0.387 | 0.468 |
| L14 | 0.076 | 0.094 | 0.033 | 0.012 | 0.184 |
| L15 | 0.092 | 0.048 | 0.061 | 0.148 | 0.069 |
| L16 | 0.680 | 0.023 | 0.667 | 0.667 | 0.706 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.706 | 0.120 | 0.658 | 0.842 | 0.618 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.836 | 0.054 | 0.789 | 0.895 | 0.824 |
| L03 | 0.499 | 0.085 | 0.535 | 0.561 | 0.402 |
| L04 | 0.557 | 0.024 | 0.570 | 0.570 | 0.529 |
| L05 | 0.764 | 0.017 | 0.754 | 0.754 | 0.784 |
| L06 | 0.695 | 0.098 | 0.649 | 0.807 | 0.627 |
| L07 | 0.764 | 0.016 | 0.772 | 0.746 | 0.775 |
| L08 | 0.838 | 0.130 | 0.776 | 0.987 | 0.750 |
| L09 | 0.826 | 0.038 | 0.868 | 0.816 | 0.794 |
| L10 | 0.853 | 0.037 | 0.842 | 0.895 | 0.824 |
| L11 | 0.628 | 0.104 | 0.544 | 0.596 | 0.745 |
| L12 | 0.609 | 0.072 | 0.544 | 0.596 | 0.686 |
| L13 | 0.412 | 0.175 | 0.298 | 0.614 | 0.324 |
| L14 | 0.554 | 0.088 | 0.522 | 0.654 | 0.485 |
| L15 | 0.558 | 0.073 | 0.535 | 0.640 | 0.500 |
| L16 | 0.365 | 0.108 | 0.329 | 0.487 | 0.279 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
