# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L19-L27) | L07 | 21.9% | 0.876 | 0.052 | 3/3 | ✅ | ❌ | out-of-band-clean |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.663 | 0.123 | 0.549 | 0.793 | 0.645 |
| L02 | 0.700 | 0.141 | 0.605 | 0.633 | 0.862 |
| L03 | 0.783 | 0.016 | 0.765 | 0.787 | 0.797 |
| L04 | 0.802 | 0.044 | 0.759 | 0.800 | 0.848 |
| L05 | 0.581 | 0.018 | 0.568 | 0.573 | 0.601 |
| L06 | 0.775 | 0.043 | 0.772 | 0.733 | 0.819 |
| L07 | 0.876 | 0.052 | 0.852 | 0.840 | 0.935 |
| L08 | 0.777 | 0.081 | 0.741 | 0.720 | 0.870 |
| L09 | 0.632 | 0.033 | 0.667 | 0.600 | 0.630 |
| L10 | 0.729 | 0.091 | 0.679 | 0.673 | 0.833 |
| L11 | 0.451 | 0.012 | 0.463 | 0.440 | 0.449 |
| L12 | 0.636 | 0.060 | 0.617 | 0.587 | 0.703 |
| L13 | 0.715 | 0.047 | 0.667 | 0.760 | 0.717 |
| L14 | 0.681 | 0.015 | 0.667 | 0.680 | 0.696 |
| L15 | 0.795 | 0.032 | 0.759 | 0.820 | 0.804 |
| L16 | 0.773 | 0.010 | 0.778 | 0.780 | 0.761 |
| L17 | 0.632 | 0.057 | 0.586 | 0.613 | 0.696 |
| L18 | 0.542 | 0.051 | 0.512 | 0.513 | 0.601 |
| L19 | 0.405 | 0.056 | 0.407 | 0.460 | 0.348 |
| L20 | 0.287 | 0.015 | 0.278 | 0.280 | 0.304 |
| L21 | 0.294 | 0.014 | 0.278 | 0.300 | 0.304 |
| L22 | 0.295 | 0.034 | 0.259 | 0.300 | 0.326 |
| L23 | 0.238 | 0.096 | 0.167 | 0.200 | 0.348 |
| L24 | 0.369 | 0.005 | 0.364 | 0.373 | 0.370 |
| L25 | 0.294 | 0.049 | 0.309 | 0.333 | 0.239 |
| L26 | 0.123 | 0.016 | 0.105 | 0.133 | 0.130 |
| L27 | 0.162 | 0.025 | 0.179 | 0.133 | 0.174 |
| L28 | 0.295 | 0.027 | 0.278 | 0.280 | 0.326 |
| L29 | 0.246 | 0.011 | 0.259 | 0.240 | 0.239 |
| L30 | 0.261 | 0.021 | 0.259 | 0.240 | 0.283 |
| L31 | 0.179 | 0.058 | 0.123 | 0.173 | 0.239 |
| L32 | 0.433 | 0.032 | 0.463 | 0.400 | 0.435 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-1-8b** (peak L07 drop=0.876, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
