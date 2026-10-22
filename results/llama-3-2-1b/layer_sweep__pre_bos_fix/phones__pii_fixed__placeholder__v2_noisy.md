# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_fixed__placeholder__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_fixed__placeholder__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L08 | 50.0% | 0.546 | 0.019 | 3/3 | ✅ | ❌ | out-of-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.088 | 0.037 | 0.125 | 0.051 | 0.087 |
| L03 | 0.189 | 0.036 | 0.225 | 0.154 | 0.188 |
| L04 | -0.080 | 0.015 | -0.062 | -0.090 | -0.087 |
| L05 | -0.042 | 0.015 | -0.025 | -0.051 | -0.050 |
| L06 | -0.168 | 0.016 | -0.150 | -0.179 | -0.175 |
| L07 | -0.025 | 0.000 | -0.025 | -0.026 | -0.025 |
| L08 | 0.546 | 0.019 | 0.562 | 0.526 | 0.550 |
| L09 | 0.403 | 0.008 | 0.412 | 0.397 | 0.400 |
| L10 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L11 | 0.328 | 0.009 | 0.338 | 0.321 | 0.325 |
| L12 | 0.332 | 0.010 | 0.338 | 0.321 | 0.338 |
| L13 | 0.118 | 0.013 | 0.125 | 0.103 | 0.125 |
| L14 | 0.181 | 0.012 | 0.188 | 0.167 | 0.188 |
| L15 | 0.151 | 0.002 | 0.150 | 0.154 | 0.150 |
| L16 | 0.185 | 0.013 | 0.175 | 0.179 | 0.200 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L08 drop=0.546, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
