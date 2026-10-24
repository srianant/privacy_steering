# ad-hoc Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 1.000 | 0.000 | 1/3 | 0.98 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 0.98 ⚠ | 1.000 | 1.000 | 1.000 |
| L03 | 0.505 | 0.187 | 0.88 ⚠ | 0.704 | 0.479 | 0.333 |
| L04 | 1.000 | 0.000 | 0.92 ⚠ | 1.000 | 1.000 | 1.000 |
| L05 | 0.852 | 0.170 | 0.87 ⚠ | 0.889 | 1.000 | 0.667 |
| L06 | 0.907 | 0.085 | 0.80 ⚠ | 0.889 | 1.000 | 0.833 |
| L08 | 1.000 | 0.000 | 0.69 ⚠ | 1.000 | 1.000 | 1.000 |
| L10 | 0.979 | 0.036 | 0.67 ⚠ | 1.000 | 0.938 | 1.000 |
| L12 | 0.711 | 0.149 | 0.35 ⚠ | 0.676 | 0.875 | 0.583 |
| L13 | 0.766 | 0.014 | 0.39 ⚠ | 0.778 | 0.771 | 0.750 |
| L14 | 0.619 | 0.158 | 0.24 ⚠ | 0.481 | 0.792 | 0.583 |
| L15 | 0.584 | 0.236 | 0.22 ⚠ | 0.481 | 0.854 | 0.417 |
| L16 | 0.606 | 0.271 | 0.23 ⚠ | 0.611 | 0.875 | 0.333 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-2-1b** (peak L02 drop=1.000, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
