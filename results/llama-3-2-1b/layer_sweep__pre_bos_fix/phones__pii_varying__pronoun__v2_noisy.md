# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_varying__pronoun__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_varying__pronoun__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L08 | 50.0% | 0.466 | 0.020 | 3/3 | ❌ | ❌ | out-of-band-unclean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.088 | 0.037 | 0.125 | 0.051 | 0.087 |
| L03 | 0.113 | 0.037 | 0.150 | 0.077 | 0.113 |
| L04 | 0.016 | 0.039 | 0.050 | -0.026 | 0.025 |
| L05 | -0.143 | 0.016 | -0.125 | -0.154 | -0.150 |
| L06 | 0.008 | 0.014 | 0.000 | 0.000 | 0.025 |
| L07 | 0.050 | 0.001 | 0.050 | 0.051 | 0.050 |
| L08 | 0.466 | 0.020 | 0.463 | 0.449 | 0.487 |
| L09 | 0.387 | 0.013 | 0.375 | 0.385 | 0.400 |
| L10 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L11 | 0.265 | 0.009 | 0.275 | 0.256 | 0.263 |
| L12 | 0.256 | 0.011 | 0.263 | 0.244 | 0.263 |
| L13 | 0.168 | 0.012 | 0.175 | 0.154 | 0.175 |
| L14 | 0.218 | 0.011 | 0.225 | 0.205 | 0.225 |
| L15 | 0.151 | 0.002 | 0.150 | 0.154 | 0.150 |
| L16 | 0.122 | 0.014 | 0.113 | 0.115 | 0.138 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L08 drop=0.466, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
