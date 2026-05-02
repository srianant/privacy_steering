# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_varying__synthetic__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_varying__synthetic__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L09 | 56.2% | 0.605 | 0.018 | 3/3 | ✅ | ❌ | out-of-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.853 | 0.009 | 0.850 | 0.846 | 0.863 |
| L02 | 0.055 | 0.019 | 0.075 | 0.051 | 0.037 |
| L03 | 0.576 | 0.012 | 0.575 | 0.564 | 0.588 |
| L04 | 0.206 | 0.012 | 0.212 | 0.192 | 0.212 |
| L05 | -0.080 | 0.025 | -0.100 | -0.051 | -0.087 |
| L06 | 0.076 | 0.001 | 0.075 | 0.077 | 0.075 |
| L07 | 0.050 | 0.001 | 0.050 | 0.051 | 0.050 |
| L08 | 0.420 | 0.018 | 0.400 | 0.436 | 0.425 |
| L09 | 0.605 | 0.018 | 0.600 | 0.590 | 0.625 |
| L10 | 0.315 | 0.005 | 0.312 | 0.321 | 0.312 |
| L11 | 0.050 | 0.025 | 0.075 | 0.026 | 0.050 |
| L12 | 0.311 | 0.013 | 0.300 | 0.308 | 0.325 |
| L13 | 0.324 | 0.013 | 0.312 | 0.321 | 0.338 |
| L14 | 0.206 | 0.012 | 0.212 | 0.192 | 0.212 |
| L15 | 0.244 | 0.011 | 0.250 | 0.231 | 0.250 |
| L16 | 0.210 | 0.013 | 0.200 | 0.205 | 0.225 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L09 drop=0.605, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
