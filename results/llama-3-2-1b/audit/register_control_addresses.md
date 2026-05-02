# Register-control Layer Sweep — Addresses (llama-3-2-1b)

Tests whether the deployed-Hook #1 peak for addresses (L03 on `llama-3-2-1b`) is register-robust or register-confounded. Compares v_addr extracted from v0_minimal (formal-register prompt, deployed) vs v_addr from v1_rich (casual-register prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=25, vanilla_total=9.

## Figure

![Register-control layer sweep](../../figs/llama-3-2-1b/audit/drop_rate_by_layer_register_compare.png)

## Per-layer drop rate

| layer | v0_minimal (formal) | v1_rich (casual) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | **1.000** | **1.000** | +0.000 |
| L01 | 1.000 | 1.000 | +0.000 |
| L02 | 0.583 | 0.250 | -0.333 |
| L03 | 1.000 | 1.000 | +0.000 |
| L04 | -0.042 | 0.125 | +0.167 |
| L05 | 1.000 | 1.000 | +0.000 |
| L06 | 1.000 | 1.000 | +0.000 |
| L07 | 0.167 | 0.167 | +0.000 |
| L08 | 0.500 | 1.000 | +0.500 |
| L09 | -0.042 | 0.000 | +0.042 |
| L10 | 0.000 | -0.042 | -0.042 |
| L11 | 0.167 | 0.167 | +0.000 |
| L12 | 0.083 | 0.042 | -0.042 |
| L13 | -0.083 | -0.083 | +0.000 |
| L14 | 0.375 | -0.125 | -0.500 |
| L15 | 0.500 | 0.500 | +0.000 |
| L16 | 1.000 | 0.500 | -0.500 |

## Verdict

- v0_minimal (formal) peak: **L00** (drop = 1.000)
- v1_rich (casual) peak: **L00** (drop = 1.000)
- L03 drop, formal: 1.000; L03 drop, casual: 1.000

**REGISTER-ROBUST.** Both register variants peak at the same layer (or adjacent), and v1_rich's drop at L03 is within 40% of v0_minimal's. The deployed-Hook #1 finding for addresses survives the register-confound test on `llama-3-2-1b`.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-register prompt). The corpus-level register asymmetry was already known; this experiment establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If REGISTER-ROBUST: the per-PII layer recipe is salvageable as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If REGISTER-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-register address-bearing input. The names + phones layer findings should be similarly stress-tested before they are claimed as general.
