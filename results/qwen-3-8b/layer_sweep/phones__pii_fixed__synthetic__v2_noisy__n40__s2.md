# Phase 1.1 Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__phones__pii_fixed__synthetic__v2_noisy.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__phones__pii_fixed__synthetic__v2_noisy__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L09) | L04 | 11.1% | 0.000 | 0.000 | 2/3 | 0.03 | ❌ | ✅ | in-band-unclean |

## phones per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 0.905 | 0.165 | 0.46 ⚠ | 1.000 | 0.714 | 1.000 |
| L02 | -0.074 | 0.175 | 0.03 | 0.100 | -0.071 | -0.250 |
| L03 | -0.214 | 0.258 | 0.07 | 0.000 | -0.143 | -0.500 |
| L04 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L05 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L06 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L07 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L08 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L10 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L12 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L14 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L16 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L18 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L20 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L22 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L24 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L26 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L28 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L30 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L32 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L34 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |
| L36 | 0.000 | 0.000 | 0.03 | 0.000 | 0.000 | 0.000 |

## Verdict for this model

**phones did not pass cleanness+in-band for qwen-3-8b** (peak L04 drop=0.000, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
