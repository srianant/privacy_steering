# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__addresses__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__pronoun__v0_minimal.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L08) | L05 | 15.6% | 0.663 | 0.018 | 3/3 | ✅ | ✅ | in-band-clean |

## addresses per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.197 | 0.075 | 0.262 | 0.116 | 0.214 |
| L02 | -0.232 | 0.083 | -0.194 | -0.327 | -0.175 |
| L03 | -0.009 | 0.124 | 0.083 | -0.149 | 0.039 |
| L04 | -0.149 | 0.063 | -0.076 | -0.182 | -0.189 |
| L05 | 0.663 | 0.018 | 0.650 | 0.655 | 0.683 |
| L06 | 0.234 | 0.060 | 0.242 | 0.170 | 0.289 |
| L07 | 0.043 | 0.167 | 0.236 | -0.067 | -0.039 |
| L08 | 0.459 | 0.008 | 0.463 | 0.450 | 0.464 |
| L09 | 0.348 | 0.015 | 0.363 | 0.347 | 0.333 |
| L10 | -0.053 | 0.177 | 0.141 | -0.095 | -0.206 |
| L11 | -0.221 | 0.138 | -0.062 | -0.294 | -0.308 |
| L12 | -0.074 | 0.153 | 0.097 | -0.118 | -0.200 |
| L13 | -0.043 | 0.137 | 0.111 | -0.087 | -0.153 |
| L14 | -0.129 | 0.184 | 0.082 | -0.214 | -0.256 |
| L15 | -0.202 | 0.139 | -0.051 | -0.230 | -0.325 |
| L16 | -0.225 | 0.246 | 0.058 | -0.389 | -0.344 |
| L17 | -0.088 | 0.084 | -0.003 | -0.090 | -0.172 |
| L18 | 0.020 | 0.052 | 0.064 | -0.037 | 0.033 |
| L19 | -0.170 | 0.071 | -0.103 | -0.245 | -0.161 |
| L20 | -0.090 | 0.043 | -0.093 | -0.131 | -0.044 |
| L21 | -0.023 | 0.040 | -0.037 | -0.055 | 0.022 |
| L22 | 0.006 | 0.042 | 0.001 | -0.033 | 0.050 |
| L23 | 0.131 | 0.029 | 0.115 | 0.113 | 0.164 |
| L24 | 0.126 | 0.033 | 0.108 | 0.106 | 0.164 |
| L25 | -0.016 | 0.063 | -0.022 | -0.075 | 0.050 |
| L26 | -0.005 | 0.080 | -0.022 | -0.075 | 0.083 |
| L27 | 0.056 | 0.024 | 0.080 | 0.031 | 0.056 |
| L28 | 0.073 | 0.076 | 0.090 | -0.010 | 0.139 |
| L29 | 0.027 | 0.027 | 0.046 | -0.005 | 0.039 |
| L30 | -0.065 | 0.077 | -0.044 | -0.149 | 0.000 |
| L31 | -0.025 | 0.050 | 0.033 | -0.052 | -0.056 |
| L32 | 0.046 | 0.070 | 0.119 | -0.021 | 0.039 |

## Verdict for this model

**addresses transferred clean and in-band for llama-3-1-8b** (peak L05 drop=0.663). Per criteria commit §B: contributes to outcome **B1 / B2** depending on the other PII type's results.
