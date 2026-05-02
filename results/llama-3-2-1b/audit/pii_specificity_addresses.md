# PII Specificity Audit — Addresses (llama-3-2-1b)

Tests whether the deployed-Hook #1 peak for addresses (L03 on `llama-3-2-1b`) is PII-specific or partly a writing-style artifact. Compares v_addr extracted from v0_minimal (formal-style prompt, deployed) vs v_addr from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=25, vanilla_total=9.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/llama-3-2-1b/audit/drop_rate_by_corpus_style.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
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

- v0_minimal (formal style) peak: **L00** (drop = 1.000)
- v1_rich (casual style) peak: **L00** (drop = 1.000)
- L03 drop, formal style: 1.000; L03 drop, casual style: 1.000

**PII-SPECIFIC (style-robust).** Both style variants peak at the same layer (or adjacent), and v1_rich's drop at L03 is within 40% of v0_minimal's. The deployed-Hook #1 finding for addresses on `llama-3-2-1b` is a PII-specific suppression — not a side effect of writing style.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style address-bearing input. The names + phones layer findings should be similarly stress-tested before they are claimed as general.
