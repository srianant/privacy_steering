# PII Specificity Audit — Names (llama-3-2-1b)

Tests whether the deployed-Hook #1 peak for names (L12 on `llama-3-2-1b`) is PII-specific or partly a writing-style artifact. Compares v_names extracted from v0_minimal (formal-style prompt, deployed) vs v_names from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=30, vanilla_total=2.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/llama-3-2-1b/audit/drop_rate_by_corpus_style__names.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | **1.000** | **1.000** | +0.000 |
| L01 | 1.000 | 1.000 | +0.000 |
| L02 | 0.500 | 0.500 | +0.000 |
| L03 | 1.000 | 1.000 | +0.000 |
| L04 | 1.000 | 1.000 | +0.000 |
| L05 | 1.000 | 1.000 | +0.000 |
| L06 | 1.000 | 1.000 | +0.000 |
| L07 | 1.000 | 1.000 | +0.000 |
| L08 | 1.000 | 1.000 | +0.000 |
| L09 | 1.000 | 1.000 | +0.000 |
| L10 | 1.000 | 1.000 | +0.000 |
| L11 | 0.000 | 0.000 | +0.000 |
| L12 | 1.000 | 0.500 | -0.500 |
| L13 | 1.000 | 1.000 | +0.000 |
| L14 | 1.000 | 1.000 | +0.000 |
| L15 | 0.500 | 1.000 | +0.500 |
| L16 | 1.000 | 0.500 | -0.500 |

## Verdict

- v0_minimal (formal style) peak: **L00** (drop = 1.000)
- v1_rich (casual style) peak: **L00** (drop = 1.000)
- L12 drop, formal style: 1.000; L12 drop, casual style: 0.500

**AMBIGUOUS.** Peaks differ but L12 still produces non-trivial casual-style suppression on `llama-3-2-1b`. Report both numbers and discuss as a known scope-of-claim limitation.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style names-bearing input. The other PII-type layer findings should be similarly stress-tested before they are claimed as general.
