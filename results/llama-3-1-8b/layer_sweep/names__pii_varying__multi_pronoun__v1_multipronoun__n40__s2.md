# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L19-L27) | L12 | 37.5% | 0.931 | 0.087 | 1/3 | 0.32 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L03 | 1.000 | 0.000 | 0.93 ⚠ | 1.000 | 1.000 | 1.000 |
| L04 | 0.944 | 0.048 | 0.62 ⚠ | 0.917 | 0.917 | 1.000 |
| L05 | 0.389 | 0.127 | 0.45 ⚠ | 0.417 | 0.250 | 0.500 |
| L06 | 0.597 | 0.168 | 0.47 ⚠ | 0.417 | 0.750 | 0.625 |
| L08 | 0.507 | 0.084 | 0.24 ⚠ | 0.417 | 0.583 | 0.521 |
| L09 | 0.875 | 0.217 | 0.20 | 1.000 | 1.000 | 0.625 |
| L10 | 0.833 | 0.289 | 0.26 ⚠ | 1.000 | 0.500 | 1.000 |
| L11 | 0.944 | 0.096 | 0.31 ⚠ | 0.833 | 1.000 | 1.000 |
| L12 | 0.931 | 0.087 | 0.32 ⚠ | 1.000 | 0.833 | 0.958 |
| L13 | 0.771 | 0.199 | 0.31 ⚠ | 0.667 | 1.000 | 0.646 |
| L14 | 0.785 | 0.118 | 0.29 ⚠ | 0.917 | 0.750 | 0.688 |
| L15 | 0.569 | 0.373 | 0.27 ⚠ | 0.333 | 1.000 | 0.375 |
| L16 | 0.833 | 0.289 | 0.23 ⚠ | 0.500 | 1.000 | 1.000 |
| L17 | 0.632 | 0.060 | 0.19 | 0.667 | 0.667 | 0.562 |
| L18 | 0.646 | 0.199 | 0.14 | 0.667 | 0.833 | 0.438 |
| L20 | 0.715 | 0.359 | 0.12 | 0.833 | 1.000 | 0.312 |
| L22 | 0.493 | 0.295 | 0.13 | 0.833 | 0.333 | 0.312 |
| L24 | 0.340 | 0.156 | 0.13 | 0.500 | 0.333 | 0.188 |
| L26 | 0.257 | 0.289 | 0.17 | 0.500 | 0.333 | -0.062 |
| L28 | 0.396 | 0.246 | 0.13 | 0.667 | 0.333 | 0.188 |
| L30 | 0.264 | 0.206 | 0.18 | 0.500 | 0.167 | 0.125 |
| L32 | 0.278 | 0.255 | 0.14 | 0.000 | 0.333 | 0.500 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-1-8b** (peak L12 drop=0.931, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
