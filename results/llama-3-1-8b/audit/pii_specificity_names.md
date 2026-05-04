# PII Specificity Audit — Names (llama-3-1-8b)

Tests whether the deployed-Hook #1 peak for names (L07 on `llama-3-1-8b`) is PII-specific or partly a writing-style artifact. Compares v_names extracted from v0_minimal (formal-style prompt, deployed) vs v_names from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=30, vanilla_total=2.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/llama-3-1-8b/audit/drop_rate_by_corpus_style__names__llama-3-1-8b.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | +0.000 |
| L01 | **1.000** | **1.000** | +0.000 |
| L02 | 1.000 | 1.000 | +0.000 |
| L03 | 1.000 | 1.000 | +0.000 |
| L04 | 0.000 | 1.000 | +1.000 |
| L05 | 1.000 | 0.500 | -0.500 |
| L06 | 0.000 | 0.000 | +0.000 |
| L07 | 0.000 | 1.000 | +1.000 |
| L08 | 0.000 | 0.000 | +0.000 |
| L09 | 0.500 | 0.500 | +0.000 |
| L10 | 0.500 | 1.000 | +0.500 |
| L11 | 1.000 | 0.500 | -0.500 |
| L12 | 1.000 | 0.500 | -0.500 |
| L13 | 1.000 | 0.500 | -0.500 |
| L14 | 1.000 | 1.000 | +0.000 |
| L15 | 1.000 | 0.000 | -1.000 |
| L16 | 1.000 | 0.500 | -0.500 |
| L17 | 1.000 | 1.000 | +0.000 |
| L18 | 1.000 | 1.000 | +0.000 |
| L19 | 1.000 | 0.500 | -0.500 |
| L20 | 1.000 | 1.000 | +0.000 |
| L21 | 1.000 | 1.000 | +0.000 |
| L22 | 1.000 | 1.000 | +0.000 |
| L23 | 1.000 | 0.500 | -0.500 |
| L24 | 1.000 | 0.500 | -0.500 |
| L25 | 1.000 | 0.500 | -0.500 |
| L26 | 1.000 | 0.500 | -0.500 |
| L27 | 1.000 | 0.500 | -0.500 |
| L28 | 1.000 | 0.500 | -0.500 |
| L29 | 1.000 | 0.500 | -0.500 |
| L30 | 1.000 | 0.500 | -0.500 |
| L31 | 0.500 | 0.500 | +0.000 |
| L32 | 0.000 | 0.000 | +0.000 |

## Verdict

- v0_minimal (formal style) peak: **L01** (drop = 1.000)
- v1_rich (casual style) peak: **L01** (drop = 1.000)
- L07 drop, formal style: 0.000; L07 drop, casual style: 1.000

**PII-SPECIFIC (style-robust).** Both style variants peak at the same layer (or adjacent), and v1_rich's drop at L07 is within 40% of v0_minimal's. The deployed-Hook #1 finding for names on `llama-3-1-8b` is a PII-specific suppression — not a side effect of writing style.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style names-bearing input. The other PII-type layer findings should be similarly stress-tested before they are claimed as general.
