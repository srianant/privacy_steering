# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_varying__placeholder__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_varying__placeholder__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L08 | 50.0% | 0.508 | 0.019 | 3/3 | ✅ | ❌ | out-of-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.088 | 0.037 | 0.125 | 0.051 | 0.087 |
| L03 | 0.088 | 0.037 | 0.125 | 0.051 | 0.087 |
| L04 | 0.016 | 0.039 | 0.050 | -0.026 | 0.025 |
| L05 | 0.042 | 0.038 | 0.075 | 0.000 | 0.050 |
| L06 | 0.059 | 0.014 | 0.050 | 0.051 | 0.075 |
| L07 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L08 | 0.508 | 0.019 | 0.525 | 0.487 | 0.512 |
| L09 | 0.340 | 0.009 | 0.350 | 0.333 | 0.338 |
| L10 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L11 | 0.281 | 0.011 | 0.287 | 0.269 | 0.287 |
| L12 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L13 | 0.130 | 0.013 | 0.138 | 0.115 | 0.138 |
| L14 | 0.143 | 0.013 | 0.150 | 0.128 | 0.150 |
| L15 | 0.101 | 0.001 | 0.100 | 0.103 | 0.100 |
| L16 | 0.076 | 0.001 | 0.075 | 0.077 | 0.075 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L08 drop=0.508, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
