# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_varying__placeholder__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_varying__placeholder__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L05 | 31.2% | 0.403 | 0.020 | 3/3 | ❌ | ❌ | out-of-band-unclean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.088 | 0.037 | 0.125 | 0.051 | 0.087 |
| L03 | -0.042 | 0.027 | -0.013 | -0.064 | -0.050 |
| L04 | -0.009 | 0.039 | 0.025 | -0.051 | 0.000 |
| L05 | 0.403 | 0.020 | 0.400 | 0.385 | 0.425 |
| L06 | -0.462 | 0.013 | -0.450 | -0.462 | -0.475 |
| L07 | -0.101 | 0.024 | -0.125 | -0.077 | -0.100 |
| L08 | 0.403 | 0.020 | 0.400 | 0.385 | 0.425 |
| L09 | 0.328 | 0.005 | 0.325 | 0.333 | 0.325 |
| L10 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L11 | 0.340 | 0.009 | 0.350 | 0.333 | 0.338 |
| L12 | 0.319 | 0.010 | 0.325 | 0.308 | 0.325 |
| L13 | 0.042 | 0.014 | 0.050 | 0.026 | 0.050 |
| L14 | 0.206 | 0.012 | 0.212 | 0.192 | 0.212 |
| L15 | 0.126 | 0.002 | 0.125 | 0.128 | 0.125 |
| L16 | 0.151 | 0.023 | 0.175 | 0.128 | 0.150 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L05 drop=0.403, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
