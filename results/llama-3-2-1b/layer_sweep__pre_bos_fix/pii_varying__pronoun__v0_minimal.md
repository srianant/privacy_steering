# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L16 | 100.0% | 0.806 | 0.028 | 3/3 | ✅ | ❌ | out-of-band-clean |
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 0.757 | 0.147 | 2/3 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.094 | 0.089 | -0.177 | -0.106 | 0.000 |
| L03 | 0.288 | 0.046 | 0.338 | 0.250 | 0.275 |
| L04 | -0.050 | 0.059 | -0.058 | -0.104 | 0.012 |
| L05 | 0.352 | 0.048 | 0.311 | 0.340 | 0.404 |
| L06 | 0.303 | 0.058 | 0.328 | 0.236 | 0.343 |
| L07 | 0.146 | 0.063 | 0.088 | 0.137 | 0.213 |
| L08 | 0.583 | 0.026 | 0.606 | 0.556 | 0.588 |
| L09 | 0.183 | 0.072 | 0.114 | 0.178 | 0.257 |
| L10 | 0.493 | 0.084 | 0.460 | 0.431 | 0.588 |
| L11 | 0.607 | 0.065 | 0.581 | 0.560 | 0.681 |
| L12 | 0.481 | 0.104 | 0.427 | 0.414 | 0.600 |
| L13 | 0.437 | 0.070 | 0.427 | 0.373 | 0.512 |
| L14 | 0.208 | 0.032 | 0.177 | 0.208 | 0.240 |
| L15 | 0.074 | 0.047 | 0.038 | 0.127 | 0.056 |
| L16 | 0.806 | 0.028 | 0.788 | 0.792 | 0.838 |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.757 | 0.147 | 0.842 | 0.842 | 0.588 |
| L03 | 0.768 | 0.037 | 0.789 | 0.789 | 0.725 |
| L04 | 0.343 | 0.065 | 0.412 | 0.333 | 0.284 |
| L05 | 0.486 | 0.141 | 0.456 | 0.640 | 0.363 |
| L06 | 0.696 | 0.052 | 0.675 | 0.754 | 0.657 |
| L07 | 0.574 | 0.047 | 0.623 | 0.570 | 0.529 |
| L08 | 0.597 | 0.026 | 0.570 | 0.623 | 0.598 |
| L09 | 0.655 | 0.066 | 0.693 | 0.693 | 0.578 |
| L10 | 0.696 | 0.037 | 0.684 | 0.737 | 0.667 |
| L11 | 0.666 | 0.120 | 0.596 | 0.596 | 0.804 |
| L12 | 0.537 | 0.071 | 0.487 | 0.618 | 0.505 |
| L13 | 0.445 | 0.097 | 0.333 | 0.491 | 0.510 |
| L14 | 0.561 | 0.026 | 0.535 | 0.588 | 0.559 |
| L15 | 0.631 | 0.072 | 0.561 | 0.627 | 0.706 |
| L16 | 0.448 | 0.052 | 0.439 | 0.504 | 0.402 |

## Verdict for this model

**No transfer for llama-3-2-1b** — neither PII landed in-band-and-clean. Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** depending on other models' results.
