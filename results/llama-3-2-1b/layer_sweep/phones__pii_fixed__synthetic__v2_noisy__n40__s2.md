# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__phones__pii_fixed__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__phones__pii_fixed__synthetic__v2_noisy__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L09 | 56.2% | 0.781 | 0.163 | 3/3 | 0.01 | ❌ | ❌ | out-of-band-unclean |

## phones per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.20 | 1.000 | 1.000 | 1.000 |
| L02 | 0.197 | 0.336 | 0.26 ⚠ | 0.042 | 0.583 | -0.033 |
| L04 | 0.303 | 0.201 | 0.13 | 0.167 | 0.208 | 0.533 |
| L05 | 0.336 | 0.038 | 0.16 | 0.333 | 0.375 | 0.300 |
| L06 | 0.631 | 0.263 | 0.13 | 0.500 | 0.458 | 0.933 |
| L07 | 0.900 | 0.088 | 0.26 ⚠ | 1.000 | 0.833 | 0.867 |
| L08 | 0.614 | 0.027 | 0.09 | 0.583 | 0.625 | 0.633 |
| L09 | 0.781 | 0.163 | 0.01 | 0.708 | 0.667 | 0.967 |
| L10 | 0.522 | 0.057 | 0.07 | 0.542 | 0.458 | 0.567 |
| L12 | 0.306 | 0.048 | 0.07 | 0.250 | 0.333 | 0.333 |
| L14 | 0.200 | 0.058 | 0.07 | 0.167 | 0.167 | 0.267 |
| L16 | -0.006 | 0.075 | 0.14 | 0.000 | -0.083 | 0.067 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L09 drop=0.781, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
