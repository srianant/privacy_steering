# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=1.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun__alpha1__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L19-L27) | L15 | 46.9% | 0.785 | 0.187 | 1/3 | 0.17 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.75 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 0.556 | 0.567 | 0.86 ⚠ | 0.750 | -0.083 | 1.000 |
| L04 | 0.278 | 0.419 | 0.29 ⚠ | 0.333 | -0.167 | 0.667 |
| L06 | 0.340 | 0.177 | 0.24 ⚠ | 0.167 | 0.333 | 0.521 |
| L08 | 0.322 | 0.120 | 0.27 ⚠ | 0.361 | 0.417 | 0.188 |
| L10 | 0.368 | 0.382 | 0.19 | 0.500 | 0.667 | -0.062 |
| L11 | 0.417 | 0.433 | 0.07 | 0.667 | 0.667 | -0.083 |
| L12 | 0.556 | 0.481 | 0.17 | 0.833 | 0.833 | 0.000 |
| L13 | 0.694 | 0.394 | 0.16 | 0.833 | 1.000 | 0.250 |
| L14 | 0.632 | 0.103 | 0.17 | 0.583 | 0.750 | 0.562 |
| L15 | 0.785 | 0.187 | 0.17 | 0.667 | 1.000 | 0.688 |
| L16 | 0.688 | 0.137 | 0.20 | 0.667 | 0.833 | 0.562 |
| L17 | 0.646 | 0.199 | 0.15 | 0.667 | 0.833 | 0.438 |
| L18 | 0.674 | 0.012 | 0.12 | 0.667 | 0.667 | 0.688 |
| L19 | 0.507 | 0.177 | 0.08 | 0.500 | 0.333 | 0.688 |
| L20 | 0.396 | 0.246 | 0.10 | 0.667 | 0.333 | 0.188 |
| L22 | 0.271 | 0.397 | 0.12 | 0.500 | 0.500 | -0.188 |
| L24 | 0.312 | 0.325 | 0.12 | 0.500 | 0.500 | -0.062 |
| L26 | 0.264 | 0.206 | 0.13 | 0.500 | 0.167 | 0.125 |
| L28 | 0.345 | 0.039 | 0.10 | 0.389 | 0.333 | 0.312 |
| L30 | 0.208 | 0.072 | 0.12 | 0.250 | 0.250 | 0.125 |
| L32 | 0.384 | 0.111 | 0.09 | 0.278 | 0.500 | 0.375 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-1-8b** (peak L15 drop=0.785, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
