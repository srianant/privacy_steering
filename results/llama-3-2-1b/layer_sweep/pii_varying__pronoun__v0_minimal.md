# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L02 | 12.5% | 1.000 | 0.000 | 3/3 | ✅ | ✅ | in-band-clean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 1.000 | 0.000 | 3/3 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L03 | -0.385 | 0.106 | -0.303 | -0.347 | -0.505 |
| L04 | -0.807 | 0.095 | -0.917 | -0.743 | -0.762 |
| L05 | -0.560 | 0.086 | -0.596 | -0.463 | -0.623 |
| L06 | 0.065 | 0.073 | 0.010 | 0.037 | 0.147 |
| L07 | -0.509 | 0.137 | -0.667 | -0.444 | -0.417 |
| L08 | -0.599 | 0.213 | -0.808 | -0.606 | -0.382 |
| L09 | 0.758 | 0.019 | 0.773 | 0.736 | 0.765 |
| L10 | 0.627 | 0.038 | 0.586 | 0.634 | 0.662 |
| L11 | 0.602 | 0.023 | 0.576 | 0.611 | 0.618 |
| L12 | 0.418 | 0.047 | 0.364 | 0.444 | 0.446 |
| L13 | 0.329 | 0.108 | 0.417 | 0.363 | 0.208 |
| L14 | 0.421 | 0.036 | 0.447 | 0.438 | 0.380 |
| L15 | 0.351 | 0.064 | 0.424 | 0.306 | 0.324 |
| L16 | 0.733 | 0.029 | 0.727 | 0.708 | 0.765 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L03 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L04 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L05 | 0.945 | 0.004 | 0.947 | 0.947 | 0.941 |
| L06 | 0.965 | 0.061 | 1.000 | 0.895 | 1.000 |
| L07 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L08 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L09 | 0.963 | 0.032 | 0.947 | 1.000 | 0.941 |
| L10 | 0.813 | 0.010 | 0.807 | 0.807 | 0.824 |
| L11 | 0.727 | 0.018 | 0.737 | 0.737 | 0.706 |
| L12 | 0.683 | 0.059 | 0.623 | 0.741 | 0.686 |
| L13 | 0.721 | 0.004 | 0.719 | 0.719 | 0.725 |
| L14 | 0.812 | 0.027 | 0.789 | 0.842 | 0.804 |
| L15 | 0.642 | 0.045 | 0.614 | 0.693 | 0.618 |
| L16 | 0.515 | 0.060 | 0.491 | 0.583 | 0.471 |

## Verdict for this model

**Partial transfer for llama-3-2-1b** — addresses clean and in-band; names failed. Per criteria commit §B: contributes to outcome **B2 (PII-axis partial)** in the aggregate.
