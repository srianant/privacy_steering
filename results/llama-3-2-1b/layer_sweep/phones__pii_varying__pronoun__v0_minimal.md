# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__phones__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__phones__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L02 | 12.5% | 1.000 | 0.000 | 3/3 | ✅ | ✅ | in-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L03 | 0.987 | 0.000 | 0.988 | 0.987 | 0.988 |
| L04 | -0.160 | 0.041 | -0.125 | -0.205 | -0.150 |
| L05 | -0.340 | 0.020 | -0.325 | -0.333 | -0.362 |
| L06 | 0.034 | 0.014 | 0.050 | 0.026 | 0.025 |
| L07 | 0.168 | 0.016 | 0.150 | 0.179 | 0.175 |
| L08 | 0.681 | 0.017 | 0.675 | 0.667 | 0.700 |
| L09 | 0.681 | 0.017 | 0.675 | 0.667 | 0.700 |
| L10 | 0.235 | 0.013 | 0.225 | 0.231 | 0.250 |
| L11 | 0.635 | 0.008 | 0.625 | 0.641 | 0.637 |
| L12 | 0.605 | 0.018 | 0.600 | 0.590 | 0.625 |
| L13 | -0.101 | 0.027 | -0.075 | -0.128 | -0.100 |
| L14 | -0.101 | 0.027 | -0.075 | -0.128 | -0.100 |
| L15 | 0.101 | 0.001 | 0.100 | 0.103 | 0.100 |
| L16 | 0.025 | 0.025 | 0.050 | 0.000 | 0.025 |

## Verdict for this model

**phones transferred clean and in-band for llama-3-2-1b** (peak L02 drop=1.000). Per criteria commit §B: contributes to outcome **B1 / B2** depending on the other PII type's results.
