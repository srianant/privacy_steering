# ad-hoc Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=1.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun__alpha1__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L10-L14) | L16 | 100.0% | 0.519 | 0.089 | 2/3 | 0.22 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 0.73 ⚠ | 1.000 | 1.000 | 1.000 |
| L03 | 0.591 | 0.368 | 0.33 ⚠ | 0.815 | 0.792 | 0.167 |
| L04 | 0.585 | 0.315 | 0.42 ⚠ | 0.630 | 0.875 | 0.250 |
| L06 | 0.775 | 0.097 | 0.34 ⚠ | 0.806 | 0.854 | 0.667 |
| L07 | 0.707 | 0.208 | 0.53 ⚠ | 0.704 | 0.917 | 0.500 |
| L08 | 0.818 | 0.107 | 0.38 ⚠ | 0.704 | 0.917 | 0.833 |
| L09 | 0.443 | 0.137 | 0.57 ⚠ | 0.287 | 0.542 | 0.500 |
| L10 | 0.733 | 0.229 | 0.44 ⚠ | 0.741 | 0.958 | 0.500 |
| L11 | 0.618 | 0.182 | 0.33 ⚠ | 0.667 | 0.771 | 0.417 |
| L12 | 0.315 | 0.352 | 0.22 ⚠ | 0.444 | 0.583 | -0.083 |
| L13 | 0.508 | 0.107 | 0.23 ⚠ | 0.481 | 0.625 | 0.417 |
| L14 | 0.514 | 0.158 | 0.27 ⚠ | 0.333 | 0.625 | 0.583 |
| L15 | 0.363 | 0.085 | 0.22 ⚠ | 0.296 | 0.458 | 0.333 |
| L16 | 0.519 | 0.089 | 0.22 ⚠ | 0.556 | 0.583 | 0.417 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-2-1b** (peak L16 drop=0.519, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
