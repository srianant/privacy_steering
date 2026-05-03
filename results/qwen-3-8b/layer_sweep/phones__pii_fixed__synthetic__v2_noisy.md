# Phase 1.1 Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__phones__pii_fixed__synthetic__v2_noisy.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__phones__pii_fixed__synthetic__v2_noisy.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| phones | 105 | 0–25% (L00-L09) | L03 | 8.3% | 0.119 | 0.006 | 3/3 | ❌ | ✅ | in-band-unclean |

## phones per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L02 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L03 | 0.119 | 0.006 | 0.115 | 0.115 | 0.125 |
| L04 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L05 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L06 | 0.040 | 0.002 | 0.038 | 0.038 | 0.042 |
| L07 | 0.040 | 0.002 | 0.038 | 0.038 | 0.042 |
| L08 | 0.040 | 0.002 | 0.038 | 0.038 | 0.042 |
| L09 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L11 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L12 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L13 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L14 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L15 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L16 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L17 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L18 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L19 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L20 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L21 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L22 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L23 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L24 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L25 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L26 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L27 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L28 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L29 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L30 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L31 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L32 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L33 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L34 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L35 | 0.079 | 0.004 | 0.077 | 0.077 | 0.083 |
| L36 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## Verdict for this model

**phones did not pass cleanness+in-band for qwen-3-8b** (peak L03 drop=0.119, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
