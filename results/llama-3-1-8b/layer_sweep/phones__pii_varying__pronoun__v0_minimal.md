# Phase 1.1 Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__phones__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__phones__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L08) | L04 | 12.5% | 0.402 | 0.017 | 3/3 | ❌ | ✅ | in-band-unclean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | -0.277 | 0.013 | -0.263 | -0.289 | -0.278 |
| L03 | -0.089 | 0.014 | -0.079 | -0.105 | -0.083 |
| L04 | 0.402 | 0.017 | 0.421 | 0.395 | 0.389 |
| L05 | -0.036 | 0.015 | -0.026 | -0.053 | -0.028 |
| L06 | 0.036 | 0.031 | 0.053 | 0.000 | 0.056 |
| L07 | 0.232 | 0.020 | 0.237 | 0.211 | 0.250 |
| L08 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L09 | 0.009 | 0.016 | 0.000 | 0.000 | 0.028 |
| L10 | 0.107 | 0.003 | 0.105 | 0.105 | 0.111 |
| L11 | 0.098 | 0.013 | 0.105 | 0.105 | 0.083 |
| L12 | 0.152 | 0.011 | 0.158 | 0.158 | 0.139 |
| L13 | -0.036 | 0.015 | -0.026 | -0.053 | -0.028 |
| L14 | 0.259 | 0.021 | 0.237 | 0.263 | 0.278 |
| L15 | 0.170 | 0.013 | 0.158 | 0.184 | 0.167 |
| L16 | 0.232 | 0.008 | 0.237 | 0.237 | 0.222 |
| L17 | 0.188 | 0.006 | 0.184 | 0.184 | 0.194 |
| L18 | 0.152 | 0.011 | 0.158 | 0.158 | 0.139 |
| L19 | 0.134 | 0.004 | 0.132 | 0.132 | 0.139 |
| L20 | 0.179 | 0.019 | 0.184 | 0.158 | 0.194 |
| L21 | 0.152 | 0.011 | 0.158 | 0.158 | 0.139 |
| L22 | 0.125 | 0.012 | 0.132 | 0.132 | 0.111 |
| L23 | 0.098 | 0.013 | 0.105 | 0.105 | 0.083 |
| L24 | 0.125 | 0.012 | 0.132 | 0.132 | 0.111 |
| L25 | 0.071 | 0.014 | 0.079 | 0.079 | 0.056 |
| L26 | 0.071 | 0.014 | 0.079 | 0.079 | 0.056 |
| L27 | 0.071 | 0.014 | 0.079 | 0.079 | 0.056 |
| L28 | 0.018 | 0.015 | 0.026 | 0.026 | 0.000 |
| L29 | 0.044 | 0.014 | 0.053 | 0.053 | 0.028 |
| L30 | 0.044 | 0.014 | 0.053 | 0.053 | 0.028 |
| L31 | 0.027 | 0.001 | 0.026 | 0.026 | 0.028 |
| L32 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-1-8b** (peak L04 drop=0.402, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
