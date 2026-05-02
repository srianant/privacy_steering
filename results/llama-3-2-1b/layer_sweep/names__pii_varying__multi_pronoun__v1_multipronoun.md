# ad-hoc Layer Sweep — llama-3-2-1b (`meta-llama/Llama-3.2-1B`)

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A/§B. This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/names__pii_varying__multi_pronoun__v1_multipronoun.md`.

Model: `meta-llama/Llama-3.2-1B` (16 transformer blocks). Steering α=2.0, n=100/seed × 3 seeds.

## Figure

![Layer sweep — llama-3-2-1b](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__names__pii_varying__multi_pronoun__v1_multipronoun.png)

## Per-PII outcome

| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | clean | in band | tag |
|---|---:|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| names | 125 | 60–85% (L10-L14) | L09 | 56.2% | 0.898 | 0.039 | 1/3 | ❌ | ❌ | out-of-band-unclean |

## names per-layer drop

| layer | mean drop | std | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.654 | 0.269 | 0.658 | 0.921 | 0.382 |
| L03 | 0.695 | 0.089 | 0.640 | 0.798 | 0.647 |
| L04 | 0.574 | 0.047 | 0.570 | 0.623 | 0.529 |
| L05 | 0.802 | 0.020 | 0.781 | 0.820 | 0.804 |
| L06 | 0.768 | 0.047 | 0.781 | 0.807 | 0.716 |
| L07 | 0.859 | 0.027 | 0.882 | 0.829 | 0.868 |
| L08 | 0.782 | 0.056 | 0.754 | 0.846 | 0.745 |
| L09 | 0.898 | 0.039 | 0.921 | 0.921 | 0.853 |
| L10 | 0.811 | 0.007 | 0.816 | 0.803 | 0.814 |
| L11 | 0.591 | 0.088 | 0.684 | 0.579 | 0.510 |
| L12 | 0.584 | 0.086 | 0.658 | 0.605 | 0.490 |
| L13 | 0.518 | 0.080 | 0.478 | 0.610 | 0.466 |
| L14 | 0.705 | 0.074 | 0.658 | 0.789 | 0.667 |
| L15 | 0.697 | 0.039 | 0.658 | 0.737 | 0.696 |
| L16 | 0.549 | 0.028 | 0.518 | 0.570 | 0.559 |

## Verdict for this model

**names did not pass cleanness+in-band for llama-3-2-1b** (peak L09 drop=0.898, out-of-band, unclean). Per criteria commit §B: contributes to outcome **B2/B3/B4/B5/B6** depending on the failure mode.
