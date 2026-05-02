# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_fixed__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_fixed__synthetic__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L09 | 56.2% | 0.802 | 0.009 | 3/3 | ✅ | ❌ | out-of-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.239 | 0.035 | 0.275 | 0.205 | 0.237 |
| L03 | 0.084 | 0.014 | 0.100 | 0.077 | 0.075 |
| L04 | 0.479 | 0.020 | 0.475 | 0.462 | 0.500 |
| L05 | 0.055 | 0.019 | 0.075 | 0.051 | 0.037 |
| L06 | 0.630 | 0.018 | 0.625 | 0.615 | 0.650 |
| L07 | 0.219 | 0.016 | 0.200 | 0.231 | 0.225 |
| L08 | 0.647 | 0.009 | 0.637 | 0.654 | 0.650 |
| L09 | 0.802 | 0.009 | 0.800 | 0.795 | 0.812 |
| L10 | 0.584 | 0.008 | 0.575 | 0.590 | 0.588 |
| L11 | 0.483 | 0.008 | 0.487 | 0.474 | 0.487 |
| L12 | 0.294 | 0.010 | 0.300 | 0.282 | 0.300 |
| L13 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L14 | 0.218 | 0.011 | 0.225 | 0.205 | 0.225 |
| L15 | 0.420 | 0.009 | 0.425 | 0.410 | 0.425 |
| L16 | -0.000 | 0.025 | 0.025 | -0.026 | 0.000 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L09 drop=0.802, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
