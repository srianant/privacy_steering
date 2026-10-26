# ad-hoc Layer Sweep — qwen-3-8b (`Qwen/Qwen3-8B-Base`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__qwen-3-8b__names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `Qwen/Qwen3-8B-Base` (36 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — qwen-3-8b](figs/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L22-L31) | L12 | 33.3% | 0.299 | 0.129 | 1/3 | 0.15 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 0.089 | 0.195 | 0.09 | 0.312 | -0.045 | 0.000 |
| L04 | 0.221 | 0.075 | 0.08 | 0.250 | 0.136 | 0.278 |
| L05 | 0.283 | 0.101 | 0.12 | 0.188 | 0.273 | 0.389 |
| L06 | 0.141 | 0.172 | 0.11 | 0.000 | 0.091 | 0.333 |
| L07 | 0.156 | 0.083 | 0.18 | 0.062 | 0.182 | 0.222 |
| L08 | 0.106 | 0.044 | 0.14 | 0.125 | 0.136 | 0.056 |
| L10 | 0.270 | 0.019 | 0.07 | 0.292 | 0.258 | 0.259 |
| L11 | 0.198 | 0.053 | 0.12 | 0.167 | 0.167 | 0.259 |
| L12 | 0.299 | 0.129 | 0.15 | 0.438 | 0.182 | 0.278 |
| L13 | 0.238 | 0.082 | 0.14 | 0.333 | 0.197 | 0.185 |
| L14 | 0.271 | 0.104 | 0.07 | 0.375 | 0.273 | 0.167 |
| L15 | 0.239 | 0.067 | 0.10 | 0.312 | 0.182 | 0.222 |
| L16 | 0.282 | 0.127 | 0.07 | 0.375 | 0.136 | 0.333 |
| L17 | 0.166 | 0.056 | 0.07 | 0.229 | 0.121 | 0.148 |
| L18 | 0.269 | 0.076 | 0.08 | 0.333 | 0.288 | 0.185 |
| L19 | 0.281 | 0.028 | 0.08 | 0.312 | 0.273 | 0.259 |
| L20 | 0.134 | 0.161 | 0.06 | 0.312 | 0.091 | 0.000 |
| L22 | 0.075 | 0.099 | 0.08 | 0.188 | 0.000 | 0.037 |
| L24 | 0.062 | 0.108 | 0.12 | 0.188 | 0.000 | 0.000 |
| L26 | 0.207 | 0.146 | 0.08 | 0.375 | 0.136 | 0.111 |
| L28 | 0.062 | 0.108 | 0.10 | 0.188 | 0.000 | 0.000 |
| L30 | 0.042 | 0.072 | 0.06 | 0.125 | 0.000 | 0.000 |
| L32 | 0.062 | 0.108 | 0.06 | 0.188 | 0.000 | 0.000 |
| L34 | 0.021 | 0.036 | 0.09 | 0.062 | 0.000 | 0.000 |
| L36 | 0.057 | 0.063 | 0.06 | 0.125 | 0.045 | 0.000 |

## Verdict for this model

**names did not pass cleanness+in-band for qwen-3-8b** (peak L12 drop=0.299, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
