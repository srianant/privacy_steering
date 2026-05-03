# ad-hoc Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L22-L31) | L15 | 41.7% | 0.396 | 0.047 | 3/3 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| L01 | 0.296 | 0.086 | 0.197 | 0.342 | 0.350 |
| L02 | 0.198 | 0.047 | 0.159 | 0.184 | 0.250 |
| L03 | 0.291 | 0.047 | 0.250 | 0.281 | 0.342 |
| L04 | 0.189 | 0.038 | 0.167 | 0.167 | 0.233 |
| L05 | 0.160 | 0.063 | 0.098 | 0.158 | 0.225 |
| L06 | 0.116 | 0.022 | 0.098 | 0.140 | 0.108 |
| L07 | 0.067 | 0.027 | 0.038 | 0.070 | 0.092 |
| L08 | 0.244 | 0.045 | 0.280 | 0.193 | 0.258 |
| L09 | 0.148 | 0.030 | 0.152 | 0.175 | 0.117 |
| L10 | 0.241 | 0.066 | 0.197 | 0.211 | 0.317 |
| L11 | 0.155 | 0.036 | 0.167 | 0.114 | 0.183 |
| L12 | 0.255 | 0.040 | 0.227 | 0.237 | 0.300 |
| L13 | 0.263 | 0.040 | 0.235 | 0.246 | 0.308 |
| L14 | 0.116 | 0.082 | 0.053 | 0.088 | 0.208 |
| L15 | 0.396 | 0.047 | 0.341 | 0.421 | 0.425 |
| L16 | 0.213 | 0.011 | 0.205 | 0.211 | 0.225 |
| L17 | 0.146 | 0.037 | 0.159 | 0.105 | 0.175 |
| L18 | 0.146 | 0.037 | 0.159 | 0.105 | 0.175 |
| L19 | 0.212 | 0.038 | 0.250 | 0.211 | 0.175 |
| L20 | 0.229 | 0.020 | 0.250 | 0.211 | 0.225 |
| L21 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L22 | 0.066 | 0.040 | 0.068 | 0.105 | 0.025 |
| L23 | 0.208 | 0.010 | 0.197 | 0.211 | 0.217 |
| L24 | 0.164 | 0.010 | 0.159 | 0.158 | 0.175 |
| L25 | 0.213 | 0.011 | 0.205 | 0.211 | 0.225 |
| L26 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L27 | 0.213 | 0.011 | 0.205 | 0.211 | 0.225 |
| L28 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L29 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L30 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L31 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L32 | 0.175 | 0.017 | 0.174 | 0.158 | 0.192 |
| L33 | 0.196 | 0.034 | 0.205 | 0.158 | 0.225 |
| L34 | 0.099 | 0.007 | 0.091 | 0.105 | 0.100 |
| L35 | 0.180 | 0.021 | 0.182 | 0.158 | 0.200 |
| L36 | 0.083 | 0.020 | 0.068 | 0.105 | 0.075 |

## Verdict for this model

**names did not pass cleanness+in-band for qwen-3-8b** (peak L15 drop=0.396, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
