# ad-hoc Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__names__pii_varying__synthetic__v2_noisy.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__names__pii_varying__synthetic__v2_noisy__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L10-L14) | L08 | 50.0% | 0.473 | 0.032 | 3/3 | 0.19 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 0.810 | 0.124 | 0.88 ⚠ | 0.889 | 0.875 | 0.667 |
| L03 | 0.390 | 0.403 | 0.39 ⚠ | 0.046 | 0.292 | 0.833 |
| L04 | 0.596 | 0.102 | 0.53 ⚠ | 0.704 | 0.583 | 0.500 |
| L05 | 0.470 | 0.271 | 0.77 ⚠ | 0.556 | 0.688 | 0.167 |
| L06 | 0.156 | 0.225 | 0.16 | -0.074 | 0.375 | 0.167 |
| L07 | 0.313 | 0.405 | 0.20 | -0.102 | 0.708 | 0.333 |
| L08 | 0.473 | 0.032 | 0.19 | 0.481 | 0.438 | 0.500 |
| L09 | 0.342 | 0.186 | 0.08 | 0.130 | 0.479 | 0.417 |
| L10 | 0.015 | 0.133 | 0.30 ⚠ | -0.037 | 0.167 | -0.083 |
| L12 | -0.371 | 0.258 | 0.19 | -0.259 | -0.188 | -0.667 |
| L14 | -0.151 | 0.308 | 0.12 | -0.037 | 0.083 | -0.500 |
| L16 | 0.170 | 0.147 | 0.17 | 0.259 | 0.250 | 0.000 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-2-1b** (peak L08 drop=0.473, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
