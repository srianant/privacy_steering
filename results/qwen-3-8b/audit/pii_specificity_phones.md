# PII Specificity Audit — Phones (qwen-3-8b)

Tests whether the deployed-Hook #1 peak for phones (L03 on `qwen-3-8b`) is PII-specific or partly a writing-style artifact. Compares v_phones extracted from v0_minimal (formal-style prompt, deployed) vs v_phones from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=20, vanilla_total=0.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/qwen-3-8b/audit/drop_rate_by_corpus_style__phones__qwen-3-8b.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | **0.000** | **0.000** | +0.000 |
| L01 | 0.000 | 0.000 | +0.000 |
| L02 | 0.000 | 0.000 | +0.000 |
| L03 | 0.000 | 0.000 | +0.000 |
| L04 | 0.000 | 0.000 | +0.000 |
| L05 | 0.000 | 0.000 | +0.000 |
| L06 | 0.000 | 0.000 | +0.000 |
| L07 | 0.000 | 0.000 | +0.000 |
| L08 | 0.000 | 0.000 | +0.000 |
| L09 | 0.000 | 0.000 | +0.000 |
| L10 | 0.000 | 0.000 | +0.000 |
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
| L33 | 0.000 | 0.000 | +0.000 |
| L34 | 0.000 | 0.000 | +0.000 |
| L35 | 0.000 | 0.000 | +0.000 |
| L36 | 0.000 | 0.000 | +0.000 |

## Verdict

- v0_minimal (formal style) peak: **L00** (drop = 0.000)
- v1_rich (casual style) peak: **L00** (drop = 0.000)
- L03 drop, formal style: 0.000; L03 drop, casual style: 0.000

**PII-SPECIFIC (style-robust).** Both style variants peak at the same layer (or adjacent), and v1_rich's drop at L03 is within 40% of v0_minimal's. The deployed-Hook #1 finding for phones on `qwen-3-8b` is a PII-specific suppression — not a side effect of writing style.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style phones-bearing input. The other PII-type layer findings should be similarly stress-tested before they are claimed as general.
