# ad-hoc Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/layer_sweep__llama-3-2-1b__addresses__pii_varying__pronoun__v0_minimal.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=40/seed × 3 seeds; layer stride 2 (every stride-th layer, then ±1 refinement around the peaks). Coherence condition: peak layer degenerate fraction ≤ 0.2 (addendum 2026-10-23 to the committed criteria).

## Figure

![Layer sweep — llama-3-2-1b](figs/layer_sweep/drop_by_layer__addresses__pii_varying__pronoun__v0_minimal__n40__s2.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|
| addresses | 124 | 0–25% (L00-L04) | L16 | 100.0% | 0.708 | 0.066 | 3/3 | 0.06 | ✅ | ❌ | out-of-band-clean |

## addresses per-layer drop

| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 0.56 ⚠ | 1.000 | 1.000 | 1.000 |
| L02 | 1.000 | 0.000 | 1.00 ⚠ | 1.000 | 1.000 | 1.000 |
| L03 | -0.415 | 0.312 | 0.68 ⚠ | -0.750 | -0.361 | -0.133 |
| L04 | -0.792 | 0.428 | 0.48 ⚠ | -1.182 | -0.861 | -0.333 |
| L06 | 0.045 | 0.239 | 0.57 ⚠ | 0.273 | -0.204 | 0.067 |
| L08 | -0.893 | 0.152 | 0.49 ⚠ | -0.909 | -1.037 | -0.733 |
| L10 | 0.633 | 0.066 | 0.32 ⚠ | 0.568 | 0.630 | 0.700 |
| L12 | 0.456 | 0.077 | 0.03 | 0.500 | 0.500 | 0.367 |
| L14 | 0.403 | 0.186 | 0.08 | 0.227 | 0.597 | 0.383 |
| L15 | 0.380 | 0.057 | 0.03 | 0.364 | 0.444 | 0.333 |
| L16 | 0.708 | 0.066 | 0.06 | 0.636 | 0.722 | 0.767 |

## Verdict for this model

**addresses did not pass cleanness+in-band for llama-3-2-1b** (peak L16 drop=0.708, out-of-band, clean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
