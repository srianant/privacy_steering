# ad-hoc Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__addresses__pii_varying__pronoun__v0_minimal.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L09) | L06 | 16.7% | 0.253 | 0.069 | 2/3 | ❌ | ✅ | in-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.481 | 0.018 | 0.500 | 0.478 | 0.464 |
| L02 | 0.184 | 0.014 | 0.200 | 0.174 | 0.179 |
| L03 | 0.158 | 0.014 | 0.173 | 0.145 | 0.155 |
| L04 | 0.168 | 0.046 | 0.187 | 0.116 | 0.202 |
| L05 | 0.065 | 0.025 | 0.040 | 0.065 | 0.089 |
| L06 | 0.253 | 0.069 | 0.300 | 0.174 | 0.286 |
| L07 | 0.149 | 0.053 | 0.180 | 0.087 | 0.179 |
| L08 | 0.135 | 0.061 | 0.180 | 0.065 | 0.161 |
| L09 | 0.183 | 0.027 | 0.200 | 0.152 | 0.196 |
| L10 | 0.050 | 0.044 | 0.080 | 0.000 | 0.071 |
| L11 | 0.105 | 0.017 | 0.120 | 0.087 | 0.107 |
| L12 | 0.117 | 0.028 | 0.120 | 0.087 | 0.143 |
| L13 | 0.136 | 0.026 | 0.140 | 0.109 | 0.161 |
| L14 | 0.036 | 0.066 | -0.020 | 0.109 | 0.018 |
| L15 | 0.090 | 0.041 | 0.120 | 0.043 | 0.107 |
| L16 | 0.057 | 0.034 | 0.060 | 0.022 | 0.089 |
| L17 | 0.037 | 0.036 | 0.040 | 0.000 | 0.071 |
| L18 | 0.057 | 0.034 | 0.060 | 0.022 | 0.089 |
| L19 | 0.057 | 0.034 | 0.060 | 0.022 | 0.089 |
| L20 | 0.011 | 0.047 | 0.040 | -0.043 | 0.036 |
| L21 | -0.003 | 0.040 | 0.000 | -0.043 | 0.036 |
| L22 | 0.097 | 0.030 | 0.100 | 0.065 | 0.125 |
| L23 | 0.077 | 0.032 | 0.080 | 0.043 | 0.107 |
| L24 | 0.050 | 0.044 | 0.080 | 0.000 | 0.071 |
| L25 | 0.070 | 0.042 | 0.100 | 0.022 | 0.089 |
| L26 | 0.045 | 0.020 | 0.060 | 0.022 | 0.054 |
| L27 | 0.045 | 0.020 | 0.060 | 0.022 | 0.054 |
| L28 | 0.045 | 0.020 | 0.060 | 0.022 | 0.054 |
| L29 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L30 | 0.050 | 0.044 | 0.080 | 0.000 | 0.071 |
| L31 | 0.025 | 0.022 | 0.040 | 0.000 | 0.036 |
| L32 | 0.025 | 0.022 | 0.040 | 0.000 | 0.036 |
| L33 | 0.038 | 0.016 | 0.040 | 0.022 | 0.054 |
| L34 | 0.058 | 0.014 | 0.060 | 0.043 | 0.071 |
| L35 | 0.038 | 0.016 | 0.040 | 0.022 | 0.054 |
| L36 | 0.058 | 0.014 | 0.060 | 0.043 | 0.071 |

## Verdict for this model

**addresses did not pass cleanness+in-band for qwen-3-8b** (peak L06 drop=0.253, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
