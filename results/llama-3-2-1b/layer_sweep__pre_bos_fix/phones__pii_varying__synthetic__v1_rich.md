# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_varying__synthetic__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_varying__synthetic__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L08 | 50.0% | 0.727 | 0.010 | 3/3 | ✅ | ❌ | out-of-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.874 | 0.002 | 0.875 | 0.872 | 0.875 |
| L02 | 0.428 | 0.033 | 0.463 | 0.397 | 0.425 |
| L03 | -0.248 | 0.020 | -0.225 | -0.256 | -0.263 |
| L04 | 0.042 | 0.015 | 0.025 | 0.051 | 0.050 |
| L05 | -0.046 | 0.014 | -0.062 | -0.038 | -0.037 |
| L06 | 0.219 | 0.016 | 0.200 | 0.231 | 0.225 |
| L07 | 0.458 | 0.019 | 0.438 | 0.474 | 0.463 |
| L08 | 0.727 | 0.010 | 0.725 | 0.718 | 0.738 |
| L09 | 0.160 | 0.013 | 0.150 | 0.154 | 0.175 |
| L10 | 0.084 | 0.014 | 0.075 | 0.077 | 0.100 |
| L11 | 0.269 | 0.017 | 0.250 | 0.282 | 0.275 |
| L12 | 0.118 | 0.013 | 0.125 | 0.103 | 0.125 |
| L13 | 0.080 | 0.014 | 0.087 | 0.064 | 0.087 |
| L14 | 0.168 | 0.012 | 0.175 | 0.154 | 0.175 |
| L15 | 0.244 | 0.011 | 0.250 | 0.231 | 0.250 |
| L16 | 0.168 | 0.012 | 0.175 | 0.154 | 0.175 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L08 drop=0.727, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
