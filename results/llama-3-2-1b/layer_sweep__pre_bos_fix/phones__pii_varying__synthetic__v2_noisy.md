# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones__pii_varying__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones__pii_varying__synthetic__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L07 | 43.8% | 0.580 | 0.018 | 3/3 | ✅ | ❌ | out-of-band-clean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.950 | 0.001 | 0.950 | 0.949 | 0.950 |
| L02 | -0.517 | 0.019 | -0.500 | -0.513 | -0.537 |
| L03 | -0.407 | 0.027 | -0.400 | -0.385 | -0.438 |
| L04 | -0.198 | 0.020 | -0.175 | -0.205 | -0.212 |
| L05 | -0.399 | 0.021 | -0.375 | -0.410 | -0.412 |
| L06 | -0.533 | 0.026 | -0.525 | -0.513 | -0.562 |
| L07 | 0.580 | 0.018 | 0.575 | 0.564 | 0.600 |
| L08 | 0.008 | 0.014 | 0.025 | 0.000 | 0.000 |
| L09 | 0.336 | 0.013 | 0.325 | 0.333 | 0.350 |
| L10 | 0.563 | 0.013 | 0.550 | 0.564 | 0.575 |
| L11 | 0.437 | 0.013 | 0.425 | 0.436 | 0.450 |
| L12 | 0.370 | 0.009 | 0.375 | 0.359 | 0.375 |
| L13 | 0.210 | 0.013 | 0.200 | 0.205 | 0.225 |
| L14 | 0.210 | 0.013 | 0.200 | 0.205 | 0.225 |
| L15 | 0.143 | 0.013 | 0.150 | 0.128 | 0.150 |
| L16 | 0.218 | 0.011 | 0.225 | 0.205 | 0.225 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L07 drop=0.580, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
