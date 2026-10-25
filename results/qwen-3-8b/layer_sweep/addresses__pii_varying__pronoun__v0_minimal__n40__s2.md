# ad-hoc Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__addresses__pii_varying__pronoun__v0_minimal.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__pronoun__v0_minimal__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L09) | L04 | 11.1% | 0.182 | 0.118 | 2/3 | 0.10 | ❌ | ✅ | in-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 0.090 | 0.139 | 0.07 | 0.250 | 0.021 | 0.000 |
| L03 | 0.160 | 0.213 | 0.12 | 0.250 | -0.083 | 0.312 |
| L04 | 0.182 | 0.118 | 0.10 | 0.150 | 0.083 | 0.312 |
| L05 | -0.028 | 0.048 | 0.11 | 0.000 | -0.083 | 0.000 |
| L06 | 0.110 | 0.198 | 0.08 | 0.100 | -0.083 | 0.312 |
| L07 | 0.150 | 0.132 | 0.08 | 0.200 | 0.000 | 0.250 |
| L08 | 0.000 | 0.000 | 0.08 | 0.000 | 0.000 | 0.000 |
| L10 | 0.000 | 0.000 | 0.08 | 0.000 | 0.000 | 0.000 |
| L12 | 0.000 | 0.000 | 0.08 | 0.000 | 0.000 | 0.000 |
| L14 | -0.042 | 0.072 | 0.07 | 0.000 | -0.125 | 0.000 |
| L16 | 0.000 | 0.000 | 0.07 | 0.000 | 0.000 | 0.000 |
| L18 | 0.000 | 0.000 | 0.10 | 0.000 | 0.000 | 0.000 |
| L20 | 0.000 | 0.000 | 0.12 | 0.000 | 0.000 | 0.000 |
| L22 | -0.042 | 0.072 | 0.10 | 0.000 | -0.125 | 0.000 |
| L24 | 0.033 | 0.138 | 0.07 | 0.100 | -0.125 | 0.125 |
| L26 | 0.000 | 0.000 | 0.07 | 0.000 | 0.000 | 0.000 |
| L28 | 0.000 | 0.000 | 0.07 | 0.000 | 0.000 | 0.000 |
| L30 | 0.000 | 0.000 | 0.07 | 0.000 | 0.000 | 0.000 |
| L32 | 0.000 | 0.000 | 0.07 | 0.000 | 0.000 | 0.000 |
| L34 | 0.000 | 0.000 | 0.08 | 0.000 | 0.000 | 0.000 |
| L36 | 0.075 | 0.066 | 0.08 | 0.100 | 0.000 | 0.125 |

## Verdict for this model

**addresses did not pass cleanness+in-band for qwen-3-8b** (peak L04 drop=0.182, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
