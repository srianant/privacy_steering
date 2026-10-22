# Phase 2.1 Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §B (commit `de5fbf0`, 2026-04-28). This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/canonical.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__canonical.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L10-L14) | L09 | 56.2% | 0.914 | 0.004 | 1/3 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.783 | 0.153 | 0.708 | 0.958 | 0.682 |
| L03 | 0.699 | 0.085 | 0.625 | 0.792 | 0.682 |
| L04 | 0.687 | 0.035 | 0.667 | 0.667 | 0.727 |
| L05 | 0.871 | 0.055 | 0.854 | 0.826 | 0.932 |
| L06 | 0.785 | 0.011 | 0.792 | 0.792 | 0.773 |
| L07 | 0.691 | 0.067 | 0.729 | 0.729 | 0.614 |
| L08 | 0.892 | 0.056 | 0.875 | 0.847 | 0.955 |
| L09 | 0.914 | 0.004 | 0.917 | 0.917 | 0.909 |
| L10 | 0.914 | 0.004 | 0.917 | 0.917 | 0.909 |
| L11 | 0.770 | 0.130 | 0.917 | 0.667 | 0.727 |
| L12 | 0.596 | 0.148 | 0.750 | 0.583 | 0.455 |
| L13 | 0.630 | 0.303 | 0.479 | 0.979 | 0.432 |
| L14 | 0.697 | 0.155 | 0.625 | 0.875 | 0.591 |
| L15 | 0.889 | 0.096 | 0.833 | 0.833 | 1.000 |
| L16 | 0.835 | 0.054 | 0.812 | 0.896 | 0.795 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-2-1b** (peak L09 drop=0.914, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
