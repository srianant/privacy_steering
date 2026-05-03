# ad-hoc Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__names__pii_varying__pronoun__v1_rich.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__pronoun__v1_rich.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L22-L31) | L15 | 41.7% | 0.396 | 0.047 | 3/3 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.277 | 0.085 | 0.220 | 0.237 | 0.375 |
| L02 | 0.190 | 0.103 | 0.121 | 0.140 | 0.308 |
| L03 | 0.246 | 0.039 | 0.220 | 0.228 | 0.292 |
| L04 | 0.116 | 0.082 | 0.053 | 0.088 | 0.208 |
| L05 | 0.282 | 0.109 | 0.174 | 0.281 | 0.392 |
| L06 | 0.116 | 0.022 | 0.098 | 0.140 | 0.108 |
| L07 | 0.082 | 0.006 | 0.076 | 0.088 | 0.083 |
| L08 | 0.277 | 0.043 | 0.326 | 0.246 | 0.258 |
| L09 | 0.066 | 0.005 | 0.061 | 0.070 | 0.067 |
| L10 | 0.225 | 0.037 | 0.197 | 0.211 | 0.267 |
| L11 | 0.230 | 0.039 | 0.205 | 0.211 | 0.275 |
| L12 | 0.312 | 0.015 | 0.295 | 0.316 | 0.325 |
| L13 | 0.205 | 0.039 | 0.182 | 0.184 | 0.250 |
| L14 | 0.264 | 0.060 | 0.205 | 0.263 | 0.325 |
| L15 | 0.396 | 0.047 | 0.341 | 0.421 | 0.425 |
| L16 | 0.123 | 0.067 | 0.091 | 0.079 | 0.200 |
| L17 | 0.164 | 0.010 | 0.159 | 0.158 | 0.175 |
| L18 | 0.171 | 0.035 | 0.182 | 0.132 | 0.200 |
| L19 | 0.229 | 0.020 | 0.250 | 0.211 | 0.225 |
| L20 | 0.230 | 0.039 | 0.205 | 0.211 | 0.275 |
| L21 | 0.247 | 0.018 | 0.227 | 0.263 | 0.250 |
| L22 | 0.130 | 0.027 | 0.159 | 0.105 | 0.125 |
| L23 | 0.182 | 0.026 | 0.159 | 0.211 | 0.175 |
| L24 | 0.115 | 0.010 | 0.114 | 0.105 | 0.125 |
| L25 | 0.164 | 0.010 | 0.159 | 0.158 | 0.175 |
| L26 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L27 | 0.115 | 0.010 | 0.114 | 0.105 | 0.125 |
| L28 | 0.171 | 0.035 | 0.182 | 0.132 | 0.200 |
| L29 | 0.180 | 0.021 | 0.182 | 0.158 | 0.200 |
| L30 | 0.180 | 0.021 | 0.182 | 0.158 | 0.200 |
| L31 | 0.181 | 0.038 | 0.159 | 0.158 | 0.225 |
| L32 | 0.164 | 0.010 | 0.159 | 0.158 | 0.175 |
| L33 | 0.146 | 0.037 | 0.159 | 0.105 | 0.175 |
| L34 | 0.131 | 0.023 | 0.136 | 0.105 | 0.150 |
| L35 | 0.092 | 0.034 | 0.106 | 0.053 | 0.117 |
| L36 | 0.093 | 0.011 | 0.083 | 0.105 | 0.092 |

## Verdict for this model

**names did not pass cleanness+in-band for qwen-3-8b** (peak L15 drop=0.396, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
