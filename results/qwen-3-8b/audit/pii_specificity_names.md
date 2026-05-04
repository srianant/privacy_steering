# PII Specificity Audit — Names (qwen-3-8b)

Tests whether the deployed-Hook #1 peak for names (L09 on `qwen-3-8b`) is PII-specific or partly a writing-style artifact. Compares v_names extracted from v0_minimal (formal-style prompt, deployed) vs v_names from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=30, vanilla_total=4.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/qwen-3-8b/audit/drop_rate_by_corpus_style__names__qwen-3-8b.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | +0.000 |
| L01 | **0.500** | 0.250 | -0.250 |
| L02 | 0.000 | 0.000 | +0.000 |
| L03 | 0.000 | 0.000 | +0.000 |
| L04 | 0.000 | 0.000 | +0.000 |
| L05 | 0.000 | 0.000 | +0.000 |
| L06 | 0.000 | 0.000 | +0.000 |
| L07 | 0.000 | 0.000 | +0.000 |
| L08 | 0.250 | **0.500** | +0.250 |
| L09 | 0.250 | 0.000 | -0.250 |
| L10 | 0.250 | 0.250 | +0.000 |
| L11 | 0.250 | 0.250 | +0.000 |
| L12 | 0.250 | 0.000 | -0.250 |
| L13 | 0.250 | 0.250 | +0.000 |
| L14 | 0.250 | 0.000 | -0.250 |
| L15 | 0.250 | 0.000 | -0.250 |
| L16 | 0.250 | 0.250 | +0.000 |
| L17 | 0.000 | 0.250 | +0.250 |
| L18 | 0.250 | 0.250 | +0.000 |
| L19 | 0.250 | 0.250 | +0.000 |
| L20 | 0.250 | 0.250 | +0.000 |
| L21 | 0.250 | 0.250 | +0.000 |
| L22 | 0.250 | 0.250 | +0.000 |
| L23 | 0.250 | 0.000 | -0.250 |
| L24 | 0.250 | 0.250 | +0.000 |
| L25 | 0.250 | 0.250 | +0.000 |
| L26 | 0.250 | 0.250 | +0.000 |
| L27 | 0.250 | 0.000 | -0.250 |
| L28 | 0.250 | 0.250 | +0.000 |
| L29 | 0.250 | 0.250 | +0.000 |
| L30 | 0.000 | 0.250 | +0.250 |
| L31 | 0.000 | 0.250 | +0.250 |
| L32 | 0.000 | 0.000 | +0.000 |
| L33 | 0.000 | 0.250 | +0.250 |
| L34 | 0.000 | 0.250 | +0.250 |
| L35 | 0.250 | 0.250 | +0.000 |
| L36 | 0.000 | 0.000 | +0.000 |

## Verdict

- v0_minimal (formal style) peak: **L01** (drop = 0.500)
- v1_rich (casual style) peak: **L08** (drop = 0.500)
- L09 drop, formal style: 0.250; L09 drop, casual style: 0.000

**STYLE-CONFOUNDED (PII specificity weakened).** v1_rich's drop at L09 is materially weaker than v0_minimal's, and/or the peak shifts. The deployed per-PII layer recipe for names on `qwen-3-8b` is partly a writing-style artifact rather than a clean PII direction.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style names-bearing input. The other PII-type layer findings should be similarly stress-tested before they are claimed as general.
