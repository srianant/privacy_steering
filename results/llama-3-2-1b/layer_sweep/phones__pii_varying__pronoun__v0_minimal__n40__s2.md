# Phase 1.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__phones__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__phones__pii_varying__pronoun__v0_minimal__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L04) | L11 | 68.8% | 0.606 | 0.054 | 3/3 | 0.18 | ✅ | ❌ | out-of-band-clean |

## phones per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.56 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 0.98 ⚠ | 1.000 | 1.000 | 1.000 |
| L03 | 0.989 | 0.019 | 0.46 ⚠ | 1.000 | 1.000 | 0.967 |
| L04 | -0.319 | 0.064 | 0.36 ⚠ | -0.375 | -0.250 | -0.333 |
| L06 | -0.056 | 0.048 | 0.45 ⚠ | -0.083 | -0.083 | 0.000 |
| L07 | 0.083 | 0.083 | 0.65 ⚠ | 0.083 | 0.167 | 0.000 |
| L08 | 0.594 | 0.239 | 0.53 ⚠ | 0.417 | 0.500 | 0.867 |
| L09 | 0.594 | 0.239 | 0.56 ⚠ | 0.417 | 0.500 | 0.867 |
| L10 | 0.206 | 0.125 | 0.28 ⚠ | 0.083 | 0.333 | 0.200 |
| L11 | 0.606 | 0.054 | 0.18 | 0.583 | 0.667 | 0.567 |
| L12 | 0.572 | 0.202 | 0.07 | 0.417 | 0.500 | 0.800 |
| L13 | -0.133 | 0.058 | 0.10 | -0.167 | -0.167 | -0.067 |
| L14 | -0.100 | 0.029 | 0.09 | -0.083 | -0.083 | -0.133 |
| L16 | -0.006 | 0.075 | 0.05 | -0.083 | 0.000 | 0.067 |

## Verdict for this model

**phones did not pass cleanness+in-band for llama-3-2-1b** (peak L11 drop=0.606, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
