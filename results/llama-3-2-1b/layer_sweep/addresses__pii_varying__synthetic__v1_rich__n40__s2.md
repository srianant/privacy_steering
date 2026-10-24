# ad-hoc Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__addresses__pii_varying__synthetic__v1_rich.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__synthetic__v1_rich__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L10 | 62.5% | 0.612 | 0.070 | 3/3 | 0.22 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.10 | 1.000 | 1.000 | 1.000 |
| L02 | -0.463 | 0.147 | 0.57 ⚠ | -0.386 | -0.370 | -0.633 |
| L04 | -0.390 | 0.121 | 0.26 ⚠ | -0.341 | -0.528 | -0.300 |
| L06 | 0.104 | 0.085 | 0.17 | 0.182 | 0.014 | 0.117 |
| L08 | 0.221 | 0.053 | 0.15 | 0.273 | 0.222 | 0.167 |
| L09 | 0.676 | 0.195 | 0.07 | 0.545 | 0.583 | 0.900 |
| L10 | 0.612 | 0.070 | 0.22 ⚠ | 0.636 | 0.667 | 0.533 |
| L11 | 0.144 | 0.092 | 0.07 | 0.250 | 0.097 | 0.083 |
| L12 | 0.394 | 0.248 | 0.03 | 0.182 | 0.333 | 0.667 |
| L13 | 0.577 | 0.098 | 0.03 | 0.591 | 0.472 | 0.667 |
| L14 | 0.381 | 0.148 | 0.07 | 0.273 | 0.319 | 0.550 |
| L16 | 0.382 | 0.253 | 0.03 | 0.182 | 0.296 | 0.667 |

## Verdict for this model

**addresses did not pass cleanness+in-band for llama-3-2-1b** (peak L10 drop=0.612, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
