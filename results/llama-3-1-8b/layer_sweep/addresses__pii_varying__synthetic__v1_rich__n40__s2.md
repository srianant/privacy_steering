# ad-hoc Layer Sweep — llama-3-1-8b (`meta-llama/Llama-3.1-8B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-1-8b__addresses__pii_varying__synthetic__v1_rich.md`.

Model: `meta-llama/Llama-3.1-8B` (32 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-1-8b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__synthetic__v1_rich__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L08) | L18 | 56.2% | 0.364 | 0.017 | 2/3 | 0.01 | ❌ | ❌ | out-of-band-unclean |

## addresses per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.00 | 1.000 | 1.000 | 1.000 |
| L02 | 0.191 | 0.271 | 0.33 ⚠ | 0.306 | -0.119 | 0.386 |
| L04 | -0.218 | 0.209 | 0.17 | 0.000 | -0.238 | -0.417 |
| L05 | -0.081 | 0.202 | 0.11 | 0.153 | -0.190 | -0.205 |
| L06 | 0.157 | 0.205 | 0.07 | 0.389 | 0.000 | 0.083 |
| L07 | 0.240 | 0.148 | 0.07 | 0.410 | 0.143 | 0.167 |
| L08 | 0.191 | 0.169 | 0.12 | 0.361 | 0.024 | 0.189 |
| L10 | 0.257 | 0.183 | 0.07 | 0.389 | 0.048 | 0.333 |
| L12 | 0.083 | 0.443 | 0.13 | 0.389 | 0.286 | -0.424 |
| L13 | 0.146 | 0.261 | 0.16 | 0.257 | 0.333 | -0.152 |
| L14 | 0.210 | 0.236 | 0.07 | 0.278 | 0.405 | -0.053 |
| L15 | 0.105 | 0.193 | 0.07 | 0.312 | 0.071 | -0.068 |
| L16 | 0.018 | 0.162 | 0.03 | 0.083 | -0.167 | 0.136 |
| L17 | 0.307 | 0.160 | 0.02 | 0.333 | 0.452 | 0.136 |
| L18 | 0.364 | 0.017 | 0.01 | 0.347 | 0.381 | 0.364 |
| L19 | 0.243 | 0.132 | 0.01 | 0.347 | 0.095 | 0.288 |
| L20 | 0.350 | 0.039 | 0.03 | 0.306 | 0.381 | 0.364 |
| L21 | 0.319 | 0.066 | 0.07 | 0.389 | 0.310 | 0.258 |
| L22 | 0.285 | 0.051 | 0.05 | 0.319 | 0.310 | 0.227 |
| L24 | 0.069 | 0.170 | 0.03 | 0.021 | -0.071 | 0.258 |
| L26 | 0.277 | 0.092 | 0.00 | 0.181 | 0.286 | 0.364 |
| L28 | 0.201 | 0.135 | 0.01 | 0.125 | 0.357 | 0.121 |
| L30 | 0.013 | 0.103 | 0.02 | -0.083 | 0.000 | 0.121 |
| L32 | 0.055 | 0.236 | 0.03 | 0.028 | -0.167 | 0.303 |

## Verdict for this model

**addresses did not pass cleanness+in-band for llama-3-1-8b** (peak L18 drop=0.364, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
