# ad-hoc Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L10-L14) | L02 | 12.5% | 1.000 | 0.000 | 3/3 | ✅ | ❌ | out-of-band-clean |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L03 | 0.485 | 0.107 | 0.430 | 0.417 | 0.608 |
| L04 | 0.982 | 0.030 | 1.000 | 0.947 | 1.000 |
| L05 | 0.891 | 0.007 | 0.895 | 0.895 | 0.882 |
| L06 | 0.945 | 0.004 | 0.947 | 0.947 | 0.941 |
| L07 | 0.963 | 0.032 | 0.947 | 1.000 | 0.941 |
| L08 | 0.982 | 0.030 | 1.000 | 0.947 | 1.000 |
| L09 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L10 | 0.982 | 0.015 | 0.974 | 0.974 | 1.000 |
| L11 | 0.934 | 0.007 | 0.930 | 0.930 | 0.941 |
| L12 | 0.744 | 0.014 | 0.732 | 0.759 | 0.740 |
| L13 | 0.706 | 0.119 | 0.754 | 0.570 | 0.794 |
| L14 | 0.710 | 0.060 | 0.658 | 0.776 | 0.696 |
| L15 | 0.623 | 0.076 | 0.579 | 0.711 | 0.578 |
| L16 | 0.549 | 0.028 | 0.518 | 0.570 | 0.559 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-2-1b** (peak L02 drop=1.000, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
