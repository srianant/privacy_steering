# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__names__pii_varying__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__synthetic__v2_noisy__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L19-L27) | L16 | 50.0% | 0.882 | 0.103 | 2/3 | 0.09 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 0.868 | 0.060 | 0.03 | 0.833 | 0.833 | 0.938 |
| L02 | 1.000 | 0.000 | 0.79 ⚠ | 1.000 | 1.000 | 1.000 |
| L03 | 0.500 | 0.000 | 0.44 ⚠ | 0.500 | 0.500 | 0.500 |
| L04 | 0.681 | 0.313 | 0.20 | 0.667 | 1.000 | 0.375 |
| L05 | 0.444 | 0.337 | 0.28 ⚠ | 0.250 | 0.250 | 0.833 |
| L06 | 0.542 | 0.423 | 0.15 | 0.917 | 0.083 | 0.625 |
| L07 | 0.764 | 0.251 | 0.26 ⚠ | 1.000 | 0.500 | 0.792 |
| L08 | 0.743 | 0.084 | 0.14 | 0.833 | 0.667 | 0.729 |
| L10 | 0.667 | 0.083 | 0.13 | 0.750 | 0.583 | 0.667 |
| L12 | 0.671 | 0.323 | 0.18 | 0.306 | 0.917 | 0.792 |
| L14 | 0.764 | 0.251 | 0.18 | 0.500 | 1.000 | 0.792 |
| L15 | 0.868 | 0.118 | 0.16 | 1.000 | 0.833 | 0.771 |
| L16 | 0.882 | 0.103 | 0.09 | 0.833 | 1.000 | 0.812 |
| L17 | 0.562 | 0.246 | 0.07 | 0.500 | 0.833 | 0.354 |
| L18 | 0.609 | 0.267 | 0.10 | 0.472 | 0.917 | 0.438 |
| L20 | 0.664 | 0.228 | 0.07 | 0.472 | 0.917 | 0.604 |
| L22 | 0.465 | 0.429 | 0.07 | 0.417 | 0.917 | 0.062 |
| L24 | 0.525 | 0.028 | 0.04 | 0.556 | 0.500 | 0.521 |
| L26 | 0.440 | 0.063 | 0.05 | 0.444 | 0.500 | 0.375 |
| L28 | 0.426 | 0.210 | 0.07 | 0.278 | 0.667 | 0.333 |
| L30 | 0.440 | 0.124 | 0.06 | 0.361 | 0.583 | 0.375 |
| L32 | 0.125 | 0.260 | 0.07 | 0.417 | -0.083 | 0.042 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-1-8b** (peak L16 drop=0.882, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
