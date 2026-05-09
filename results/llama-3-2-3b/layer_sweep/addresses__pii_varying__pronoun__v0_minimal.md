# ad-hoc Layer Sweep — llama-3-2-3b (`/Users/admin/llama_3_2_3b_hf`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-3b__addresses__pii_varying__pronoun__v0_minimal.md`.

Model: `/Users/admin/llama_3_2_3b_hf` (28 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-3b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L07) | L05 | 17.9% | 0.497 | 0.053 | 3/3 | ❌ | ✅ | in-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.221 | 0.105 | 0.339 | 0.141 | 0.182 |
| L02 | -0.275 | 0.050 | -0.247 | -0.245 | -0.333 |
| L03 | -0.016 | 0.016 | 0.000 | -0.031 | -0.016 |
| L04 | 0.352 | 0.067 | 0.333 | 0.297 | 0.427 |
| L05 | 0.497 | 0.053 | 0.557 | 0.458 | 0.474 |
| L06 | 0.269 | 0.078 | 0.224 | 0.224 | 0.359 |
| L07 | 0.133 | 0.138 | 0.207 | -0.026 | 0.219 |
| L08 | 0.128 | 0.035 | 0.092 | 0.161 | 0.130 |
| L09 | 0.350 | 0.019 | 0.362 | 0.328 | 0.359 |
| L10 | 0.009 | 0.024 | -0.006 | 0.036 | -0.005 |
| L11 | 0.077 | 0.062 | 0.144 | 0.021 | 0.068 |
| L12 | 0.253 | 0.021 | 0.270 | 0.229 | 0.260 |
| L13 | -0.588 | 0.082 | -0.649 | -0.620 | -0.495 |
| L14 | 0.113 | 0.031 | 0.109 | 0.083 | 0.146 |
| L15 | 0.098 | 0.022 | 0.121 | 0.094 | 0.078 |
| L16 | 0.131 | 0.005 | 0.132 | 0.125 | 0.135 |
| L17 | 0.297 | 0.010 | 0.287 | 0.297 | 0.307 |
| L18 | 0.320 | 0.032 | 0.356 | 0.297 | 0.307 |
| L19 | 0.276 | 0.006 | 0.270 | 0.281 | 0.276 |
| L20 | 0.237 | 0.032 | 0.201 | 0.250 | 0.260 |
| L21 | 0.104 | 0.011 | 0.115 | 0.094 | 0.104 |
| L22 | 0.093 | 0.005 | 0.098 | 0.094 | 0.089 |
| L23 | 0.083 | 0.031 | 0.098 | 0.047 | 0.104 |
| L24 | 0.196 | 0.040 | 0.161 | 0.188 | 0.240 |
| L25 | 0.044 | 0.025 | 0.029 | 0.031 | 0.073 |
| L26 | 0.007 | 0.021 | 0.011 | -0.016 | 0.026 |
| L27 | 0.127 | 0.034 | 0.126 | 0.094 | 0.161 |
| L28 | 0.336 | 0.018 | 0.356 | 0.328 | 0.323 |

## Verdict for this model

**addresses did not pass cleanness+in-band for llama-3-2-3b** (peak L05 drop=0.497, in-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
