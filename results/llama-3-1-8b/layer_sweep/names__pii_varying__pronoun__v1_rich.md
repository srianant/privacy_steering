# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__names__pii_varying__pronoun__v1_rich.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__pronoun__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L19-L27) | L04 | 12.5% | 0.904 | 0.026 | 3/3 | ✅ | ❌ | out-of-band-clean |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.960 | 0.003 | 0.963 | 0.960 | 0.957 |
| L02 | 0.771 | 0.066 | 0.796 | 0.820 | 0.696 |
| L03 | 0.744 | 0.033 | 0.710 | 0.747 | 0.775 |
| L04 | 0.904 | 0.026 | 0.877 | 0.907 | 0.928 |
| L05 | 0.639 | 0.062 | 0.599 | 0.607 | 0.710 |
| L06 | 0.548 | 0.054 | 0.549 | 0.493 | 0.601 |
| L07 | 0.872 | 0.017 | 0.858 | 0.867 | 0.891 |
| L08 | 0.638 | 0.138 | 0.556 | 0.560 | 0.797 |
| L09 | 0.791 | 0.038 | 0.833 | 0.780 | 0.761 |
| L10 | 0.517 | 0.035 | 0.481 | 0.520 | 0.551 |
| L11 | 0.693 | 0.013 | 0.691 | 0.707 | 0.681 |
| L12 | 0.742 | 0.029 | 0.710 | 0.747 | 0.768 |
| L13 | 0.765 | 0.054 | 0.728 | 0.827 | 0.739 |
| L14 | 0.700 | 0.004 | 0.704 | 0.700 | 0.696 |
| L15 | 0.734 | 0.028 | 0.704 | 0.760 | 0.739 |
| L16 | 0.647 | 0.016 | 0.630 | 0.660 | 0.652 |
| L17 | 0.591 | 0.041 | 0.549 | 0.593 | 0.630 |
| L18 | 0.467 | 0.041 | 0.512 | 0.433 | 0.457 |
| L19 | 0.374 | 0.020 | 0.352 | 0.380 | 0.391 |
| L20 | 0.210 | 0.077 | 0.179 | 0.153 | 0.297 |
| L21 | 0.224 | 0.078 | 0.142 | 0.233 | 0.297 |
| L22 | 0.199 | 0.106 | 0.093 | 0.200 | 0.304 |
| L23 | 0.127 | 0.099 | 0.049 | 0.093 | 0.239 |
| L24 | 0.261 | 0.105 | 0.160 | 0.253 | 0.370 |
| L25 | 0.236 | 0.049 | 0.185 | 0.240 | 0.283 |
| L26 | 0.067 | 0.059 | 0.086 | 0.113 | 0.000 |
| L27 | 0.058 | 0.040 | 0.012 | 0.073 | 0.087 |
| L28 | 0.178 | 0.092 | 0.111 | 0.140 | 0.283 |
| L29 | 0.062 | 0.041 | 0.037 | 0.040 | 0.109 |
| L30 | 0.212 | 0.102 | 0.130 | 0.180 | 0.326 |
| L31 | 0.152 | 0.065 | 0.086 | 0.153 | 0.217 |
| L32 | 0.392 | 0.033 | 0.426 | 0.360 | 0.391 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-1-8b** (peak L04 drop=0.904, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
