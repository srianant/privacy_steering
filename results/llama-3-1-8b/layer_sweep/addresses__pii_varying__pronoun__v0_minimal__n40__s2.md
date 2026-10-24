# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__addresses__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__pronoun__v0_minimal__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L08) | L06 | 18.8% | 0.630 | 0.454 | 2/3 | 0.17 | ❌ | ✅ | in-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 0.54 ⚠ | 1.000 | 1.000 | 1.000 |
| L03 | 0.482 | 0.216 | 0.80 ⚠ | 0.556 | 0.238 | 0.652 |
| L04 | 0.643 | 0.240 | 0.22 ⚠ | 0.417 | 0.619 | 0.894 |
| L05 | 0.805 | 0.068 | 0.15 | 0.854 | 0.833 | 0.727 |
| L06 | 0.630 | 0.454 | 0.17 | 0.903 | 0.881 | 0.106 |
| L07 | 0.470 | 0.294 | 0.18 | 0.583 | 0.690 | 0.136 |
| L08 | 0.598 | 0.164 | 0.23 ⚠ | 0.479 | 0.786 | 0.530 |
| L10 | 0.197 | 0.306 | 0.08 | 0.465 | 0.262 | -0.136 |
| L12 | -0.177 | 0.223 | 0.12 | 0.069 | -0.238 | -0.364 |
| L14 | -0.452 | 0.254 | 0.03 | -0.160 | -0.619 | -0.576 |
| L16 | -0.208 | 0.303 | 0.07 | 0.104 | -0.500 | -0.227 |
| L18 | 0.106 | 0.267 | 0.01 | 0.410 | 0.000 | -0.091 |
| L20 | -0.351 | 0.194 | 0.03 | -0.208 | -0.571 | -0.273 |
| L22 | 0.164 | 0.132 | 0.02 | 0.264 | 0.214 | 0.015 |
| L24 | -0.130 | 0.232 | 0.02 | -0.083 | -0.381 | 0.076 |
| L26 | -0.209 | 0.338 | 0.03 | 0.097 | -0.571 | -0.152 |
| L28 | -0.325 | 0.276 | 0.02 | -0.181 | -0.643 | -0.152 |
| L30 | -0.243 | 0.171 | 0.02 | -0.208 | -0.429 | -0.091 |
| L32 | -0.078 | 0.199 | 0.03 | -0.194 | -0.190 | 0.152 |

## Verdict for this model

**addresses did not pass cleanness+in-band for llama-3-1-8b** (peak L06 drop=0.630, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
