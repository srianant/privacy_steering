# Phase 1.1 Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__phones__pii_fixed__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__phones__pii_fixed__synthetic__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L08) | L02 | 6.2% | 1.000 | 0.000 | 3/3 | ✅ | ✅ | in-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L03 | 0.554 | 0.026 | 0.579 | 0.526 | 0.556 |
| L04 | 0.393 | 0.024 | 0.395 | 0.368 | 0.417 |
| L05 | 0.590 | 0.019 | 0.579 | 0.579 | 0.611 |
| L06 | 0.340 | 0.023 | 0.342 | 0.316 | 0.361 |
| L07 | 0.206 | 0.019 | 0.184 | 0.211 | 0.222 |
| L08 | 0.206 | 0.019 | 0.184 | 0.211 | 0.222 |
| L09 | 0.098 | 0.013 | 0.105 | 0.105 | 0.083 |
| L10 | 0.152 | 0.011 | 0.158 | 0.158 | 0.139 |
| L11 | 0.152 | 0.011 | 0.158 | 0.158 | 0.139 |
| L12 | 0.250 | 0.024 | 0.263 | 0.263 | 0.222 |
| L13 | 0.071 | 0.014 | 0.079 | 0.079 | 0.056 |
| L14 | -0.027 | 0.001 | -0.026 | -0.026 | -0.028 |
| L15 | -0.152 | 0.011 | -0.158 | -0.158 | -0.139 |
| L16 | -0.018 | 0.015 | -0.026 | -0.026 | 0.000 |
| L17 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L18 | 0.045 | 0.016 | 0.026 | 0.053 | 0.056 |
| L19 | 0.045 | 0.016 | 0.026 | 0.053 | 0.056 |
| L20 | 0.027 | 0.001 | 0.026 | 0.026 | 0.028 |
| L21 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L22 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L23 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L24 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L25 | 0.027 | 0.001 | 0.026 | 0.026 | 0.028 |
| L26 | 0.054 | 0.002 | 0.053 | 0.053 | 0.056 |
| L27 | 0.080 | 0.003 | 0.079 | 0.079 | 0.083 |
| L28 | 0.107 | 0.003 | 0.105 | 0.105 | 0.111 |
| L29 | 0.080 | 0.003 | 0.079 | 0.079 | 0.083 |
| L30 | 0.107 | 0.003 | 0.105 | 0.105 | 0.111 |
| L31 | 0.107 | 0.003 | 0.105 | 0.105 | 0.111 |
| L32 | 0.170 | 0.013 | 0.184 | 0.158 | 0.167 |

## Verdict for this model

**phones transferred clean and in-band for llama-3-1-8b** (peak L02 drop=1.000). Per criteria commit §B: contributes to outcome **B1 / B2** depending on the other PII type's results.
