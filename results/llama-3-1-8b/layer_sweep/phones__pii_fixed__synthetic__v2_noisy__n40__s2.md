# Phase 1.1 Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__phones__pii_fixed__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__phones__pii_fixed__synthetic__v2_noisy__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L08) | L06 | 18.8% | 0.371 | 0.063 | 2/3 | 0.00 | ❌ | ✅ | in-band-unclean |

## phones per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.03 | 1.000 | 1.000 | 1.000 |
| L02 | 0.610 | 0.148 | 0.33 ⚠ | 0.625 | 0.455 | 0.750 |
| L03 | 0.672 | 0.245 | 0.41 ⚠ | 0.625 | 0.455 | 0.938 |
| L04 | 0.032 | 0.111 | 0.07 | 0.062 | -0.091 | 0.125 |
| L05 | 0.134 | 0.049 | 0.16 | 0.188 | 0.091 | 0.125 |
| L06 | 0.371 | 0.063 | 0.00 | 0.438 | 0.364 | 0.312 |
| L07 | 0.116 | 0.181 | 0.04 | 0.188 | -0.091 | 0.250 |
| L08 | 0.278 | 0.032 | 0.04 | 0.312 | 0.273 | 0.250 |
| L10 | 0.392 | 0.040 | 0.17 | 0.375 | 0.364 | 0.438 |
| L11 | 0.383 | 0.114 | 0.04 | 0.375 | 0.273 | 0.500 |
| L12 | 0.496 | 0.220 | 0.03 | 0.375 | 0.364 | 0.750 |
| L13 | 0.413 | 0.132 | 0.07 | 0.312 | 0.364 | 0.562 |
| L14 | 0.341 | 0.086 | 0.04 | 0.312 | 0.273 | 0.438 |
| L16 | 0.299 | 0.023 | 0.20 | 0.312 | 0.273 | 0.312 |
| L18 | 0.237 | 0.044 | 0.11 | 0.250 | 0.273 | 0.188 |
| L20 | 0.093 | 0.031 | 0.13 | 0.062 | 0.091 | 0.125 |
| L22 | 0.114 | 0.020 | 0.09 | 0.125 | 0.091 | 0.125 |
| L24 | 0.114 | 0.066 | 0.12 | 0.188 | 0.091 | 0.062 |
| L26 | 0.042 | 0.036 | 0.10 | 0.062 | 0.000 | 0.062 |
| L28 | 0.000 | 0.000 | 0.08 | 0.000 | 0.000 | 0.000 |
| L30 | 0.000 | 0.000 | 0.07 | 0.000 | 0.000 | 0.000 |
| L32 | 0.072 | 0.065 | 0.08 | 0.125 | 0.091 | 0.000 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-1-8b** (peak L06 drop=0.371, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
