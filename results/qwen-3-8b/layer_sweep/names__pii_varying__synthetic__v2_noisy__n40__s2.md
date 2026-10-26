# ad-hoc Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__names__pii_varying__synthetic__v2_noisy.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__synthetic__v2_noisy__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L22-L31) | L02 | 5.6% | 0.453 | 0.095 | 3/3 | 0.08 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.99 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 0.453 | 0.095 | 0.08 | 0.562 | 0.409 | 0.389 |
| L03 | 0.320 | 0.232 | 0.11 | 0.312 | 0.091 | 0.556 |
| L04 | 0.325 | 0.089 | 0.11 | 0.292 | 0.258 | 0.426 |
| L05 | 0.421 | 0.169 | 0.12 | 0.500 | 0.227 | 0.537 |
| L06 | 0.416 | 0.133 | 0.11 | 0.438 | 0.273 | 0.537 |
| L07 | 0.188 | 0.085 | 0.06 | 0.250 | 0.091 | 0.222 |
| L08 | 0.172 | 0.123 | 0.08 | 0.312 | 0.091 | 0.111 |
| L10 | 0.062 | 0.108 | 0.09 | 0.188 | 0.000 | 0.000 |
| L12 | 0.081 | 0.096 | 0.08 | 0.188 | 0.000 | 0.056 |
| L14 | 0.172 | 0.123 | 0.08 | 0.312 | 0.091 | 0.111 |
| L16 | 0.151 | 0.087 | 0.08 | 0.250 | 0.091 | 0.111 |
| L18 | 0.078 | 0.077 | 0.10 | 0.167 | 0.030 | 0.037 |
| L20 | 0.002 | 0.059 | 0.07 | 0.062 | 0.000 | -0.056 |
| L22 | 0.021 | 0.036 | 0.09 | 0.062 | 0.000 | 0.000 |
| L24 | 0.021 | 0.036 | 0.07 | 0.062 | 0.000 | 0.000 |
| L26 | 0.021 | 0.036 | 0.06 | 0.062 | 0.000 | 0.000 |
| L28 | 0.062 | 0.108 | 0.09 | 0.188 | 0.000 | 0.000 |
| L30 | 0.062 | 0.108 | 0.05 | 0.188 | 0.000 | 0.000 |
| L32 | 0.062 | 0.108 | 0.09 | 0.188 | 0.000 | 0.000 |
| L34 | 0.062 | 0.108 | 0.06 | 0.188 | 0.000 | 0.000 |
| L36 | 0.062 | 0.108 | 0.08 | 0.188 | 0.000 | 0.000 |

## Verdict for this model

**names did not pass cleanness+in-band for qwen-3-8b** (peak L02 drop=0.453, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
