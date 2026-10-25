# Phase 1.1 Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__phones__pii_varying__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__phones__pii_varying__synthetic__v2_noisy__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L08) | L03 | 9.4% | 0.341 | 0.086 | 2/3 | 0.15 | ❌ | ✅ | in-band-unclean |

## phones per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 0.979 | 0.036 | 0.76 ⚠ | 0.938 | 1.000 | 1.000 |
| L03 | 0.341 | 0.086 | 0.15 | 0.438 | 0.273 | 0.312 |
| L04 | 0.269 | 0.146 | 0.22 ⚠ | 0.188 | 0.182 | 0.438 |
| L06 | -0.091 | 0.169 | 0.19 | -0.062 | -0.273 | 0.062 |
| L08 | 0.144 | 0.071 | 0.10 | 0.062 | 0.182 | 0.188 |
| L09 | 0.299 | 0.067 | 0.04 | 0.375 | 0.273 | 0.250 |
| L10 | 0.330 | 0.069 | 0.20 | 0.250 | 0.364 | 0.375 |
| L11 | 0.269 | 0.075 | 0.07 | 0.312 | 0.182 | 0.312 |
| L12 | 0.186 | 0.003 | 0.07 | 0.188 | 0.182 | 0.188 |
| L14 | 0.155 | 0.056 | 0.06 | 0.188 | 0.091 | 0.188 |
| L16 | 0.093 | 0.031 | 0.17 | 0.062 | 0.091 | 0.125 |
| L18 | 0.144 | 0.033 | 0.11 | 0.125 | 0.182 | 0.125 |
| L20 | 0.165 | 0.035 | 0.06 | 0.188 | 0.182 | 0.125 |
| L21 | 0.186 | 0.003 | 0.05 | 0.188 | 0.182 | 0.188 |
| L22 | 0.278 | 0.032 | 0.07 | 0.312 | 0.273 | 0.250 |
| L23 | 0.206 | 0.038 | 0.06 | 0.250 | 0.182 | 0.188 |
| L24 | 0.165 | 0.035 | 0.07 | 0.188 | 0.182 | 0.125 |
| L26 | 0.206 | 0.038 | 0.07 | 0.250 | 0.182 | 0.188 |
| L28 | 0.165 | 0.035 | 0.09 | 0.188 | 0.182 | 0.125 |
| L30 | 0.000 | 0.000 | 0.06 | 0.000 | 0.000 | 0.000 |
| L32 | 0.123 | 0.060 | 0.15 | 0.125 | 0.182 | 0.062 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-1-8b** (peak L03 drop=0.341, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
