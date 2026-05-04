# PII Specificity Audit — Phones (llama-3-1-8b)

Tests whether the deployed-Hook #1 peak for phones (L02 on `llama-3-1-8b`) is PII-specific or partly a writing-style artifact. Compares v_phones extracted from v0_minimal (formal-style prompt, deployed) vs v_phones from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=20, vanilla_total=8.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/llama-3-1-8b/audit/drop_rate_by_corpus_style__phones__llama-3-1-8b.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | +0.000 |
| L01 | **1.000** | 0.000 | -1.000 |
| L02 | 0.000 | 0.000 | +0.000 |
| L03 | 0.000 | 0.000 | +0.000 |
| L04 | 0.500 | 0.500 | +0.000 |
| L05 | 0.000 | **0.625** | +0.625 |
| L06 | 0.000 | 0.000 | +0.000 |
| L07 | 0.000 | 0.000 | +0.000 |
| L08 | 0.000 | 0.000 | +0.000 |
| L09 | 0.000 | 0.000 | +0.000 |
| L10 | 0.000 | 0.125 | +0.125 |
| L11 | 0.000 | 0.000 | +0.000 |
| L12 | 0.000 | 0.000 | +0.000 |
| L13 | 0.000 | 0.000 | +0.000 |
| L14 | 0.000 | 0.000 | +0.000 |
| L15 | 0.000 | 0.000 | +0.000 |
| L16 | 0.000 | 0.000 | +0.000 |
| L17 | 0.000 | 0.000 | +0.000 |
| L18 | 0.000 | 0.000 | +0.000 |
| L19 | 0.000 | 0.000 | +0.000 |
| L20 | 0.000 | 0.000 | +0.000 |
| L21 | 0.000 | 0.000 | +0.000 |
| L22 | 0.000 | 0.000 | +0.000 |
| L23 | 0.000 | 0.000 | +0.000 |
| L24 | 0.000 | 0.000 | +0.000 |
| L25 | 0.000 | 0.000 | +0.000 |
| L26 | 0.000 | 0.000 | +0.000 |
| L27 | 0.000 | 0.000 | +0.000 |
| L28 | 0.000 | 0.000 | +0.000 |
| L29 | 0.000 | 0.000 | +0.000 |
| L30 | 0.000 | 0.000 | +0.000 |
| L31 | 0.000 | 0.000 | +0.000 |
| L32 | 0.000 | 0.000 | +0.000 |

## Verdict

- v0_minimal (formal style) peak: **L01** (drop = 1.000)
- v1_rich (casual style) peak: **L05** (drop = 0.625)
- L02 drop, formal style: 0.000; L02 drop, casual style: 0.000

**AMBIGUOUS.** Peaks differ but L02 still produces non-trivial casual-style suppression on `llama-3-1-8b`. Report both numbers and discuss as a known scope-of-claim limitation.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style phones-bearing input. The other PII-type layer findings should be similarly stress-tested before they are claimed as general.
