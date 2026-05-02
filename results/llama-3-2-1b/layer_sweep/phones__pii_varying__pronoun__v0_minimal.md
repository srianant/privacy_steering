# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L08 | 50.0% | 0.365 | 0.021 | 3/3 | ❌ | ❌ | out-of-band-unclean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.088 | 0.037 | 0.125 | 0.051 | 0.087 |
| L03 | -0.076 | 0.039 | -0.037 | -0.115 | -0.075 |
| L04 | -0.034 | 0.039 | 0.000 | -0.077 | -0.025 |
| L05 | 0.244 | 0.017 | 0.225 | 0.256 | 0.250 |
| L06 | -0.387 | 0.013 | -0.375 | -0.385 | -0.400 |
| L07 | -0.025 | 0.025 | -0.050 | 0.000 | -0.025 |
| L08 | 0.365 | 0.021 | 0.362 | 0.346 | 0.388 |
| L09 | 0.227 | 0.003 | 0.225 | 0.231 | 0.225 |
| L10 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L11 | 0.328 | 0.009 | 0.338 | 0.321 | 0.325 |
| L12 | 0.281 | 0.011 | 0.287 | 0.269 | 0.287 |
| L13 | 0.092 | 0.013 | 0.100 | 0.077 | 0.100 |
| L14 | 0.206 | 0.012 | 0.212 | 0.192 | 0.212 |
| L15 | 0.076 | 0.001 | 0.075 | 0.077 | 0.075 |
| L16 | -0.025 | 0.026 | 0.000 | -0.051 | -0.025 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L08 drop=0.365, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
